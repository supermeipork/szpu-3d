"""Check clearance at the main portal in the uncompressed east GLB.

This tests geometric consistency of the model, not safe walking dimensions
in the real campus. The data on the student approaches are checked separately.
"""
import json,struct
from pathlib import Path
from math import sqrt,hypot
import numpy as np
from shapely.geometry import Point, box

land=json.loads(Path("build/east-land.json").read_text())
arch=box(352.71,5.5-23.14,355.29,5.5+23.14)
rooms=[box(350.27,y-2.29,355.68,y+2.29) for y in (5.5-16.27,5.5+16.27)]
borders=[]
for x,y,z,r,h,a,t in land["avenue"]:
    if not 326<x<376 or abs(y-5.5)>37:
        continue
    distance=min(q.distance(Point(x,y)) for q in [arch,*rooms])
    borders.append(distance-.066*r)
assert min(borders)>.21,min(borders)
print('Arch and lodge clearance to trunks, plan',round(min(borders),2))
with Path('build/east.glb').open('rb') as f:
    n=struct.unpack('<4sIII4s',f.read(20))[3]
    data=json.loads(f.read(n))
    def positions(name):
        mesh=next(m for m in data['meshes'] if m['name']=='01 正门 · '+name)
        p=mesh['primitives'][0]
        a=data['accessors'][p['attributes']['POSITION']]
        v=data['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not v.get('byteStride')
        f.seek(28+n+v['byteOffset']+a.get('byteOffset',0))
        xyz=np.frombuffer(f.read(12*a['count']),dtype='<f4').reshape(-1,3)
        return xyz[:,[0,2,1]]*np.array([1.,-1.,1.])
    steel=positions('校名墙与拱门 · metal')
    assert abs(steel[:,2].max()-11.6)<.003
    arch_pts=steel[(abs(steel[:,0]-355.29)<.005)&(abs(steel[:,1]-5.5)>.20)]
    for r in (31.1,31.1-.824):
        radii=np.hypot(arch_pts[:,1]-5.5,arch_pts[:,2]+31.1-10.34)
        angles=arch_pts[abs(radii-r)<.004,1]
        assert len(np.unique(np.round(angles,3)))>=90
    lights=positions("校名墙与拱门 · light")
    assert len(lights)>250 and np.ptp(lights[:,0]) > 1.5
    cover=positions('折叠遮阳伞 · stone')
    assert 2.73<cover[:,2].max()<3.17
    edge=positions("车道及分隔栏 · metal")
    assert len(edge)>1000
    for sign in (-1,1):
        q=edge[(edge[:,0]>356)&(edge[:,0]<361.8)&((edge[:,1]-5.5)*sign>0)]
        dist=np.abs(q[:,1]-5.5)
        free=min(dist[dist>7.78])-max(dist[dist<7.78])
        assert free>=3.2,free
    print("Main arch, soffit lights, barrier lanes, parasol PASS")

