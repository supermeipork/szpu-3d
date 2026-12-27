"""Independent geometry and placement checks on the four ground bakes."""
from pathlib import Path
from PIL import Image
from collections import Counter
import argparse,hashlib,json,math
import numpy as np

parser=argparse.ArgumentParser()
parser.add_argument('--root',type=Path,default=Path('build'))
parser.add_argument('--image',type=Path,default=Path('public/models/east-contact.png'))
args=parser.parse_args()
meta=json.loads(Path('build/east-contact-trace.json').read_text())
assets=json.loads((args.root/'east-land.json').read_text())
with (args.root/'east.glb').open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()==meta['source']
assert meta['samples']==48 and meta['tile_size']==1536
im=Image.open(args.image)
assert im.mode=='L' and im.size==(3072,3072)
grid=np.asarray(im)
def texel(x,y):
    # This is the independent selection rule used by the real-time shader.
    if x>146:
        cx,cy,size,ix,iy,name=347,5.5,74,1,1,'gate'
    elif x< -123:
        cx,cy,size,ix,iy,name=-181,207,84,1,0,'jun'
    elif x< -18:
        cx,cy,size,ix,iy,name=-54,349,58,0,1,'court'
    else:
        cx,cy,size,ix,iy,name=25,280,84,0,0,'willow'
    assert [cx,cy,size]==meta['sites'][name]
    u,v=(x-cx)/size,(cy-y)/size
    assert max(abs(u),abs(v))<.48,(x,y,name)
    return int((ix+.5+u)*1536), int((iy+.5+v)*1536),name
rows=Counter()
contact=[]
for label,x,y,rot,scale,_,variant in assets['cycles']:
    half=(.463 if variant in (9,10) else .528)*scale
    for sign in (-1,1):
        i,j,site=texel(x+sign*half*math.cos(rot),y+sign*half*math.sin(rot))
        rows[site]+=1
        contact.append(grid[j-1:j+2,i-1:i+2].min())
for name,n in [('willow',83),('court',31),('jun',122)]:
    assert rows[name]==2*n and meta['materials'][name]['cycle']==n
assert len(contact)==472
print("Wheels",dict(rows),"sky at tyre",np.percentile(contact,[0,50,90,99,100]))
assert np.median(contact)<227 and np.percentile(contact,95)<241
for route in ('willow','jun'):
    samples=json.loads((args.root/'paths.json').read_text())[route]['frames']
    road=[]
    for x,y,*_ in samples:
        i,j,site=texel(x,y)
        assert site==route
        road.append(grid[j,i])
    print(route,len(samples),'road',np.percentile(road,[0,50,100]))
    assert np.median(road)>231
# At the gate the cross-hatched no-parking paint should have no dark imprint.
i,j,_=texel(373,5.5)
h=grid[j-91:j+91,i-69:i+69]
print('Main gate paint', np.percentile(h,[1,25,90]))
assert np.percentile(h,25)>246
print('CONTACT PASS')
