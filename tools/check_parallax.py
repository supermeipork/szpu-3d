"""Verify the projection under every allowed offset. Compare with source GLBs
when supplied, including their complete unmodified photographic data."""
from pathlib import Path
import argparse, json
from depth_data import raw_depth
import numpy as np
from unpack_survey import unpack

parser=argparse.ArgumentParser()
parser.add_argument("folder",nargs="?",type=Path,default=Path('public/survey'))
parser.add_argument('--prior',type=Path)
args=parser.parse_args()
def signed_area(uv,indices):
    a,b,c=uv[indices.T]
    dx,dy=(b-a).T
    ex,ey=(c-a).T
    return dx*ey-dy*ex

total=risks=0
lower=upper=1
items=json.loads(Path("src/catalog.json").read_text())
for info in items:
    name=info['slug']
    file=args.folder/(name+'.glb')
    truth,photo,_=unpack(file,info)
    if args.prior:
        before,jpg,_=unpack(args.prior/file.name,info)
        assert photo==jpg, (file,'image')
        assert all(np.array_equal(before[k],m) for k,m in truth.items()),(file,'geometry')
    d=raw_depth(file)
    pos=truth['xyz'].astype('d')
    orig=-pos[:,2]
    assert d.shape==orig.shape and d.min()>=info['near']*.999 and d.max()<=info['far']*1.001
    aspect=info['width']/info['height']
    lens=info['lens']/36
    coeff=np.array([lens,-lens*aspect])
    raw=pos[:,:2]*coeff/orig[:,None]+.5
    safe=pos*d[:,None]/orig[:,None]
    projected=safe[:,:2]*coeff/d[:,None]+.5
    assert np.max(np.abs(projected-raw))<1e-7
    tri=truth['tri']
    standard=signed_area(raw,tri)
    risk=np.zeros(len(standard),dtype='?')
    travel={'jun':.0043,'gate':.015}.get(name,.0091)
    low,high=1.,1.
    for x,y in ((1,1),(1,-1),(-1,1),(-1,-1)):
        shift=travel*info['near']*np.array([x,-.83*y/aspect])/lens
        original=(pos[:,:2]-shift)*coeff/orig[:,None]+.5
        moved=(safe[:,:2]-shift)*coeff/d[:,None]+.5
        ratios=signed_area(moved,tri)/standard
        risk|=signed_area(original,tri)/standard<=0
        low=min(low,ratios.min())
        high=max(high,ratios.max())
        assert low>.73 and high<1.27,(file,low,high)
    risks+=int(risk.sum())
    total+=len(standard)
    lower=min(lower,low)
    upper=max(upper,high)
    print(name,len(tri),risk.sum(),'-> 0',round(low,4),round(high,4))
assert len(items)==22
print('PARALLAX PASS',len(items),'views',total,'faces,',risks,'possible inversions before fit, 0 after')
print('Relative projected triangle area range',round(lower,5),round(upper,5))
if args.prior: print('All JPEG bytes, source positions, UVs and face indices unchanged')
