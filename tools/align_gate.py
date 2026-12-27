"""Estimate the Zhengde Road camera for the school photograph by Ma Taiwei.

All calibration targets are visible features in the public album. The same
model used to construct these correspondences cannot establish survey accuracy.
Image plane width 1308 pixels, height 981. See model/landmarks.py and entrygate.py.
"""
from math import pi, sin, cos, atan2
import numpy as np
from scipy.optimize import least_squares
from align_chongli import basis

# Position, followed by image coordinates. Distant tree lines and buildings are
# deliberately excluded. Both booth targets use the midpoint of the roof fascia.
ties=[
    (354,5.5,11.6,657,453),
    (355.29,5.5,10.34,657,487),
    (355.29,5.5,9.516,657,510),
    (355.645,.751,3.567,513,690),
    (355.645,10.571,3.567,807,691),
    (355.687,5.661,2.691,661,717),
    (355.676,5.661,1.871,661,742),
    (356.435,.616,.184,505,795),
    (356.435,10.706,.184,808,796),
    (354,-7.86,.2,271,779),
    (354,18.86,.2,1051,780),
    (354,-7.86,6.405,276,612),
    (354,18.86,6.405,1043,612),
    (355.59,-10.77,3.70,178,688),
    (355.59,21.77,3.70,1142,689),
    (359.22,16.923,3.792,1044,705),
    (367,-.44,.194,366,920),
    (367,11.44,.194,903,920),
]
world=np.array(ties)[:,:3]
expected=np.array(ties)[:,3:]
def project(params):
    x,y,z,a,pitch,f=params
    h,v,d=((world-[x,y,z]) @ basis(-pi/2+a,pitch).T).T
    return np.array([654+f*h/d,490.5-f*v/d]).T
def residual(params):
    x,y,z,a,pitch,f=params
    return np.r_[(project(params)-expected).ravel(),(y-5.5)*5,(x-391)*.36,(z-10.2)*2,a*120,pitch*38]
def describe(name,params):
    x,y,z,a,pitch,f=params
    direction=basis(-pi/2+a,pitch)[2]
    centre=np.array([x,y,z])
    aim=centre+(354-x)/direction[0]*direction
    r=project(params)-expected
    err=np.linalg.norm(r,axis=1)
    print(name,'lens',round(f*36/1308,4),'eye',centre.round(4),'aim',aim.round(4))
    print('errors, px',np.percentile(err,[10,50,90,100]).round(2))
    print('residuals',r.round(1).tolist())
if __name__=='__main__':
    start=[391,5.48,10.18,atan2(.0,37),atan2(.26,37),25.8*1308/36]
    describe('original',start)
    for f0,f1 in [(910,1120),(720,1620)]:
        fit=least_squares(residual,start,bounds=([376,3.9,6,-.06,-.14,f0],[411,7.1,15,.06,.11,f1]),loss='soft_l1',f_scale=8)
        describe('fit',fit.x)
