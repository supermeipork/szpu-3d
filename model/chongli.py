"""Chongli College at the top of the Zhengye incline, after the school's
Liuyuan photo by Zhang Lei. The long side of the raised bed parallels B.
The bridge leaves the ground level clear. The sign is free-standing.
"""
from buildings import *
from garden import tree
from halls import window
from borders import clump
import grades

rng=random.Random(488130)
stone='d5d8db'
light='f1f2eb'
rail='455461'
slate='37445f'
slabtop='ced1cb'
navy='233955'

def profile(f,u,v,zs,ze,l,d,h,c):
    p=[f(u+i*l,v+j*d,b+i*(ze-zs)) for b in (zs,zs+h) for i,j in ((0,0),(1,0),(1,1),(0,1))]
    emit(p,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)

def foot(f,l,r,b,d):
    return Polygon([f(x,y) for x,y in [(l,b),(r,b),(r,d),(l,d)]])
def gardenwall(blocks,free):
    group('柳园 · 崇理书院景墙')
    a=radians(-39.7)
    f=frame(42.18,300.55,a)
    def mold(u,v,z,w,d,h,c=stone): box(*f(u,v),z,w,d,h,c,a)
    # The lip, base, characters and planting are tied to distinct photo
    # landmarks. The wall leans outwards below the coping. In plan the soil
    # bed widens at the rear, keeping the public lane and crossing clear.
    lip=7.855
    lo,hi=-9.83,8.63
    near=-5.45
    top=[(lo,near),(hi,near),(13.82,-1.34),(13.82,4.96),(-14.73,4.96),(-14.73,-1.10)]
    def slope(z): return near-(lip-z)*.814
    def contour(z):
        return [(lo,slope(z)),(hi,slope(z)),*top[2:]]
    low=contour(4.32)
    blocks.append(Polygon([f(*p) for p in contour(5.06)]))
    # Reserve the original green strip in the master planting plan.
    # The collision footprint above follows the actual wall.
    free.append(foot(f,-14.5,18.,-1.8,8.12))
    for i in range(1,len(low)):
        j=(i+1)%len(top)
        quad(f(*low[i],4.32),f(*low[j],4.32),f(*top[j],lip),f(*top[i],lip),'a4a6a8')
        beam(f(*top[i],lip),f(*top[j],lip),.089,'cccfd5',6)
    emit([f(*p,lip-.012) for p in top],[tuple(range(len(top)))],'504633')
    mold((hi+lo)*.5,near+.098,lip-.019,hi-lo+.046,.337,.056,'99a2b5')
    def face(x,z,offset=0): return f(x,slope(z)-offset,z)
    def seam(x): return 5.69+1.962*(x-lo)/(hi-lo)
    # Thin aluminum seams on the granite facing and on the blue backing.
    quad(face(lo,4.30,-.017),face(hi,4.30,-.017),face(hi,lip,-.017),face(lo,lip,-.017),'58647c')
    for j in range(19):
        x=lo+j*(hi-lo)/19
        end=x+(hi-lo)/19-.011
        quad(face(x,4.3),face(end,4.3),face(end,seam(end)),face(x,seam(x)),rng.choice(['b0b6c7','b4bccc','bbc0d0']))
        quad(face(x,seam(x)+.017),face(end,seam(end)+.017),face(end,lip),face(x,lip),rng.choice(['657597','69799c','636f95']))
    for i in range(42):
        x=lo+.21+i*.392
        for j in range(7):
            z=lip-.176-.298*j
            if z<seam(x)+.14 or rng.random()>1.11-(i/43)**1.35:continue
            u=x+.141*(j%2)
            sign=1 if (i+j)%2 else -1
            l=.128
            emit([face(u+l,z-l*.74*sign,.011),face(u-l,z-l*.74*sign,.011),face(u,z+l*sign,.011),
                  face(u,z-l*.15*sign,.097)],[(0,1,3),(1,2,3),(2,0,3)],'e5e9f1')
    # Granite sign blocks. There is a small step between the name and crest.
    mold(-2.08,-4.928,lip,6.95,.764,.263,'d5ddea')
    for x in [-3.657,-.50]:
        mold(x,-4.862,lip+.236,3.141,.432,1.184,'b6c1da')
    mold(-4.02,-4.949,lip+.244,1.48,.426,1.121,'c2cce1')
    glyph('崇理书院',f(-1.31,-5.152,8.676),3.466,.818,a,'102845','brush',.063)
    # Blue shield, the small ribbon and the three folded arms visible above it.
    x,z=-4.02,8.706
    for s,c,y in [(1.,navy,-5.192),(.85,'e7e6ea',-5.222)]:
        v=[f(x+dx*s,y,z+dz*s) for dx,dz in [(-.378,.347),(0,.482),(.378,.347),(.378,-.217),(.279,-.349),(0,-.479),(-.279,-.349),(-.378,-.217)]]
        emit(v,[tuple(range(7,-1,-1))],c)
    # Each arm curls inward. This silhouette and the date can be seen on
    # the large 2048-pixel copy of the university photograph.
    for j in range(3):
        b=j*2*pi/3
        def v(pt):
            u,d=pt
            return f(x+u*cos(b)+d*sin(b),-5.259-.002*j,z+.148-u*sin(b)+d*cos(b))
        def curve(p,q,r,t):
            return [u*(1-t)**2+v*2*t*(1-t)+w*t*t for u,v,w in zip(p,q,r)]
        edge=[]
        for i in range(10):
            t=i/9
            v0=curve((-.03,.444),(.29,.287),(.081,-.014),t)
            v1=curve((-.03,.444),(-.303,.207),(-.068,-.097),t)
            v2=curve((-.029,.259),(.126,.152),(.081,-.014),t)
            v3=curve((-.029,.259),(-.174,.139),(-.068,-.097),t)
            edge.append((v(v0),v(v1),v(v2),v(v3)))
        for e1,e2 in zip(edge,edge[1:]):
            quad(e1[0],e1[2],e2[2],e2[0],'d27937')
            quad(e1[1],e1[3],e2[3],e2[1],'d77f3c')
    for sign in [-1,1]:
        emit([f(x+sign*xx,-5.273,z+zz) for xx,zz in [(.36,-.09),(.616,.011),(.558,-.107),(.616,-.186),(.317,-.215)]],
             [(0,1,2),(2,3,4),(0,2,4)],'192c5b')
    def band(s,dy):
        return f(x+s*.518,-5.281,z-.148+.067*s*s+dy)
    for i in range(14):
        l=i/7-1
        r=l+1/7
        quad(band(l,-.071),band(l,.071),band(r,.071),band(r,-.071),'183261')
    glyph('CHONGLI COLLEGE',f(x,-5.291,z-.129),.903,.067,a,'e7e9ed','sans',.006)
    glyph('2013',f(x,-5.241,z-.293),.282,.103,a,'172854','sans',.006)

    # Mature trees stand *inside* the elevated soil bed. Keep the line of
    # sight to the crest open and the branches connected to the central tree.
    for u,v,r,h in [(-12.34,-.63,5.19,11.45),(-6.25,-.43,4.78,12.77),(10.57,-1.74,3.43,10.15),(12.04,2.73,3.72,9.18)]:
        x,y=f(u,v)
        tree(x,y,r,lip-float(grades.value(x,y)),h)
    for j in range(230):
        u=rng.uniform(-13.98,13.31)
        v=rng.uniform(-4.73,4.67)
        if not (lo+.38<u<hi-.38): v=rng.uniform(-.47,4.47)
        if -6.<u<1.57 and v<-3.75:v=-2.11
        x,y=f(u,v)
        clump(x,y,lip,rng.uniform(.48,1.11),rng.uniform(.54,1.62),
            rng.choice(['486a32','638346','71964a','7da353']))
    # Two clipped shrubs and thinner pollarded stems flanking the lettering.
    # A dedicated random stream leaves the rest of the campus intact.
    from avenue import span,radial
    for m,(u,v,w,h) in enumerate([(-7.21,-3.82,1.361,2.82),(6.98,-3.61,1.187,2.47)]):
        g=random.Random(3157+m)
        base=Vector(f(u,v,lip-.023))
        fork=base+Vector((.084,.061,.62))
        beam(tuple(base),tuple(fork),.086,'696042',6,.056)
        for i in range(12):
            b=i*2.39996+g.uniform(-.24,.24)
            step=fork+radial(b,.52*w,g.uniform(.43,.91))
            beam(tuple(fork),tuple(step),.042,'645337',5,.026)
            for j in range(4):
                d=b+g.uniform(-.79,.794)
                tip=base+radial(d,g.uniform(.45,1.23)*w,h*g.uniform(.75,1.081))
                middle=step.lerp(tip,.68)+radial(d+.8,.196,.067)
                beam(tuple(step),tuple(middle),.024,'6e6041',5,.013)
                beam(tuple(middle),tuple(tip),.015,'7e6748',4,.007)
                for k in range(5):
                    a0=d+k*2.4
                    root=tip.lerp(middle,k*.068)
                    end=root+radial(a0,g.uniform(.107,.239),g.uniform(.084,.275))
                    side=radial(a0+pi/2,.042,.018)
                    mid=root.lerp(end,.521)
                    quad(tuple(root),tuple(mid-side),tuple(end),tuple(mid+side),g.choice(
                        ['a8ba44','84a535','91ac38','698d37','82aa3c','bc8c32'])+':leaf')
        center=Vector(f(u-.61,v-.856,lip+.281))
        for i in range(86):
            b=i*2.39996
            height=g.uniform(-.22,.99)
            outward=radial(b,sqrt(1-height*height),height)
            span(g,center+outward*.37,outward*g.uniform(.48,.745),.51,g.choice(['8aaa69','759d4c','90ac69']),'groundflora')

    group('柳园 · 开花乔木')
    x,y=f(-5.46,-1.95)
    limb=Vector(f(-6.25,-.43,12.45))
    crotch=Vector((x,y,15.64))
    beam(limb,tuple(crotch),.148,'706847',8,.081)
    for j in range(276):
        a0=rng.random()*pi*2
        z0=rng.uniform(-.94,1.)
        s=sqrt(1-z0*z0)
        center=Vector((*f(-5.46+cos(a0)*s*4.46,-1.95+sin(a0)*s*3.16),15.087+z0*4.03))
        elbow=crotch.lerp(center,.66)
        elbow.z-=.318
        beam(tuple(crotch),tuple(elbow),.026,'776744',4,.013)
        beam(tuple(elbow),tuple(center),.013,'524935',4,.006)
        if j%2==0:
            from avenue import span,radial
            g=random.Random(9814+j)
            for n in range(3):
                axis=radial(a0+n*2.399,.46,g.uniform(-.29,.52))
                span(g,center,axis,.82,'d2d9b0','groundflora')
        for k in range(rng.randint(4,14)):
            p=center+Vector([rng.gauss(0,.144) for _ in range(3)])
            u=Vector((cos(k*2.4),sin(k*2.4),rng.uniform(-.82,.82)))
            v=u.orthogonal().normalized()
            r=rng.uniform(.043,.104)
            if k%4==0:
                beam(tuple(center),tuple(p),.0045,'666435',3,.002)
            emit([tuple(p+u*(r*cos(t))+v*(r*sin(t))) for t in np.arange(5)*pi*.4]+[tuple(p-Vector((.008,.011,.025)))],
                [(i,(i+1)%5,5) for i in range(5)],rng.choice(['ea839e','e56886','fda3b2','f7c3c7','e55282'])+':leaf')



