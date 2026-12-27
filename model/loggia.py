"""Detail visible in the north-facing close-up of Junyuan, looking toward E.

The 13 points in tools/align_jun.py locate the massing. A/C grilles, clothing,
window subdivisions and coping details are inferred from the visible floors.
"""
from kit import *

WALL = "f6f6f4"
INK = "253c50"
EDGE = "9a9fa5"
RIM = "424e59"

def garment(f, x, y, b, w, h, c, seed):
    # Cut garments, not decals. Each fold turns toward or away from the light.
    # The local random stream never shifts tree or furnishing placement.
    r=random.Random(seed)
    yaw=r.uniform(-.8,1.1)
    dx,dy=cos(yaw),sin(yaw)
    def pt(s,offset,t):
        return f(x+dx*w*s-dy*offset,y+dy*w*s+dx*offset,b-t)
    tone=r.choice(['64788a','c4c9c9','364148','e1d1c8'])
    beam(f(x,y,b+.15),f(x,y,b+.042),.007,tone,3)
    for s in [-1,1]:
        beam(pt(0,0,.042),pt(s*.37,0,.135),.0065,tone,3)
    form=r.random()
    skew=r.uniform(-.024,.024)
    for j in range(4):
        u=j*.25-.5
        v=u+.25
        def column(i):
            k=i*.25-.5
            return [pt(k*.84,0,.074+abs(k)*.154),
                    pt(k,(-1)**i*.018,.28),
                    pt(k*.93+skew*3,(-1)**i*.029+skew,h+.013*sin(48*k+1)+skew*k)]
        a,d=column(j),column(j+1)
        quad(a[0],a[1],d[1],d[0],c)
        if form>.78 and j in [1,2]:
            # Trouser legs.
            if j==1: d[2]=pt(-.063,-.011,h)
            else: a[2]=pt(.063,.022,h)
        quad(a[1],a[2],d[2],d[1],tinted(c,1.01 if j%2 else .942))
    if form<.56:
        hem=min(h*.89,r.choice([.37,.43,.62]))
        for s in (-1,1):
            quad(pt(s*.37,.009,.116),pt(s*.443,.028,.313),
                 pt(s*.595,skew,hem),pt(s*.772,skew,hem-.084),c)
            quad(pt(s*.37,.009,.116),pt(s*.772,skew,hem-.084),
                 pt(s*.732,-.042,.22),pt(s*.467,-.016,.14),tinted(c,.961))

def screen(f,a,z):
    # The grille projects forward of the glass, with a narrow reveal beneath.
    from halls import window
    # Recessed louvres below the vertical windows.
    f=frame(*f(.12,.112),a)
    def part(u,v,b,w,d,h,c=WALL):
        box(*f(u,v),b,w,d,h,c,a)
    part(1.54,-.545,z-.11,2.05,1.135,3.45,'e7e8e8')
    window(f,a,1.55,-1.123,z+.23,1.68,2.95,'263e51')
    for x in [.78,1.25,2.29]:
        part(x,-1.178,z+.29,.067,.094,2.84,'34485a')
    part(1.52,-1.177,z+2.704,1.556,.093,.105,'34485a')
    part(1.52,-1.367,z+3.074,2.109,.645,.379)
    part(1.52,-1.248,z+.041,1.935,.248,1.068,'666d6a')
    for x in [.516,1.491,2.478]:
        part(x,-1.464,z-.021,.112,.312,1.226)
    for j in range(8):
        y=z+.034+j*.123
        part(1.5,-1.536,y,2.036,.129,.051,'e3e4db')
    part(1.516,-1.47,z+.954,2.13,.44,.226)

