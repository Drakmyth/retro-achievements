"""Decode Omega Strain disc assets independently of Blender."""
from math import isfinite
import struct
from pathlib import Path


def records(data):
    _, count, table, names, body = struct.unpack_from('<5I', data)
    offsets = struct.unpack_from(f'<{count}I', data, table)
    keys = data[names:body].split(b'\0')[:count]
    ends = (*offsets[1:], len(data)-body)
    assert len(keys) == count and all(0 <= a <= b <= len(data)-body for a,b in zip(offsets,ends))
    return {k.decode(): data[body+a:body+b] for k,a,b in zip(keys,offsets,ends)}


def fixed_opacity(alpha):
    """GS (Cs - Cd) * FIX / 128 + Cd, when expressible as source-over."""
    if alpha is not None and alpha & 255 == 0x64:
        strength = (alpha >> 32) & 255
        if strength <= 128:
            return strength / 128
    return None


def additive_blend(alpha):
    """Return (strength, uses_source_alpha) for GS (source − zero) × C + destination."""
    if alpha is None:
        return None
    mode = alpha & 0xff
    if mode == 0x68:
        return ((alpha >> 32) & 0xff) / 128, False
    if mode == 0x48:
        return 1.0, True
    return None


def fog_presets(placement, offset=0):
    start=placement.index(b'ENV:',offset)+4
    end=placement.index(b'NOD:',start)
    count,=struct.unpack_from('<I',placement,start)
    if start+4+76*count!=end:
        raise ValueError('Unsupported ENV record layout')
    presets=[]
    for index in range(count):
        entry=start+4+76*index
        group,record,*color=struct.unpack_from('<II3f',placement,entry)
        near,far=struct.unpack_from('<2f',placement,entry+28)
        if not all(map(isfinite,(*color,near,far))) or not 0<near<far or not all(0<=c<=1 for c in color):
            raise ValueError(f'Invalid fog values in ENV record {index+1}')
        # SCUS-97264 loads this byte at 0x17888c and selects the fog path at 0x132eb4.
        method = placement[entry+64]
        if method not in (0, 1):
            raise ValueError(f'Unknown fog method in ENV record {index+1}: {method}')
        presets.append(dict(group=group,record=record,color=color,near=near,far=far,before_texture=bool(method)))
    return presets


