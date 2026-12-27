"""Ray trace local skylight occlusion on the two sloping residential streets.

Use the uncompressed Blender export, including linked bicycles and trees.
Coordinates here and in the atlas are Blender metres. This pass is static:
arrival time, direct sunlight and moving shadows still belong to the viewer.
"""
import argparse
from collections import Counter
from pathlib import Path
import hashlib, json, math, mmap, struct, time

import numpy as np
from PIL import Image, ImageFilter
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

SITES = {"willow": (25, 280, 84), "jun": (-181, 207, 84),
         "court": (-54, 349, 58), "gate": (347, 5.5, 74)}
RADIUS = 5.0
SUPPORT = ("地形基底 ·", "道路 · 人行步道 ·", "生活区 · 坡道铺装 ·", "生活区 · 路缘与标线 ·")
# Cutout foliage cards are not solid occluders. Avenue stems, roots, pots,
# parked wheels, steps, bollards, railings and the kiosks retain their mesh.
SKIP = {"crown0","crown1","crown2","crown3","city","cityroof","reservoir",
        "hills","water","palm","leaf","spray","groundflora","kiosk"}

def rotation(q):
    x,y,z,w=q
    return np.array([
        [1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
        [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
        [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]
    ],dtype='f')

def inspect_mesh(raw, cx, cy, span):
    magic,version,length,n,chunk = struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and length==len(raw) and chunk==b'JSON'
    doc=json.loads(raw[20:20+n])
    offset = 28+n
    assert len(doc['scenes'][0]['nodes'])==len(doc['nodes'])
    def access(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        size=dict(SCALAR=1,VEC3=3)[a['type']]
        assert 'byteStride' not in v and v['buffer']==0
        t={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        start=offset+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,t,a['count']*size,start).reshape(-1,3)
    extent=span/2+RADIUS+.2
    low=np.array([cx-extent, -2, -cy-extent],dtype='f')
    high=np.array([cx+extent, 18, -cy+extent],dtype='f')
    counts=Counter()
    receivers, casters=[],[]
    for node in doc['nodes']:
        assert 'matrix' not in node and 'children' not in node
        mesh=doc['meshes'][node['mesh']]
        setup=mesh['name'].startswith(SUPPORT)
        for prim in mesh['primitives']:
            mat=doc['materials'][prim['material']]['name']
            if mat in SKIP:continue
            pid=prim['attributes']['POSITION']
            bounds=doc['accessors'][pid]
            if 'translation' in node:
                pos=np.array(node['translation'],dtype='f')
                s=np.array(node['scale'],dtype='f')
                lower=np.array(bounds['min'],dtype='f')
                upper=np.array(bounds['max'],dtype='f')
                radius=np.sqrt(np.sum((s*np.maximum(abs(lower),abs(upper)))**2))
                if np.any(pos+radius<low) or np.any(pos-radius>high):continue
                v=(access(pid)*s) @ rotation(node['rotation']).T + pos
            else:
                if np.any(np.asarray(bounds['min'])>high) or np.any(np.asarray(bounds['max'])<low):continue
                v=access(pid)
            faces=access(prim['indices'])
            if (v.min(0)<low).any() or (v.max(0)>high).any():
                keep=np.ones(len(faces),bool)
                for k in range(3):
                    a=v[:,k]
                    keep &= ~(a[faces]<low[k]).all(axis=1)
                    keep &= ~(a[faces]>high[k]).all(axis=1)
                faces=faces[keep]
            if cx>300 and not setup and mat=="stone" and len(faces):
                # The gate uses several stacked strips for the grid, arrows
                # and crossing. Ignore only the flat paint layer when casting.
                z=v[:,1][faces]
                paint=(z.min(1)>.136)&(z.max(1)<.241)&(np.ptp(z,axis=1)<.041)
                faces=faces[~paint]
            if not len(faces):continue
            counts[mat]+=1
            # Undo the standard glTF up-axis conversion.
            tri=v[faces][:,:,[0,2,1]].copy(order='C')
            tri[:,:,1]*=-1
            (receivers if setup else casters).append(tri)
    print('Local meshes',dict(counts),flush=True)
    assert counts['metal'] and counts['stone'] and counts['paving']
    return receivers,casters,counts

def acceleration(chunks):
    surfaces=np.concatenate(chunks)
    chunks.clear()
    scene=EmbreeScene()
    TriangleMesh(scene,surfaces)
    print('Triangles',len(surfaces),flush=True)
    return scene

def tile(raw,key,width,samples):
    cx,cy,span=SITES[key]
    base,props,counts=inspect_mesh(raw,cx,cy,span)
    ground=acceleration(base)
    obstacles=acceleration(props)
    rng=np.random.default_rng(7952)
    # Cast down to the actual walking surface before integrating the diffuse
    # hemisphere. This respects the changing grade and raised pavements.
    axis=((np.arange(width,dtype='f')+.5)/width-.5)*span
    image=np.ones((width,width),dtype='f')
    start=time.monotonic()
    for first in range(0,width,32):
        block=image[first:first+32]
        xy=np.column_stack([np.tile(axis+cx,len(block)),np.repeat(cy-axis[first:first+len(block)],width)])
        origin=np.empty((len(xy),3),dtype='f')
        origin[:,:2]=xy
        origin[:,2]=22.
        ray=np.zeros_like(origin)
        ray[:,2]=-1
        d=ground.run(origin,ray,query='DISTANCE',dists=np.full(len(ray),29.,'f'))
        assert np.mean(d<29)>.995, (key,first,d.max())
        origin[:,2]=22.-d+.011
        # Uniform turns with a fixed per-texel phase reduce aligned streaks
        # from the spokes, railings and narrow supports.
        angle=rng.random(len(ray),dtype='f')*(2*math.pi)
        ca,sa=np.cos(angle),np.sin(angle)
        missing=np.zeros(len(ray),'f')
        for j in range(samples):
            radial=math.sqrt((j+.5)/samples)
            phi=2.39996323*j
            a,b=radial*math.cos(phi),radial*math.sin(phi)
            ray[:,0]=ca*a-sa*b
            ray[:,1]=sa*a+ca*b
            ray[:,2]=math.sqrt(1-radial*radial)
            hit=obstacles.run(origin,ray,query='DISTANCE',dists=np.full(len(ray),RADIUS,'f'))
            missing+=np.maximum(0.,1.-hit/RADIUS)**2
        block[:]=1.-missing.reshape(block.shape)/samples
        if first%256==0:
            print(key,first,width,round(time.monotonic()-start,2),'s',flush=True)
    assert np.isfinite(image).all() and image.min()<.29 and image.max()>.98
    print(key,'visibility',np.round(np.percentile(image,[1,5,25,50,90]),4),flush=True)
    pic=Image.fromarray(np.rint(image*255).astype('uint8'))
    return pic.filter(ImageFilter.GaussianBlur(.89)),counts

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path,nargs='?',default=Path('build/east.glb'))
    parser.add_argument('--output',type=Path,default=Path('public/models/east-contact.png'))
    parser.add_argument('--width',type=int,default=1536)
    parser.add_argument('--samples',type=int,default=48)
    args=parser.parse_args()
    assert 16<=args.width<=2048 and args.width%32==0
    result=Image.new('L',(2*args.width,2*args.width))
    counts={}
    with args.model.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as raw:
        digest=hashlib.sha256(raw).hexdigest()
        for k,key in enumerate(SITES):
            pic,counts[key]=tile(raw,key,args.width,args.samples)
            result.paste(pic,(k%2*args.width,k//2*args.width))
            assert counts[key]["cycle"]==[83,122,31,0][k],key
    args.output.parent.mkdir(parents=True,exist_ok=True)
    result.save(args.output,compress_level=6)
    report={'source':digest,'sites':SITES,'tile_size':args.width,'samples':args.samples,'materials':counts}
    Path('build',args.output.stem+'-trace.json').write_text(json.dumps(report,indent=2))
    print('PASS',args.output,args.output.stat().st_size,flush=True)
if __name__=='__main__':
    main()
