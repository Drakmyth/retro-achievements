"""Audit authored reflection geometry without Blender: python audit_reflections.py E:/GAMEDATA."""
import argparse
from hashlib import blake2b
import json
from pathlib import Path
import re
import runpy
from struct import error as StructError

from reflection_evidence import match


def audit(directory):
    disc = runpy.run_path(str(Path(__file__).with_name('omega_strain_importer') / 'disc.py'))
    read,load = disc['records'],disc['load']
    # Geometry decoding needs texture identity here, not pixel conversion.
    load.__globals__['texture'] = lambda data: blake2b(data,digest_size=16).digest()
    archives = {key:read((directory/key).read_bytes()) for key in ('DATA.HOG','TEX.HOG')}
    placement = (directory/'DATA.POP').read_bytes()
    names = dict.fromkeys(m[1].decode().upper() for m in re.compile(rb'([\w-]+)\.vum\x00',re.I).finditer(
        placement,placement.index(b'TER:'),placement.index(b'GOB:')))
    parts, omitted = [], []
    for name in names:
        states = {}
        try:
            groups,textures,_,_ = load(directory,name,archives=archives,blend_states=states)
        except (AssertionError,IndexError,KeyError,ValueError,StructError) as error:
            omitted.append(f'{name}: {type(error).__name__}: {error}')
            continue
        for part,texture,faces in groups:
            if faces: parts.append(((name,part),(texture,textures[texture]),states.get((name,part)),faces))
    evidence = match(parts)
    return [dict(height=height,grounded_faces=plane['grounded_faces'],
                 mirrored_parts=[[name,index,sorted(faces)] for (name,index),faces in sorted(plane['faces'].items())],
                 receivers=[list(part) for part in sorted(plane['receivers'])])
            for height,plane in evidence.items()], omitted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--output',type=Path,help='Write diagnostic face IDs as JSON')
    args = parser.parse_args()
    missions = [args.directory] if (args.directory/'DATA.POP').is_file() else sorted(p.parent for p in args.directory.glob('*/DATA.POP'))
    if not missions: parser.error('No mission DATA.POP files found')
    results = {}
    for mission in missions:
        planes, omitted = audit(mission)
        results[mission.name] = dict(planes=planes,omitted=omitted)
        counts = ', '.join(f"Z={p['height']:g}: {sum(len(ids) for _,_,ids in p['mirrored_parts']):,} faces / {len(p['receivers'])} receivers" for p in planes)
        print(f'{mission.name}: {counts or "no verified horizontal reflection planes"}; {len(omitted)} decode failures',flush=True)
    if args.output: args.output.write_text(json.dumps(results),encoding='utf-8')


if __name__ == '__main__':
    main()
