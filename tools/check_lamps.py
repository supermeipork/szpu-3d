"""Projection and occlusion checks for the night ground texture."""
from pathlib import Path
from PIL import Image
import hashlib,json
import numpy as np

meta=json.loads(Path('build/east-lamps-report.json').read_text())
with Path('build/east.glb').open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()==meta['source']
assert meta['width']==768
grid=np.array(Image.open('public/models/east-lamps.png'))
assert grid.shape==(1536,1536)
assert not grid[768:,768:].any()
assert 27000 < (grid>150).sum() < 70000
centres={'willow':(25,280,84,0,0),'jun':(-181,207,84,1,0),'court':(-54,349,58,0,1)}
def local(key,x,y):
    cx,cy,span,u,v=centres[key]
    return int(768*(u+.5+(x-cx)/span)),int(768*(v+.5-(y-cy)/span))
tests=0
for kind,x,y,z,num in meta['sources']:
    if kind!='street' and not (kind in ('willow','jun') and num==12):continue
    key='jun' if x<-123 else 'court' if x<-18 else 'willow'
    u,v=local(key,x,y)
    cx,cy,span,ix,iy=centres[key]
    if max(abs(cx-x),abs(cy-y))>.47*span:continue
    tile=grid[v-17:v+18,u-17:u+18]
    low,med,hi=np.quantile(tile,[.05,.5,.95])/255
    if kind=='street':
        assert med>.48 and hi>.57,(key,x,y,low,med,hi)
    else:
        # The canopy strip lights spill past the cabin, but the opaque
        # shell occludes rays that would illuminate the opposite pavement.
        assert hi>.53 and low<.06,(key,x,y,low,med,hi)
    tests+=1
assert tests>=16,tests
for key,x,y in [('willow',35.57,285.36),('jun',-202.51,226.79)]:
    i,j=local(key,x,y)
    assert np.max(grid[j-4:j+5,i-4:i+5])<8,(key,i,j)
    print(key,'floor under guard booth',grid[j,i])
print('LIGHT FIELD PASS',tests,'local photometry checks')
