"""Calibrate the lake-side drone view from photographed roof and foundation points.

Reference image: 马太炜, 柳园学生宿舍航拍, 1308 x 735 at the native aspect.
Coordinates are from the roof outlines in the local Blender frame, metres.
Use the residuals to judge the extent to which one pinhole camera explains
the photo. Occluded foundations and the water tower have low weights.
"""
import numpy as np
from math import sin,cos,atan,degrees
from scipy.optimize import least_squares

# x y height u v weight
names = ('A west','A balcony','A east','A middle','B near','B corner','B wing','B end',
         'C west','C east','C base','D west','D east','D base','canteen','tank','shore')
ties = np.array([
  [-20.1,351.5,89.3,286,146,1.00],
  [19.5,344.6,89.3,446,161,1.00],
  [27.7,364.7,89.3,461,168,.64],
  [-17.9,351.2,33.4,298,422,.75],
  [34.6,338.3,96.2,521,150,1.00],
  [61.57,313.55,96.2,653,149,1.00],
  [65.7,298.3,85.9,684,177,.93],
  [85.8,294.6,85.9,764,177,.95],
  [38.2,256.7,31.3,623,418,1.00],
  [72.9,250.7,31.3,826,420,1.00],
  [67.6,252.9,5.5,782,541,.7],
  [-14.7,307.3,34.0,302,434,.89],
  [20.0,301.4,34.0,514,432,.95],
  [-5,305,8.3,365,519,.45],
  [89.2,187.4,13.5,1234,554,.5],
  [124.17,268.2,37.9,1007,322,.68],
  [4.4,274.9,0.2,552,598,.4],
])
def uv(p):
    x,y,z,a,t,f=p
    r=ties[:,:3]-[x,y,z]
    u=r@[cos(a),-sin(a),0]
    v=r@[-sin(t)*sin(a),-sin(t)*cos(a),cos(t)]
    d=r@[cos(t)*sin(a),cos(t)*cos(a),sin(t)]
    return np.array([654+f*u/d,367.5-f*v/d]).T

def residual(p):
    return ((uv(p)-ties[:,3:5])*ties[:,5:6]).ravel()
def fit():
    result=least_squares(residual,[65.,43.,73.,-.13,-.10,1250.],
        bounds=([-80,-175,25,-.84,-.97,500],[210,182,124,.47,.21,2920]),
        loss="soft_l1",f_scale=9)
    x,y,z,a,t,f=result.x
    aim=[x+266*sin(a)*cos(t),y+266*cos(a)*cos(t),z+266*sin(t)]
    for k,row in zip(names,uv(result.x)-ties[:,3:5]):print(k,row.round(1))
    print("eye",result.x[:3].round(3).tolist(),"aim",np.round(aim,3).tolist())
    print("lens",f*36/1308,"fov at 16/9",degrees(atan(1308*9/16/2/f))*2)
    print("median landmark deviation", round(np.median(np.linalg.norm(uv(result.x)-ties[:,3:5],axis=-1)),2))
    return result.x

if __name__=='__main__':fit()