def condenser(f,a,z):
    # On the short return wall inside the balcony.
    def part(u,v,b,w,d,h,c):
        box(*f(u,v),b,w,d,h,c,a)
    part(9.292,-.61,z+1.916,.437,.865,.786,"ddd9cf")
    part(9.311,-1.051,z+2.02,.276,.026,.518,"58676a")
    for v in [-.9,-.342]:
        part(9.316,v,z+1.846,.571,.054,.062,"697578")
    for j in range(5):
        part(9.314,-1.071,z+2.041+j*.107,.252,.019,.026,'c0c5c5')
    for k in range(3):
        part(9.316,-1.094,z+1.443+k*.143,.58,.212,.046,'98a3a8')
    beam(f(9.384,-.963,z+1.986),f(9.547,-.463,z+1.686),.027,'8d8f86',6)

def corner(f,a,w,z,letter):
    from halls import step,railings,window
    top=z+7*step
    # The plate fits only the front edge. Leave the surveyed rear corner,
    # footprint, storey spacing and long galleries in their original planes.
    w=w-.178
    front=9.095
    rand=random.Random(449+ord(letter))
    def part(u,v,b,sx,sy,h,c=WALL):
        box(*f(u,v),b,sx,sy,h,c,a)
    # Full-height white panels. Thin butt joints line up across the wall.
    part(5.77,-.69,z-.43,6.65,1.48,top-z+2.485)
    for u,begin,end in [(3.56,0,7),(5.03,0,5),(5.91,2,6),(6.67,6,7),(7.54,0,7)]:
        part(u,-1.435,z+begin*step,.018,.021,(end-begin)*step+(1.997 if end==7 else 0),EDGE)
    part(2.677,-1.453,z-.46,.405,.473,7*step+1.025)
    part(1.537,-.784,top-.179,2.69,1.696,.69)
    part(1.537,-1.518,top+.088,2.69,.321,.429)
    # The mark in the photograph has a thin, square-stem E.
    for j,ch in enumerate('均园'):
        glyph(ch,f(5.855,-1.526,top-1.498-.947*j),.662,.749,a,INK,'sign',.056)
    if letter=='E':
        part(6.541,-1.513,top-2.872,.212,.137,1.861,INK)
        for dz,width in [(-2.872,1.096),(-2.031,1.056),(-1.213,1.096)]:
            part(6.646+width/2,-1.513,top+dz,width,.137,.212,INK)
    else:
        glyph(letter,f(7.078,-1.53,top-1.96),1.334,1.828,a,INK,'sans',.061)
    # The parapet returns around an open corner. The gray guard panels do
    # not have a solid white pier at the exposed outer edge.
    length=w-front
    center=w-length*.5
    side=frame(*f(w-.075,-1.371),a+pi*.5)
    for j in range(7):
        b=z+step*j
        part(5.77,-1.44,b+step-.086,6.65,.018,.022,'7a848e')
        part(center,-.681,b-.138,length,1.493,.244,'c6c8c5')
        part(center,-1.321,b-.336,length,.217,1.172,'a6a5a5')
        part(w-.114,-.584,b-.336,.228,1.327,1.172,'a8a7a5')
        part(center,-1.32,b+.824,length,.253,.047,'82868b')
        part(w-.113,-.57,b+.824,.236,1.32,.047,'83878c')
        railings(f,a,center,-1.365,b+.866,length,.37,RIM)
        railings(side,a+pi*.5,.727,0,b+.866,1.482,.37,RIM)
        window(f,a,10.404,-.039,b+.109,2.467,2.626,rand.choice(['263c4b','314450','233744']))
        part(10.44,-.097,b+.211,.118,.114,2.364,'727e86')
        # Fine vertical safety wires close the exposed part above the rail.
        # Keep the three heavier frame members behind the drying poles.
        for n in range(1,20):
            x=front+length*n/20
            part(x,-1.375,b+1.221,.012,.014,2.131,'545c60')
        for n in range(1,10):
            part(w-.034,-1.32+.133*n,b+1.222,.013,.012,2.134,'566267')
        for u in [9.305,10.49,11.62]:
            part(u,-.278,b+1.132,.024,.032,2.09,'47565d')
        condenser(f,a,b)
        part(10.748,-.841,b+2.91,2.09,.037,.035,'8a918a')
        for u in [9.934,11.553]:
            part(u,-.841,b+2.908,.021,.033,.418,'797e7c')
        if j:
            count=([0,5,3,6,6,7,8][j] if letter=='E' else rand.randrange(3,7))
            for k in range(count):
                u=10.59+.234*(k-(count-1)*.5)+rand.uniform(-.042,.038)
                garment(f,u,-.841+rand.uniform(-.132,.12),b+2.756,rand.uniform(.28,.41),rand.uniform(.743,1.515),
                        rand.choice(['88a6b9','404f69','5c404e','dee2e8','df9caa','f9ece6','43596e','222739','ccb6bf','424152']),rand.randrange(1000000))
            if j in (2,6):
                # Small separate ridges and the curved stretched edge of a
                # towel folded over a second drying line at the corner.
                b0=b+1.906 if j==6 else b+1.504
                for x0 in [10.,11.435]:
                    beam(f(x0,-1.398,b+1.207),f(x0,-1.399,b0+.023),.016,'808b89',5)
                beam(f(10.,-1.399,b0),f(11.435,-1.399,b0),.009,'afb1b0',4)
                def p(i,r):
                    t=i/22
                    return f(10.017+t*1.401,-1.448-.068*r+.046*sin(i*1.941+r*.47),
                             b0-(.238+.031*r)*sin(t*pi)-.252*r+.024*sin(22*t+r))
                tint='eab2c9' if j==6 else '9db6cb'
                for k in range(22):
                    for r,s in [(0,.11),(.11,.847),(.847,.91),(.91,1.)]:
                        c='e1dfe2' if r in (0,.847) else tinted(tint,1+.062*sin(k*1.94))
                        quad(p(k,r),p(k,s),p(k+1,s),p(k+1,r),c)
        screen(f,a,b)
        if j>=4:
            # A second visible wash line and small clips in the short return.
            b0=b+2.602+.081*sin(j)
            part(10.632,-1.14,b0,1.701,.017,.017,'454b51')
            for n,c in enumerate(['ede5cc','4577a1','7c606b','bf8681']):
                part(10.05+.297*n,-1.142,b0-.046,.021,.017,.063,c)
    part(center,-.68,top-.084,length,1.5,2.139)
    part(7.077,1.531,top,9.265,3.109,2.055,WALL)
    # Narrow white return on the flanking wall in front of the next window stack.
    part(w+.017,1.236,z-.14,.717,2.458,top-z+2.159,WALL)
    def roof_guard(s,t,span,ybase):
        # The photograph shows a charcoal top bar with fine pickets in
        # front of the white sky. A heavier post finishes each four bays.
        a0=a if t==0 else a+pi*.5
        base=frame(*f(s,ybase),a0)
        for dz,depth in [(0,.026),(.415,.042)]:
            box(*base(span*.5,0.),top+2.044+dz,span+.023,.043,depth,'354555',a0)
        n=round(span/.126)
        for k in range(n+1):
            d=.043 if k%8==0 or k==n else .024
            box(*base(span*k/n,0),top+2.048,d,.032,.432,'3c4d5e',a0)
    roof_guard(2.452,0,w-2.452,-1.392)
    roof_guard(w,1,1.392,-1.392)
    roof_guard(w,0,.325,0)
    roof_guard(w+.325,1,2.462,0)
    roof_guard(w+.325,0,2.813,2.462)
    roof_guard(2.452,0,w-2.452,3.063)
    for j in range(1,8):
        part(w+.373,1.231,z+j*step-.095,.023,2.45,.022,EDGE)
    # The outer return continues to the corner of the projecting wing.
    part(w+1.771,2.627,top+.118,2.866,.328,1.941)
    part(w+1.771,2.535,top+1.89,2.921,.459,.168)
    for u in [3.27,8.64,11.218]:
        cylinder(*f(u,1.425),top+2.035,.039,rand.uniform(.421,1.16),'b5b5ae',6)

