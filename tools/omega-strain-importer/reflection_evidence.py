"""Evidence for authored mirror geometry at horizontal fixed-blend receivers."""
from collections import defaultdict
from math import gcd

GRID = 16 * 256  # Broad-phase cell size in quantized position units.


def corners(face):
    points,uv,_ = face
    return tuple(sorted((round(x*256),round(y*256),round(z*256),round(u*4096),round(v*4096))
                        for (x,y,z),(u,v) in zip(points,uv)))


def receiver(state):
    return state is not None and state & 255 == 0x64 and 0 < (state >> 32) & 255 < 128


def side(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


class Footprint:
    def __init__(self):
        self.cells = defaultdict(list)
        self.boundaries = defaultdict(set)

    def add(self, part, triangle):
        if not side(*triangle): return
        a,b,c = (v[:2] for v in triangle)
        for (x0,y0),(x1,y1) in ((a,b),(b,c),(c,a)):
            dx,dy = x1-x0,y1-y0
            divisor = gcd(dx,dy)
            if dx<0 or dx==0 and dy<0: divisor=-divisor
            dx,dy = dx//divisor,dy//divisor
            start,end = sorted((dx*x0+dy*y0,dx*x1+dy*y1))
            self.boundaries[dx,dy,dx*y0-dy*x0].add((start,end,part))
        x,y = zip(a,b,c)
        for i in range(min(x)//GRID, max(x)//GRID+1):
            for j in range(min(y)//GRID, max(y)//GRID+1):
                self.cells[i,j].append((part,triangle))

    def at(self, x, y):
        result = set()
        for part,(a,b,c) in self.cells.get((int(x//GRID),int(y//GRID)), ()):
            signs = side(a,b,(x,y)),side(b,c,(x,y)),side(c,a,(x,y))
            if min(signs)>=0 or max(signs)<=0: result.add(part)
        return result

    def connected(self, parts):
        """Extend a receiver across shared edge spans, not corner contacts."""
        neighbors = defaultdict(set)
        for spans in self.boundaries.values():
            active = []
            for start,end,part in sorted(spans):
                active = [(stop,other) for stop,other in active if stop>start]
                for _,other in active:
                    if part!=other:
                        neighbors[part].add(other);neighbors[other].add(part)
                active.append((end,part))
        result = set(parts); queue = list(parts)
        while queue:
            for other in neighbors[queue.pop()] - result:
                result.add(other); queue.append(other)
        return result


def normal(points):
    a,b,c = (p[:3] for p in points)
    x,y,z = (m-n for m,n in zip(b,a)); u,v,w = (m-n for m,n in zip(c,a))
    axis = (y*w-z*v, z*u-x*w, x*v-y*u)
    factor = gcd(*axis)
    if not factor: return None
    if next(x for x in axis if x)<0: factor=-factor
    return tuple(x//factor for x in axis)


def match(parts):
    """Return verified receiver parts and reflected face indices, grouped by plane.

    Parts are (section/mesh ID pair, texture identity, GS ALPHA, decoded faces).
    A candidate needs connected mirror evidence across distinct mesh parts,
    including differently oriented faces and an edge on the actual receiving
    mesh. Same-part symmetry can extend an anchored structure but cannot seed
    one. Detached pairs also require overlap and an anchored source section.
    """
    footprints = defaultdict(Footprint)
    for part,_,state,faces in parts:
        if not faces or not receiver(state): continue
        heights = {round(p[2]*256) for face in faces for p in face[0]}
        if len(heights)==1:
            footprint = footprints[heights.pop()]
            for face in faces: footprint.add(part,corners(face))
    if not footprints: return {}

    textures = defaultdict(dict)
    for part,texture,_,faces in parts:
        for index,face in enumerate(faces):
            textures[texture].setdefault(corners(face),(part,index))

    result = {}
    for height,footprint in sorted(footprints.items()):
        pairs = []
        edges = defaultdict(list)
        for group in textures.values():
            for points,(part,_) in group.items():
                levels = [p[2] for p in points]
                if min(levels)<height or max(levels)==height: continue
                opposite = tuple(sorted((x,y,2*height-z,u,v) for x,y,z,u,v in points))
                if opposite not in group: continue
                axis = normal(points)
                if axis is None: continue
                mirror = group[opposite]
                index = len(pairs)
                a,b,c = (p[:3] for p in points)
                for u,v in ((a,b),(b,c),(c,a)):
                    edges[tuple(sorted((u,v)))].append(index)
                pairs.append((part,mirror,(a,b,c),axis))

        # Connected components by shared edges, including across material boundaries.
        visited, verified, attached_sections = set(), set(), set()
        included_receivers = set()
        for start in range(len(pairs)):
            if start in visited: continue
            component, axes, contact = [], set(), set()
            stack = [start]; visited.add(start)
            while stack:
                i = stack.pop(); component.append(i)
                part,(mirror,_),(a,b,c),axis = pairs[i]
                separate = part != mirror
                if separate: axes.add(axis)
                for u,v in ((a,b),(b,c),(c,a)):
                    if separate and u[2]==v[2]==height and u != v:
                        contact.update(footprint.at((u[0]+v[0])/2,(u[1]+v[1])/2))
                    for adjacent in edges.get(tuple(sorted((u,v))), ()):
                        if adjacent not in visited:
                            visited.add(adjacent); stack.append(adjacent)
            if contact and len(axes)>1:
                verified.update(component); included_receivers.update(contact)
                attached_sections.update(pairs[i][0][0] for i in component)
        if not verified: continue

        reflected = defaultdict(set)
        for i,(part,(mirror,index),points,_) in enumerate(pairs):
            projected = footprint.at(sum(p[0] for p in points)/3, sum(p[1] for p in points)/3)
            if i in verified or (part != mirror and part[0] in attached_sections and projected):
                reflected[mirror].add(index);included_receivers.update(projected)
        result[height/256] = dict(faces=dict(reflected),receivers=footprint.connected(included_receivers),
                                  grounded_faces=len(verified))
    return result
