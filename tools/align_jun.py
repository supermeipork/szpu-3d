"""Reconstruct the E tower close-up from 1308 × 872 image coordinates.

Use only wall panels, balcony edges and roof ties visible in the university's
public Junyuan image. The camera must clear the building on the other side.
"""
import numpy as np
from math import sin,cos,atan,degrees
from scipy.optimize import least_squares
from align_chongli import basis

floor=3.45
top=10.795+7*floor
a=.2546649
def p(u,v,h):
    return [-201.34734+u*cos(a)-v*sin(a),232.35598+v*cos(a)+u*sin(a),top+h]
# Upper facade, panel lines, two balcony levels, sign, louvres. Metres.
data=[
 [2.50,-1.43,2.02,511,224],
 [11.85,-1.43,2.02,873,183],
 [11.85,-1.43,-.09,873,271],
 [11.85,-1.43,-3.54,882,432],
 [11.85,-1.43,-6.99,889,592],
 [2.50,-1.43,-.09,511,317],
 [6.71,-1.55,-2.02,680,368],
 [5.37,-1.55,-2.02,636,378],
 [9.04,-1.43,-.07,763,279],
 [9.04,-1.43,-3.52,766,446],
 [9.04,-1.43,-6.97,766,601],
 [1.86,-1.59,-2.63,505,431],
 [1.86,-1.59,-6.08,499,574],
]
uv=np.array([pt[-2:] for pt in data])
xyz=np.array([p(*pt[:3]) for pt in data])

def project(cam,points=xyz):
    x,y,z,d,t,f=cam
    u,v,w=(points-[x,y,z])@basis(d,t).T if points.ndim==1 else ((points-[x,y,z])@basis(d,t).T).T
    return np.array([654+f*u/w,436-f*v/w]).T
def solve():
    for boundary in [202.0,215.25,218.5]:
        # Keep the floating camera between D and E, close to the axis of the street.
        def residual(cam):
            return np.r_[(project(cam)-uv).ravel(),max(0,cam[2]-24)*3]
        r=least_squares(residual,[-173,220,21,-.65,.41,1340],
           bounds=([-193.,boundary,16,-1.46,-.1,660],[-148,225,31,-.204,.95,3060]),
           loss='soft_l1',f_scale=7)
        x,y,z,d,t,f=r.x
        print("eye",r.x[:3].round(3).tolist(),"aim",(r.x[:3]+basis(d,t)[2]*25).round(3).tolist(),
              "lens",round(36*f/1308,3),"error",np.median(np.linalg.norm(project(r.x)-uv,axis=1)).round(1))
        print(np.round(project(r.x)-uv,1).tolist())
        for pts in [[(-193,226),(-185.5,228.5),(-182.5,233),(-176,232),(-194,222)]]:
            print('tree line',project(r.x,np.array([[x,y,24] for x,y in pts])).round(1).tolist())

if __name__=='__main__': solve()

