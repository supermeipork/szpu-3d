"""Fit approximate bearing and camera centre of the Chongli approach.

The image plane is the 1308 by 872 preview of the photograph by Zhang Lei.
Roof and balcony ties follow the footprint vertices of Liuyuan B (OSM) with
the balcony overhang included. Use the fit to back-project the foreground.
"""
import numpy as np
from math import *
from scipy.optimize import least_squares
pts=np.array([
    [34.62,338.31,95.56,478,38],
    [61.57,313.55,95.56,727,34],
    [61.57,313.55,20.30,793,614],
    [61.57,313.55,49.6,753,303],
    [34.62,338.31,50.01,388,309],
    [21,346,90,308,138],
    [22.2,353.68,22,132,587],
    [67.42,307.7,83.74,784,82],
],float)

def basis(a,t):
 return np.array([[cos(a),-sin(a),0],[-sin(t)*sin(a),-sin(t)*cos(a),cos(t)],
                 [cos(t)*sin(a),cos(t)*cos(a),sin(t)]])
def project(cam,p):
 x,y,z,a,t,f=cam
 u,v,d=(p-[x,y,z])@basis(a,t).T if p.ndim==1 else ((p-[x,y,z])@basis(a,t).T).T
 return np.array([654+f*u/d,436-f*v/d]).T
def residual(p):
 return np.r_[(project(p,pts[:,:3])-pts[:,3:]).ravel(),(p[2]-7.6)*20]
def solve():
 r=least_squares(residual,[29,292,7.39,.55,.57,512],bounds=([16,270,6.35,0,.1,304],[43,312,9.45,1.45,1.1,1181]),loss="soft_l1",f_scale=10)
 return r.x
def foot(cam,u,v,h):
 x,y,z,a,t,f=cam
 d=np.array([(u-654)/f,(436-v)/f,1])@basis(a,t)
 return (np.array([x,y,z])+d*((h-z)/d[2])).round(2)
if __name__=='__main__':
 cam=solve()
 x,y,z,a,t,f=cam
 print('fit',cam.round(3),'lens',round(36*f/1308,3),'aim',(np.array([x,y,z])+basis(a,t)[2]*45).round(2))
 print('projection',project(cam,pts[:,:3]).round(1))
 for h in [6.45,7,8,9]:
  print(h,[tuple(foot(cam,u,v,h).tolist()) for u,v in [(329,727),(712,727),(1173,693),(56,713),(116,784)]])
 for h in (9.91,13.73,16.54,17.75):
  print(h,project(cam,np.array([[19.6,346.,h],[34.6,338.,h]])).round(1))
