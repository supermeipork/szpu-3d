"""Bake direct illumination from the actual luminaires in the two residence areas.

Compute a horizontal light field on the same ground surfaces as road_light.
Source positions, shape, lamp height and occluders come from Blender. Powers
and the colour of artificial lighting in the viewer are artistic estimates.
"""
import argparse, hashlib, json, math, mmap, struct, time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from road_light import acceleration, inspect_mesh, SITES

groups = {
    '生活区 · 路灯': 'street',
    '柳园 · 保安亭': 'willow',
    '均园 · 保安亭': 'jun',
    '均园公寓 · 入户门廊': 'entrance',
    '景观 · 湖滨树池与休憩处': 'lake',
    '东湖 · 柳园亲水台阶': 'lake',
}


def boxes(points, faces):
    # Connect split flat normals at the same corner before identifying
    # individual fixtures. Never assume any particular GLB vertex order.
    pos, split = np.unique(np.round(points, 5), axis=0, return_inverse=True)
    root = list(range(len(pos)))
    def head(i):
        while root[i] != i:
            i=root[i]
        return i
    for a,b,c in split.reshape(-1)[faces]:
        root[head(a)] = root[head(b)] = head(c)
    ids = np.array([head(k) for k in range(len(pos))])
    for group in sorted(set(ids)):
        yield pos[ids==group]


def luminaires(raw):
    n = struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    def unpack(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        width=3 if a['type']=='VEC3' else 1
        offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(raw,dtype=dtype,count=width*a['count'],offset=offset).reshape(-1,3)
    sources=[]
    for node in doc['nodes']:
        name=node['name'].removesuffix(' · light')
        if name not in groups:continue
        assert not any(k in node for k in ('translation','rotation','scale','matrix'))
        mesh=doc['meshes'][node['mesh']]
        for p in mesh['primitives']:
            if doc['materials'][p['material']]['name']!='light':continue
            gl=unpack(p['attributes']['POSITION'])
            local=gl[:,[0,2,1]].copy()
            local[:,1]*=-1
            for lamp in boxes(local,unpack(p['indices'])):
                kind=groups[name]
                xy=lamp[:,:2]
                center=(xy.min(0)+xy.max(0))*.5
                z=float(lamp[:,2].min())
                # Uniform samples along strip lights and on the outer
                # diffuser of pole lights, just below the emitting surface.
                _,_,axes=np.linalg.svd(xy-center,full_matrices=False)
                line=axes[0]
                length=float(np.ptp(xy@line))
                if kind in ('street','lake'):
                    phase=np.arange(8)*math.pi/4
                    offsets=np.column_stack([np.cos(phase),np.sin(phase)])*.17
                    power=40 if kind=='street' else 13.5
                    reach=20 if kind=='street' else 12
                elif length>1:
                    count=12
                    offsets=length*((np.arange(count)[:,None]+.5)/count-.5)*line
                    power=length*1.45
                    reach=10
                else:
                    phase=np.arange(4)*math.pi/2
                    offsets=np.column_stack([np.cos(phase),np.sin(phase)])*.064
                    power=3.4 if kind=='entrance' else .91
                    reach=8
                samples=np.column_stack([center+offsets,np.full(len(offsets),z-.031)]).astype('f')
                sources.append((kind,center,z,samples,power,reach))
    counts=Counter(q[0] for q in sources)
    print('Emitting fixtures',dict(counts),flush=True)
    assert counts['street']==12 and counts['willow']==counts['jun']==11
    assert counts['entrance']==3
    return sources


def illuminate(raw,sources,key,width):
    cx,cy,span=SITES[key]
    base,props,_=inspect_mesh(raw,cx,cy,span)
    ground=acceleration(base)
    scene=acceleration(props)
    axis=((np.arange(width,dtype='f')+.5)/width-.5)*span
    image=np.zeros((width,width),dtype='f')
    start=time.monotonic()
    lamps=[lamp for lamp in sources if np.max(np.abs(lamp[1]-[cx,cy]))<span/2+lamp[-1]]
    covered=0
    for first in range(0,width,32):
        block=image[first:first+32]
        xy=np.column_stack([np.tile(axis+cx,len(block)),np.repeat(cy-axis[first:first+len(block)],width)])
        origin=np.empty((len(xy),3),dtype='f')
        origin[:,:2]=xy
        origin[:,2]=22.
        ray=np.zeros_like(origin)
        ray[:,2]=-1
        d=ground.run(origin,ray,query='DISTANCE',dists=np.full(len(ray),29.,'f'))
        origin[:,2]=22.-d+.014
        flux=block.ravel()
        for kind,center,high,samples,power,reach in lamps:
            if abs(center[1]-xy[0,1])>reach+len(block)*span/width:continue
            x,y=(xy-center).T
            square=x*x+y*y
            idx=np.flatnonzero((square<reach**2)&(origin[:,2]<high)&(d<29))
            if len(idx)==0:continue
            fade=np.minimum(1.,(reach**2-square[idx])/(.55*reach**2))
            means=power*fade*fade*(3.-2.*fade)/len(samples)
            p=origin[idx]
            intensity=np.zeros(len(idx),dtype='f')
            for lamp in samples:
                delta=lamp-p
                dist2=np.einsum('ij,ij->i',delta,delta)
                distance=np.sqrt(dist2)
                direction=delta/distance[:,None]
                limit=np.maximum(.001,distance-.02)
                hit=scene.run(p,direction,query='DISTANCE',dists=limit.copy())
                unblocked=hit>=limit-1e-4
                intensity+=unblocked*direction[:,2]/np.maximum(1.,dist2)
                covered+=int(unblocked.sum())
            flux[idx]+=means*intensity
    assert np.isfinite(image).all() and image.max()>.65
    print(key,'fixtures near tile',len(lamps),'visible ray count',covered,
          'linear light peak',round(float(image.max()),3),'area > .1',int((image>.1).sum()),
          round(time.monotonic()-start,2),'s',flush=True)
    # Encode square root irradiance. Decoding squares the sampled value.
    pixels=np.rint(np.sqrt(np.clip(image*.5,0,1))*255).astype('uint8')
    return Image.fromarray(pixels).filter(ImageFilter.GaussianBlur(.64))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',type=Path,default=Path('build/east.glb'))
    parser.add_argument('--output',type=Path,default=Path('public/models/east-lamps.png'))
    parser.add_argument('--width',type=int,default=768)
    args=parser.parse_args()
    assert 96<=args.width<=1536 and args.width%32==0
    result=Image.new('L',(args.width*2,args.width*2))
    with args.model.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as raw:
        fixtures=luminaires(raw)
        for k,site in enumerate(['willow','jun','court']):
            pic=illuminate(raw,fixtures,site,args.width)
            result.paste(pic,(k%2*args.width,k//2*args.width))
        meta={'source':hashlib.sha256(raw).hexdigest(),'width':args.width,'bounds':SITES,
              'sources':[[kind,*map(float,xy),z,len(samples)] for kind,xy,z,samples,_,_ in fixtures]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    result.save(args.output,optimize=True)
    Path('build',args.output.stem+'-report.json').write_text(json.dumps(meta,indent=2))
    print('LAMPS PASS',args.output,args.output.stat().st_size,flush=True)


if __name__=='__main__':
    main()
