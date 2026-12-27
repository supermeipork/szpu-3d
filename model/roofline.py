"""Equipment on Junyuan roofs.

The campus aerial view over the sports fields shows three parallel dark runs
and two breaks along the long edge. Pitch and steel frames are approximate.
"""
from kit import *


def arrays(f, a, w, z, name):
    group(name+" · 屋顶设备")
    # The local U axis goes west along the long gallery. V points inward.
    # Leave break points at the stair heads and a setback along the parapet.
    for u in (.249*w, .746*w):
        box(*f(u,4.42),z-.023,5.82,4.943,2.46,'e6e8e7',a)
        box(*f(u,4.42),z+2.441,6.074,5.17,.187,'dadcdd',a)
        box(*f(u,4.42),z+2.62,5.68,4.78,.072,'909998',a)
        for j in [-1,1]:
            box(*f(u+1.56*j,4.38),z+2.687,.984,1.09,.78,'c2c5be',a)
            cylinder(*f(u+1.56*j,4.38),z+3.46,.394,.123,'656e70',12)
            for d in [-1,1]:
                box(*f(u+.89*j,4.38+.41*d),z+2.691,.07,.07,.817,'9ea8ad:metal',a)
        for offset in (-2.46,2.46):
            for j in range(2):
                x=u+1.259*(1-2*j)
                box(*f(x,4.42+offset),z+.744,1.68,.124,1.039,'273e47:glass',a)
                for d in (-.51,.51):
                    box(*f(x,4.42+offset),z+1.235+d,1.773,.167,.058,'a7aeaa',a)
    spans=((.856,w*.249-3.32),(.249*w+3.34,.746*w-3.34),(.746*w+3.32,w-.856))
    for i in range(3):
        line=.79+2.483*i
        for start,end in spans:
            count=round((end-start)/1.358)
            step=(end-start)/count
            for d in (.036,1.878):
                level=z+.84-.31*d
                box(*f((start+end)/2,line+d),level,end-start+.12,.061,.072,'b4b9bb:metal',a)
                for j in range(0,count+1,2):
                    box(*f(start+j*step,line+d),z+.018,.066,.066,level-z,'959a96:metal',a)
            for j in range(count):
                x=start+j*step
                tint=('273c4a','374b58','2b4558','283a4a','375268')[(i*11+j*17)%5]
                def plate(u0,u1,b,t):
                    def pt(x,y):
                        return f(x,line+y,z+.918-.31*y+b)
                    quad(pt(u0,.025),pt(u1,.025),pt(u1,1.908),pt(u0,1.908),t)
                plate(x,x+step,0,'9cacae:metal')
                plate(x+.025,x+step-.025,.011,tint+':glass')
                plate(x+step*.5-.008,x+step*.5+.008,.016,'71828d:metal')
        # Exposed horizontal utility pipes run through the access gap.
        beam(f(.51,line+1.947,z+.22),f(w-.51,line+1.947,z+.22),.055,'bababa:metal',7)