def linkwalk(blocks,free):
    group("柳园 · A、B 栋架空连廊")
    a=radians(-26.61)
    f=frame(19.5,347.49,a)
    def mold(u,v,z,w,d,h,c=light):box(*f(u,v),z,w,d,h,c,a)
    free.append(foot(f,-1,18.49,-8.,5.5))
    for u in (1.08,5.32,12.57,16.91):
        for v in (-1.66,1.66):
            mold(u,v,5.76,.57,.69,12.,'e1e3e0')
            blocks.append(foot(f,u-.3,u+.3,v-.4,v+.4))
    for z in (10.37,13.97,17.52):
        mold(9,0,z,18.65,4.5,.36)
        mold(9,-2.21,z-.08,18.67,.14,.105,'9babae')
    for j in range(2):
        z=10.69+3.6*j
        mold(9,.0,z,18.6,3.92,3.28,'355263:glass')
        for i in range(13):
            u=.4+1.45*i
            mold(u,-1.984,z,.065,.056,3.33,'a9b7b7')
        for h,w in [(.2,.322),(2.61,.076),(3.06,.434)]:
            mold(9,-2.027,z+h,18.53,.166,w,'dae0df')
    for i in range(32):
        mold(.33+.56*i,-2.05,17.84,.042,.053,1.03,rail)
    mold(9,-2.05,18.81,18.46,.062,.071,rail)
    # Two open flights climb southeast from the foot of the connecting gallery.
    for x,l,k in [(7.12,3.95,0),(12.31,3.98,1)]:
        base=6.69+1.98*k
        for j in range(12):
            mold(x+(j+.5)*l/12,-3.69,base+j*.165-.164,l/12+.012,2.8,.325,'d1d3cd')
        for v in [-5.08,-2.33]:
            profile(f,x,v,base-.29,base+1.69,l,.117,.51,stone)
            beam(f(x,v,base+1.04),f(x+l,v,base+3.02),.046,rail)
            for j in range(28):
                t=j/28
                mold(x+t*l,v,base+t*1.98,.025,.026,1.04,rail)
        blocks.append(foot(f,x,x+l,-5.26,-2.19))
    for x,z in [(11.07,8.67),(16.29,10.65)]:
        mold(x+.65,-3.68,z-.32,1.34,2.87,.33)
        mold(x+.64,-4.6,6.44,.34,.34,z-6.52)
        for j in range(10):
            mold(x+.136*j,-5.08,z,.026,.025,1.04,rail)
        mold(x+.64,-5.08,z+1.02,1.36,.081,.06,rail)
    # Open the front of the lower gallery onto the flight's top landing.
    mold(16.91,-1.86,10.33,1.32,1.42,.30,'d1d3cd')
    # Right hand elevation of the B return, visible in the Chongli picture.
    group('柳园 · B 栋端墙')
    a=atan2(299.65-307.70,65.93-67.43)
    f=frame(67.43,307.70,a)
    box(*f(4.05,-.226),6.38,8.39,.57,79.8,'f1f1ed',a)
    # The darker vertical slot at the return is a stack of open galleries.
    b=atan2(312.61-321.54,78.87-68.67)
    g=frame(68.28,321.88,b)
    for j in range(23):
        z=6.57+3.42*j
        box(*g(6.91,-.276),z,13.92,.136,3.413,'23313b',b)
        box(*g(6.91,-1.144),z,13.93,2.16,.43,'d9dbd7',b)
        box(*g(6.91,-2.179),z+.39,13.936,.083,.65,'494b4f',b)
        for k in range(3):
            box(*g(6.91,-2.179),z+1.06+.14*k,13.93,.041,.045,'303333',b)
        for k in range(46):
            box(*g(.305*k,-2.215),z+.49,.027,.049,1.05,'414242',b)
        for k in range(3):
            box(*g(1.34+3*k,-1.292),z+3.354,.566,.2,.05,'eee1c9:light',b)
        for k in range(83):
            # Aluminum screen strips under the return walkway.
            u=.167*k
            quad(g(u,-2.226,z+.08),g(u+.047,-2.226,z+.08),
                 g(u+.047,-2.226,z+.51),g(u,-2.226,z+.51),'1e2730')
    for j in range(4):
        box(*f(4.05,-.554),22.29+j*17.1,8.42,.207,.64,'dcdfda',a)
    for i,c in enumerate('柳园B栋'):
        glyph(c,f(3.99,-.567,82.05-i*1.73),1.26,1.45,a,'243340','sign',.08)

def complete(blocks,free):
    gardenwall(blocks,free)
    linkwalk(blocks,free)

