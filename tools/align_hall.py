"""Check the courtyard camera against architectural tie points visible in SZPU
photo 柳园F-G栋 (张雷), referenced on a 942 × 628 image plane. Units are metres
in the local F block frame. Lens shift is included for vertical corrections.
"""
from math import sin,cos,radians,degrees
import numpy as np
from scipy.optimize import least_squares

data=[
    [34.94,-15.71,30.6,91,186],
    [34.94,-4.54,33.,318,142],
    [35.,-4.51,8.21,336,571],
    [46.12,23.61,30.67,841,71],
    [46.13,18.98,33.,748,1],
    [3.71,-4.55,33.,391,307],
    [3.71,6.04,33.,486,307],
    [3.71,-4.55,8.31,402,543],
    [3.72,6.42,8.36,494,544],
    [14.97,14.74,33.,577,269],
    [15.08,17.88,33,622,269],
    [11.33,7.57,12.15,527,505],
]
points=np.array(data)
def project(p):
    x,y,z,a,t,f,c=p
    d=points[:,:3]-[x,y,z]
    u=d@[sin(a),cos(a),0]
    v=d@[sin(t)*cos(a),-sin(t)*sin(a),cos(t)]
    w=d@[-cos(a)*cos(t),sin(a)*cos(t),sin(t)]
    return np.column_stack([471+f*u/w,c-f*v/w])

def residual(p):
    return np.r_[(project(p)-points[:,3:]).ravel(),(p[2]-8.2)*20,(p[-1]-314)*.14]

guess=[58,7,8.4,-.03,.19,524,314]
for limit in [True,False]:
    low=[53,2,7.35,-.24,-.03,305,313.96 if limit else 210]
    high=[75,14,10,.24,.65,910,314.03 if limit else 544]
    result=least_squares(residual,guess,bounds=(low,high),loss="soft_l1",f_scale=12)
    x,y,z,yaw,pitch,f,c=result.x
    a=radians(-10)
    def world(u,v,h):
        return [round(q,3) for q in (-83.22+cos(a)*u-sin(a)*v,346.4+sin(a)*u+cos(a)*v,h)]
    print("fit",result.x.round(2))
    print("lens",f*36/942,"shift y",(c-314)/942,"eye",world(x,y,z),
        "aim",world(x-48*cos(yaw)*cos(pitch),y+48*sin(yaw)*cos(pitch),z+48*sin(pitch)))
    print("ties / errors [px]",np.c_[points[:,3:],(project(result.x)-points[:,3:]).round(1)].tolist())