def texture(data):
    version, kind, width, height, bits, psm = struct.unpack_from('<6H', data)
    if version==5 and (bits,psm) in ((32,0),(24,1)):
        transfer,offset=struct.unpack_from('<II',data,0xd0)
        length=width*height*(bits//8)
        assert width and height and (transfer>>28)==3 and (transfer&0xffff)*16==((length+15)&~15) and offset==0
        assert struct.unpack_from('<II',data,0xa0)==(width,height)
        assert (struct.unpack_from('<Q',data,0x80)[0]>>56)&63==psm
        pixels=data[0xe0:0xe0+length];assert len(pixels)==length
        if bits==24:
            rgba=bytearray(b'\xff')*(width*height*4)
            for channel in range(3):rgba[channel::4]=pixels[channel::3]
        else:
            rgba=bytearray(pixels)
            for i in range(3,len(rgba),4):rgba[i]=min(255,rgba[i]*2)
        return width,height,bytes(rgba)
    if version!=5 or kind not in (1,3,5,7) or (bits,psm) not in ((8,19),(4,20)) or not width or not height:
        raise ValueError('Unsupported texture storage')
    end = 0x40 + struct.unpack_from('<I',data,0x38)[0]
    extra = struct.unpack_from('<I',data,0x1c)[0]
    if not 0<=extra<=3:raise ValueError('Unsupported texture descriptor layout')
    clut=0x160+0x80*extra
    # The base-level DMA REF at 0x150 addresses the pixel region after the CLUT.
    ref,offset=struct.unpack_from('<II',data,0x150)
    start=clut+1024+offset
    length=width*height*bits//8
    assert ref>>28==3 and (ref&0xffff)*16>=length and start+length <= end <= len(data)
    indices=data[start:start+length]; rgba=bytearray()
    upload_psm=(struct.unpack_from('<Q',data,0x100)[0]>>56)&63
    if upload_psm not in (0,psm):raise ValueError('Unsupported texture upload format')
    linear=upload_psm==psm
    if linear:
        if (bits==4 and width%2) or struct.unpack_from('<II',data,0x120)!=(width,height):
            raise ValueError('Unsupported dimensions for linear indexed upload')
    elif width%16 or height%16:
        raise ValueError('Unsupported dimensions for swizzled texture storage')
    multi_page=bits==4 and upload_psm==0 and max(width,height)>128
    if multi_page:
        upload_width,upload_height=struct.unpack_from('<II',data,0x120)
        if width%128 or height%128 or upload_width%64 or upload_height%32 or upload_width*upload_height*4!=length:
            raise ValueError('Unsupported page dimensions for PSMT4')
        pages_per_row=upload_width//64
        stride=4*upload_width
    else:
        stride=2*height
    for y in range(height):
        for x in range(width):
            swap=(((y+2)>>2)&1)*4
            row=(((y&~3)>>1)+(y&1))&7
            if bits==8:
                offset=y*width+x if linear else (y&~15)*width+(x&~15)*2+row*width*2+((x+swap)&7)*4+((y>>1)&1)+((x>>2)&2)
                i=indices[offset]; i=(i&0xe7)|((i&8)<<1)|((i&16)>>1)
            elif linear:
                offset=y*width+x
                i=(indices[offset//2]>>(4*(offset%2)))&15
            else:
                page=0
                if multi_page:
                    index=(y//128)*(width//128)+x//128
                    page_y,page_x=divmod(index,pages_per_row)
                    page=page_y*32*stride+page_x*256
                u,v=x%128,y%128
                offset=page+(((u&~31)//32)*8+row)*stride+(v&~15)*2+((u+swap)&7)*4+((u>>3)&3)
                i=(indices[offset]>>(4*((y>>1)&1)))&15
            r,g,b,a=data[clut+4*i:clut+4*i+4];rgba.extend((r,g,b,min(255,a*2)))
    return width,height,bytes(rgba)


def packet_positions(data, count, color):
    pos=data.rfind(bytes((12,192,count,121)),max(0,color-1100),color)
    bounds=data.rfind(bytes.fromhex('06 80 06 6c'),max(0,pos-200),pos)
    assert min(pos,bounds)>=0
    lo=struct.unpack_from('<3f',data,bounds+4)
    hi=struct.unpack_from('<3f',data,bounds+20)
    raw=list(struct.iter_unpack('<3H',data[pos+4:pos+4+6*count]))
    assert len(raw)==count
    return bounds,lo,hi,raw


def clipped_origin(ranges):
    """Find one translation supported by unsaturated endpoints and all bounds."""
    candidates=set()
    for a,b,c,d in ranges:
        if 0<a<65535:candidates.add(round(c*256)-a)
        if 0<b<65535:candidates.add(round(d*256)-b)
    if len(candidates)==1:
        origin=candidates.pop()
        if all((a,b)==tuple(max(0,min(65535,round(v*256)-origin)) for v in (c,d))
               for a,b,c,d in ranges):
            return origin/256
    raise ValueError('No consistent origin for saturated packet positions')


def load(root, name, *, prop=False, archives=None, blend_states=None):
    root=Path(root)
    def archive(key):
        if archives is not None:
            if key not in archives:archives[key]=records((root/key).read_bytes())
            return archives[key]
        return records((root/key).read_bytes())
    bundle=records(archive('OBJECTS.HOG' if prop else 'DATA.HOG')[name+'.HOG'])
    v=bundle[name+'.VUM']
    assert v[:4]==b'VUMS'
    mats=struct.unpack_from('<I',v,0x18)[0]
    meshes=struct.unpack_from('<I',v,0x10)[0]
    mt,ms=struct.unpack_from('<2I',v,0x50)
    names=v[0x70:mt].split(b'\0'); groups=[];empty=0; packets=0
    textures=archive('TEX.HOG'); images={}
    seen_by_material={}
    position_origins={}

    def resolve_origin(axis):
        # Ordinary packets carry exact local bounds. Only scan the asset when
        # a saturated packet cannot establish its own origin.
        if axis not in position_origins:
            ranges=[]
            for i in range(meshes):
                _,num,table,_=struct.unpack_from('<4sIII',v,ms+16*i)
                for k in range(num):
                    tag,_,n,c,_,n2,c2,_=struct.unpack_from('<4s7I',v,table+32*k)
                    assert tag==b'STPR'
                    for count,color in ((n,c),(n2,c2)):
                        _,lo,hi,raw=packet_positions(v,count,color)
                        if any(a>b for a,b in zip(lo,hi)):continue
                        values=[p[axis] for p in raw]
                        ranges.append((min(values),max(values),lo[axis],hi[axis]))
            position_origins[axis]=clipped_origin(ranges)
        return position_origins[axis]

    for j in range(meshes):
        tag,num,table,mat=struct.unpack_from('<4sIII',v,ms+16*j)
        assert tag in (b'MSHS',b'MSHM') and mat<mats
        m=mt+92*mat;assert v[m:m+4]==b'MTRL'; material=names[struct.unpack_from('<I',v,m+56)[0]].decode()
        if material not in images:
            key=material.upper()+'.TDX'
            payload=bundle.get(key, textures.get(key))
            if payload is None:raise ValueError(f'Missing texture {key}')
            images[material]=texture(payload)
        if blend_states is not None:
            dma=struct.unpack_from('<I',v,table+4)[0]
            value,reg=struct.unpack_from('<QQ',v,dma+0x60)
            if reg==0x42:blend_states[name,j]=value
        group=[];seen=seen_by_material.setdefault(material,set())
        for k in range(num):
            tag,_,n,c,e,n2,c2,e2=struct.unpack_from('<4s7I',v,table+32*k);assert tag==b'STPR'
            for n,color,end in ((n,c,e),(n2,c2,e2)):
                packets+=1
                bb,lo,hi,raw=packet_positions(v,n,color)
                hits=[o for o in range(color,end,4) if v[o+1:o+4]==bytes((192,n,117))]
                assert len(hits)==1,(j,k,n,hits)
                uv=hits[0]
                assert uv+4+4*n<=end
                if any(a>b for a,b in zip(lo,hi)):
                    assert n==3;empty+=1;continue
                low=tuple(map(min,zip(*raw)));high=tuple(map(max,zip(*raw)))
                origin=[]
                for axis,(a,b,c,d) in enumerate(zip(low,high,lo,hi)):
                    local=c-a/256
                    if abs((b-a)/256-(d-c))>=.001:
                        local=resolve_origin(axis)
                    origin.append(local)
                verts=[tuple(a+b/256 for a,b in zip(origin,q)) for q in raw]
                # Matched against the GS dump's perspective-divided ST/Q across Zurich materials.
                uvs=[(s/4096,1-t/4096) for s,t in struct.iter_unpack('<2h',v[uv+4:uv+4+n*4])]
                assert v[color-3:color]==bytes((192,n,122)),(j,k,n,color)
                colors=[tuple(v[color+3*q:color+3*q+3]) for q in range(n)]
                # VU buffer addresses identify the first vertex of each independent strip.
                addresses=struct.unpack_from('<12I',v,bb+36)
                assert all((a-2)%3==0 and 0<=(a-2)//3<n for a in addresses)
                starts=sorted({(a-2)//3 for a in addresses}|{0});start=0
                for i in range(2,n):
                    while start+1<len(starts) and starts[start+1]<=i:start+=1
                    local=i-starts[start]
                    if local<2:continue
                    ix=(i-2,i-1,i) if local%2==0 else (i-1,i-2,i)
                    points=tuple(verts[q] for q in ix)
                    if len(set(points))<3:continue
                    key=tuple(sorted(points))
                    if key not in seen:group.append((points,tuple(uvs[q] for q in ix),tuple(colors[q] for q in ix)));seen.add(key)
        groups.append((j,material,group))
    return groups,images,packets,empty
