"""Fit a perspective screenshot recipe with independent landmark validation."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from gs_vertices import read, vertices


def project(position, rotation, scale, xyz, intrinsics):
    local = rotation.inv().apply(xyz-position)
    fx, fy, cx, cy = intrinsics
    depth = -local[:,2]
    uv = local[:,:2] * (scale*np.array([fx,-fy])/np.maximum(depth[:,None], .001)) + [cx,cy]
    return uv, depth


def gs_landmarks(xyz, texture_uv, seed, depth, samples, size, viewport, gate):
    data = np.unique(np.array(list(samples), dtype=float).reshape(-1, 5), axis=0)
    w, h = size; x, y, vw, vh = viewport
    uv = (data[:,:2]-[x,y])*[w/vw,h/vh]
    keep = np.isfinite(data).all(axis=1) & (uv[:,0]>=0)&(uv[:,0]<w)&(uv[:,1]>=0)&(uv[:,1]<h)&(data[:,2]>0)
    inside = (seed[:,0]>=-gate)&(seed[:,0]<w+gate)&(seed[:,1]>=-gate)&(seed[:,1]<h+gate)&(depth>0)
    xyz, texture_uv, seed, depth = xyz[inside], texture_uv[inside], seed[inside], depth[inside]
    if not len(xyz) or not np.any(keep): raise ValueError('No projected vertices in the requested GS viewport')
    # Log depth rejects wrong surfaces at the same XY; 1% depth is roughly 4 pixels in this metric.
    query = np.column_stack((uv[keep], 400*np.log(data[keep,2]), 800*data[keep,3:]))
    cloud = np.column_stack((seed, 400*np.log(depth), 800*texture_uv))
    distance, index = cKDTree(cloud).query(query, distance_upper_bound=gate)
    unique = set(); rows = []
    for j in np.argsort(distance):
        i = index[j]
        if not np.isfinite(distance[j]): break
        key = tuple(xyz[i])
        if key in unique: continue
        unique.add(key)
        u,v = query[j,:2]
        holdout = (int(u/40)+2*int(v/40))%5==0
        rows.append(dict(world=xyz[i], pixel=[u,v], holdout=holdout, label=f'GS {u:.2f},{v:.2f}'))
    return rows


def fit(shot, intrinsics, rows, tolerance, gs=False):
    matrix = np.array(shot['camera']['matrix']); position = matrix[:3,3]; rotation = Rotation.from_matrix(matrix[:3,:3])
    targets = np.array([r['pixel'] for r in rows]); xyz = np.array([r['world'] for r in rows])
    holdout = np.array([r['holdout'] for r in rows], dtype=bool)
    if len(holdout)<9 or sum(holdout)<3 or sum(~holdout)<6:
        raise ValueError('Need at least six fit landmarks and three independent holdouts')
    if np.linalg.matrix_rank(xyz[~holdout]-xyz[~holdout].mean(axis=0))<3:
        raise ValueError('Fit landmarks must span multiple depths and not lie on one plane')

    def predict(x):
        return project(position+x[:3], Rotation.from_rotvec(x[3:6])*rotation, np.exp(x[6]), xyz, intrinsics)

    train = ~holdout

    def residual(x):
        uv, _ = predict(x); return (uv[train]-targets[train]).ravel()

    zero = np.zeros(7)
    result = least_squares(residual, zero, loss='soft_l1', f_scale=1.5 if gs else 3, max_nfev=120)
    if gs:
        first, _ = predict(result.x)
        train &= np.linalg.norm(first-targets, axis=1) <= 1.25
        if sum(train)>=20:
            result = least_squares(residual, result.x, loss='soft_l1', f_scale=.35, max_nfev=80)
    before, _ = predict(zero); after, depth = predict(result.x)
    errors = [np.linalg.norm(uv-targets, axis=1) for uv in (before,after)]
    stats = [{name: dict(count=int(sum(mask)), median=float(np.median(e[mask])), p90=float(np.quantile(e[mask],.9)))
              for name,mask in [('fit',~holdout),('holdout',holdout)]} for e in errors]
    # GS matches are seeded estimates; require enough final subpixel agreement throughout the frame.
    close = errors[1]<=tolerance
    coverage = np.ptp(targets[holdout&close],axis=0) if np.any(holdout&close) else [0,0]
    accepted = result.success and np.all(depth>0) and stats[1]['holdout']['median'] <= min(tolerance, stats[0]['holdout']['median'])
    accepted = bool(accepted and stats[1]['holdout']['p90'] <= max(tolerance, stats[0]['holdout']['p90']))
    if gs: accepted = bool(accepted and sum(holdout&close)>=max(20,.65*sum(holdout)) and min(coverage)>=60)
    report = dict(accepted=accepted, tolerance_pixels=tolerance, before=stats[0], after=stats[1],
                  largest_holdout_errors=[dict(label=rows[i]['label'], before=float(errors[0][i]), after=float(errors[1][i]))
                                          for i in sorted(np.flatnonzero(holdout),key=lambda i:-errors[1][i])[:10]])
    if gs:
        report['holdout_inliers'] = int(sum(holdout&close))
        report['holdout_coverage_px'] = list(coverage)
    if accepted:
        matrix[:3,:3] = (Rotation.from_rotvec(result.x[3:6])*rotation).as_matrix(); matrix[:3,3] += result.x[:3]
        shot['camera']['matrix'] = matrix.tolist(); shot['camera']['lens'] *= float(np.exp(result.x[6]))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shot', type=Path); parser.add_argument('geometry', type=Path)
    parser.add_argument('output', type=Path, help='Output basename for .fit.json and, only on acceptance, .shot.json')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--landmarks', type=Path); source.add_argument('--gs', type=Path)
    parser.add_argument('--zstd-library', type=Path); parser.add_argument('--frame', type=int, default=0)
    parser.add_argument('--viewport', type=float, nargs=4, default=(1728,1824,640,448), metavar=('X','Y','WIDTH','HEIGHT'))
    parser.add_argument('--gate', type=float, default=12); parser.add_argument('--tolerance', type=float, default=3)
    args = parser.parse_args()
    shot = json.loads(args.shot.read_text()); mesh = json.loads(args.geometry.read_text())
    if shot['camera']['type']!='PERSP' or shot['render']['use_border']:
        parser.error('Fit an uncropped perspective shot; add the crop after fitting')
    if [shot['render'][f'resolution_{axis}'] for axis in ('x','y')] != mesh['size'] or shot['render']['resolution_percentage']!=100:
        parser.error('Use matching seed geometry and 100% render resolution')
    if mesh['mission'] != shot['mission'] or any(shot['camera'][k]!=v for k,v in mesh['optics'].items()):
        parser.error('Seed geometry mission and optics must match the recipe')
    if args.gs:
        matrix = np.array(shot['camera']['matrix']); points = np.array(mesh['points']); xyz = points[:,:3]
        uv, z = project(matrix[:3,3], Rotation.from_matrix(matrix[:3,:3]), 1, xyz, mesh['intrinsics'])
        rows = gs_landmarks(xyz, points[:,3:], uv, z, vertices(read(args.gs,args.zstd_library),args.frame), mesh['size'], args.viewport, args.gate)
    else: rows = json.loads(args.landmarks.read_text())
    report = fit(shot, mesh['intrinsics'], rows, args.tolerance, bool(args.gs))
    Path(str(args.output)+'.fit.json').write_text(json.dumps(report,indent=2)+'\n')
    result = Path(str(args.output)+'.shot.json')
    if report['accepted']: result.write_text(json.dumps(shot,indent=2)+'\n')
    else:
        result.unlink(missing_ok=True)
        raise SystemExit('Camera fit rejected; see the fit report')


if __name__ == '__main__': main()
