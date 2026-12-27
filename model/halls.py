"""Elevation studies from the two campus galleries and the Shuimu College entrance.
Local axis U is the long edge of F. Measurements are fitted to mapped outer walls.
"""
from buildings import *
import grades
rng=random.Random(27418)
A=radians(-10)
F=frame(-83.22,346.4,A)
H=8.34
step=3.45
stucco='f8f8f3'
cream='e3dfd2'
graphite='304252'
blue='12579b'
stone='bfc2bf'
brown='99623b'
steel='626b69'

def shape(points):
    return Polygon([F(x,y) for x,y in points])
def shaft():
    # Unenclosed at ground level; upper floors carry the covered walkway.
    return shape([(-2,-4.45),(6.1,-4.45),(6.1,6.06),(-2,6.06)])

def cube(u,v,z,w,d,h,c=stucco):
    box(*F(u,v),z,w,d,h,c,A)

def piers(f,a,width,z,h,spacing,n=None):
    n=n or max(1,round(width/spacing))
    sep=width/n
    for j in range(n+1):
        x=sep*j
        box(*f(x,0),z,.34,.57,h,stucco,a)

def window(f,a,x,y,z,w,h,bluegrey):
    # Window surround, lower track, aluminium stile, lintel, inner dividing sash.
    def face(u,d,b,width,height,c):
        l,r=u-width*.5,u+width*.5
        quad(f(l,d,b),f(r,d,b),f(r,d,b+height),f(l,d,b+height),c)
    face(x,y,z,w,h,"7e8b8f")
    face(x,y-.02,z+.07,w-.13,h-.14,bluegrey+":glass")
    face(x,y-.043,z+.06,.061,h-.11,'b9c2c3')
    face(x,y-.047,z+h*.75,w-.061,.055,'c0c6c4')
    box(*f(x,y-.015),z-.066,w+.075,.26,.077,'adb5b5',a)

def signface(f,a,name,letter,cx,d,z,s):
    # Individual extruded letters mounted directly on the white aluminium panels.
    for j,ch in enumerate(name):
        glyph(ch,f(cx-.835*s,d-.02,z+(.42-.83*j)*s),.658*s,.71*s,a,'172d41','sign',.05)
    glyph(letter,f(cx+.46*s,d-.025,z),1.28*s,1.83*s,a,'182e43','sans',.057)

def college(f,a,u,d,z,scale=1):
    s=scale
    c='1252a1'
    box(*f(u,d),z-.73*s,4.95*s,.18,1.46*s,'e9f3fc',a)
    glyph('水木书院',f(u+.55*s,d-.142,z+.17*s),2.78*s,.698*s,a,c,'brush',.039)
    glyph('SHUI  MU   COLLEGE',f(u+.55*s,d-.135,z-.39*s),2.22*s,.168*s,a,c,'sans',.034)
    def l(x,y):return f(u-1.44*s+x*s,d-.14,z+y*s)
    rail([l(.51*cos(t),.51*sin(t)) for t in np.linspace(0,2*pi,33)],.049*s,c,6)
    for k in [[(-.49,-.064),(.49,-.064)],[(0,-.49),(0,.486)],
              [(-.41,.235),(-.118,.235),(-.39,-.04)],[(.42,.23),(.123,.23),(.41,-.04)],
              [(-.29,-.39),(0,-.07),(.31,-.39)]]:
        rail([l(*p) for p in k],.032*s,c,5)

def railings(f,a,u,v,z,w,h=.33,col=graphite):
    for dz in (0,h):
        box(*f(u,v),z+dz,w,.04,.035,col,a)
    for x in np.linspace(u-w*.5,u+w*.5,1+max(2,round(w/.155))):
        box(*f(x,v),z,.017,.022,h,col,a)

def wash(f,a,u,v,z,w=2.4):
    # Open loggias: hangers, tees and towels with varied hems and a condenser.
    box(*f(u,v),z+2.62,w,.034,.041,steel,a)
    count=rng.randrange(1,6) if rng.random()>.16 else 0
    for j in range(count):
        t=u+rng.uniform(-.2,.2)+w*(j-count/2+.5)/max(5,count)
        width=rng.uniform(.24,.39)
        h=rng.uniform(.51,1.14)
        tint=rng.choice(['747a70','b9d9e2','9c6861','f2ece5','c6bad8','314963','353f52',
                         'f4f4f0','a1bcb3','e0c3cc','678494','99785e','526976','d0bea3'])
        y=v+rng.uniform(-.1,.1)
        p=z+2.47
        from loggia import garment
        garment(f,t,y,p,width,h,tint,round(t*710+y*907+p*147))

def balconies(f,a,z,width,n,floors,mode='G'):
    w=width/n
    shade='b4b5a7' if mode=='F' else 'd4d0b9' if mode=='G' else 'aaa9a6'
    # Structural reveals run continuously past floor plates. Recessed windows
    # and laundry are inside the guard rail, not attached to the outside face.
    for k in range(n+1):
        x=k*w
        thick=.42 if k in (0,n) else w*(.32 if mode=='F' else .38)
        box(*f(x,-.71),z-.19,thick,1.56,floors*step+.79,stucco,a)
        if mode=='F' and k not in (0,n):
            for u in np.arange(-thick*.5+.045,thick*.5,.141):
                box(*f(x+u,-1.52),z,.057,.064,floors*step+.52,'dad6bd',a)
    for j in range(floors):
        b=z+step*j
        box(*f(width/2,-.72),b-.09,width,1.5,.22,'cad0ce',a)
        for k in range(n):
            x=(k+.5)*w
            tail=w*.36
            window(f,a,x,.0,b+.18,w*.83,2.56,rng.choice(['243740','384d58','2d474b','40535a']))
            box(*f(x,-.13),b+.12,w-.46,.18,.38,'536063',a)
            box(*f(x+tail-.06,-.69),b+.145,.21,1.19,2.964,'ac805e',a)
            box(*f(x,-1.336),b+.05,w-.215,.178,.884,shade,a)
            railings(f,a,x,-1.31,b+.923,w*.81,.338)
            if j:
                wash(f,a,x,-.82,b,min(w*.55,2.43))
                if k%2==0:
                    for u in (x-.97,x+1.015):
                        box(*f(u,-1.14),b+1.166,.041,.047,2.16,'707b79',a)
                    box(*f(x+.73,-.45),b+1.749,.69,.55,.57,'d2cebd',a)
                    box(*f(x+.73,-.75),b+1.804,.56,.027,.451,'727b79',a)
                    for i in range(6):
                        box(*f(x+.73,-.773),b+1.842+i*.068,.551,.021,.025,'c8c4b6',a)
    box(*f(width*.5,-.735),z+floors*step-.2,width+.28,1.69,.73,stucco,a)

def switchback():
    # Two opposite runs and staggered landings project out of the east wall.
    a=A+pi/2
    f=frame(*F(34.94,-20.77),a)
    signface(f,a,'柳园','F',2.38,-.025,H+6*step+1.53,.945)
    for j in range(8):
        box(*f(8.08,-.004),H+step*j-.14,16.15,.019,.022,'a4a7a0',a)
    box(*f(12.49,-.038),H-.42,4.35,.12,7*step+.8,'d18b5f',a)
    upper=H+step*7
    for u in [8.45,15.77]:
        box(*f(u,-1.37),H-.36,.165,.15,7*step+1.08,'d1d4d2',a)
    for j in range(7):
        z=H+step*j
        for side in [-1,1]:
            start=10.18 if side>0 else 14
            v=-2.168 if side>0 else -.822
            b=z+(.5 if side>0 else 0)*step
            ext=side*3.82
            box(*f(start-side*.955,v),b-.16,1.92,1.445,.216,stucco,a)
            # Steps and continuous soffit.
            for s in range(11):
                x=start+ext*(s+.5)/11
                box(*f(x,v),b+step*.5*s/11-.16,.369,1.35,.324,'ebebe3',a)
            if side<0: continue
            for x,dx,dz,rise in [(8.21,1.98,0,0),(10.19,3.82,0,step*.5),(14.01,1.94,step*.5,0)]:
                y=-2.925
                def point(t,h,d=0):return f(x+dx*t,y+d,b+dz+h+rise*t)
                faces=[(0,1,2,3),(4,7,6,5),(3,2,6,7),(0,4,5,1),(1,5,6,2),(0,3,7,4)]
                emit([point(t,h,d) for d in [0,.191] for t,h in [(0,-.16),(1,-.16),(1,.746),(0,.746)]],faces,stucco)
                beam(point(0,1.055),point(1,1.055),.031,graphite)
                for t in np.arange(0,1,.15/dx):
                    beam(point(t,.749),point(t,1.055),.013,graphite,4)
        box(*f(9.17,-1.415),z-.153,1.97,2.79,.197,stucco,a)
        box(*f(14.99,-1.415),z+step*.5-.16,2.04,2.87,.197,stucco,a)
        box(*f(8.28,-1.43),z-.14,.18,2.94,.962,stucco,a)
        box(*f(15.91,-1.43),z+step*.5-.14,.18,2.94,.962,stucco,a)
        window(f,a,9.27,-.10,z+.07,1.36,2.57,'39505b')
    # Return and soffit close off the last landing and keep its support real.
    for x in [8.54,15.61]:
        box(*f(x,-2.56),H-.32,.19,.245,7*step+.83,stucco,a)
    box(*f(12.01,-1.53),upper+.353,8.53,3.79,.42,stucco,a)
    for x in [8.42,15.83]:
        box(*f(x,-.1),H-.2,.22,.21,7*step+.66,'aaac9e',a)

def link():
    group('柳园 · 六层开敞连廊')
    f=frame(*F(3.7,-4.55),A+pi/2)
    a=A+pi/2
    w=10.59
    for j in range(8):
        b=H+step*j
        cube(1.84,.765,b-.176,3.8,w,.25,'dcded6')
        if j==0:continue
        for d in [.0,3.64]:
            box(*f(w*.5,d),b-.19,w,.23,1.09,stucco,a)
            if j<7:box(*f(w*.5,d),b+2.7,w,.21,.58,stucco,a)
            box(*f(w*.5,d),b+.29,w,.241,.022,'7b827d',a)
            if j==7: continue
            railings(f,a,w*.5,d,b+.89,w,.33)
            # Diagonal sun protection visible on the upper half of each bay.
            for p in np.arange(0,w-.37,.143):
                beam(f(p,d,b+1.33),f(p+.38,d,b+2.75),.016,'757f80',4)
        for i in range(4):
            x=w*i/3.
            for d in (0,3.62):
                cylinder(*f(x,d),b-step,.192,step+.032,stucco,9)
        if j<7:
            for k in range(4):
                cube(1.89,-4.3+k*3.32,b+3.13,3.71,.17,.26,'c1c4c3')
            for k in range(7):
                cube(.32+k*.49,.77,b+3.205,.071,w,.126,'93634a')
    # Portal continues underneath the bridge to the athletics track.
    group('生活区 · 坡道铺装')
    slab(shape([(-11,-3.65),(12,-3.65),(12,5.9),(-11,5.9)]),.213,0,'c1c1be:paving')

def rear():
    # Angled south-facing part of G, with three openings and an open porch.
    a=A+atan2(8.53,8.73)
    f=frame(*F(6.35,6.07),a)
    d=math.hypot(8.53,8.73)
    group('柳园 · 水木书院')
    for j in range(7):
        b=H+step*j
        box(*f(d*.5,-.98),b+3.1,d+.79,2.83,.36,stucco,a)
        box(*f(d*.5,-2.26),b+3.1,d+.64,.31,1.15,stucco,a)
        box(*f(d*.5,-2.419),b+3.57,d+.64,.013,.021,'79827e',a)
        for k in range(4):
            cylinder(*f(k*d/3,-2.17),b-.117,.219,step+.04,stucco,12)
        if j:
            for k in range(3):
                window(f,a,d*(k+.5)/3,-.071,b+.14,3.174,2.42,'274958')
            railings(f,a,d*.5,-2.238,b+.765,d,.43)
            for p in np.arange(0,d-.53,.143):
                beam(f(p,-2.26,b+1.27),f(p+.57,-2.26,b+2.789),.019,'7d837e',4)
            box(*f(d*.5,-2.24),b+2.73,d,.26,.463,stucco,a)
    for i in range(29):
        box(*f(d*.5,-2.17+.073*i),H+3.093,d,.033,.103,'875b44',a)
    college(f,a,d*.39,-2.58,H+3.815,1.14)
    college(f,a,d*.805,-.187,H+1.67,.641)
    box(*f(d*.49,-.073),H+.05,d*.35,.12,2.99,'194455:glass',a)
    box(*f(d*.71,-.053),H+.05,d*.087,.12,3.05,'2182a6',a)
    for i in range(5):
        box(*f(d*.325+.086*i*d,-.182),H+.053,.055,.08,3.01,'8da1a2:metal',a)
    for i in range(3):
        box(*f(d*.5,-1.54-i*.221),H-.24-i*.105,d+.26,3.275+i*.57,.284,'b4b8b7',a)
    for k in [0,1]:
        beam(f(d-1.04,-3.91,H+.59+k*.43),f(d-1.04,-.4,H+.725+k*.43),.041,blue)
    for v in [-3.91,-.4,-1.59]:
        cylinder(*f(d-1.04,v),H-.13,.042,1.25,blue,6)
    # A short connecting gallery catches the return behind the corner.
    for j in range(7):
        b=H+step*j
        cube(5,6.18,b-.17,3.01,.48,1.046,stucco)
        cube(5,6.19,b+2.74,3.01,.49,.67,stucco)
        railings(frame(*F(3.7,5.86),A),A,1.31,.0,b+.82,2.71)

def willow():
    group('柳园 · F G 两翼')
    left=shape([(0,-20.76),(34.94,-20.76),(34.94,-4.55),(0,-4.55)])
    right=shape([(0,6.06),(6.35,6.07),(15.08,14.60),(15.12,17.88),(46.13,18.98),(45.71,36.38),(0,36.28)])
    for wall in (left,right):
        slab(wall,-.7,H+.728,'b6b6af')
        slab(wall,H,step*7,stucco,'a2a3a0')
        slab(wall.buffer(.08,join_style=2)-wall.buffer(-.22,join_style=2),H+step*7,.58,stucco)
        for p,q,l,a,f in edges(wall):
            railings(f,a,l/2,0,H+step*7+.593,l,.376)
            if p[0]<-80 and q[0]<-80 or p[1]<328 and q[0]<-41 and q[1]<333 or p[1]>366 and q[1]>369:
                facade(p,q,7,step,'dorm',H,detail=1)
    group('柳园 · F 栋阳台与逃生楼梯')
    balconies(frame(*F(34.94,-4.55),A+pi),A+pi,H,31.24,6,7,"F")
    switchback()
    group('柳园 · G 栋阳台')
    a=A+atan2(1.1,31.01)
    balconies(frame(*F(15.12,17.88),a),a,H,31.03,6,7,"G")
    a=A+pi/2+.024
    f=frame(*F(46.13,18.98),a)
    signface(f,a,'柳园','G',4.61,-.089,H+step*6+1.55,1.13)
    for j in range(8):
        box(*f(8.71,-.021),H+step*j-.13,17.4,.027,.026,'a2a7a3',a)
    # Stairs to the lower footpath along F's east wall.
    for i in range(11):
        cube(38.76+i*.27,-7.13,H-2.36,.318,3.12,2.405-i*.135,'b5b5af')
    for v in [-8.69,-5.60]:
        beam(F(38.32,v,H+1.03),F(41.59,v,H-.343),.047,graphite,7)
        for t in np.linspace(0,1,15):
            cylinder(*F(38.32+t*3.27,v),H-.15-t*1.373,.019,1.196,graphite,5)
    # Rail on the edge of the lower F court.
    for u in np.arange(12,42,.242):
        x,y=F(u,-.53)
        cylinder(x,y,float(grades.value(x,y))+.09,.018,.973,graphite,4)
    for z in [.3,1.068]:
        rail([(*F(u,-.53),float(grades.value(*F(u,-.53)))+z) for u in np.arange(12,42.1,.4)],.032,graphite,6)
    link()
    rear()
    group('柳园 · 屋面楼梯间')
    for u,v in [(27.91,-14.6),(9,-12.8),(25,26.48),(6.48,23.94)]:
        cube(u,v,H+step*7,4.75,4.16,1.84,stucco)
        cylinder(*F(u+.42,v),H+step*7+1.84,.061,4.32,'9a9385',6)
        cube(u,v,H+step*7+1.83,5.14,4.6,.223,cream)

def junyuan(g,name):
    # Both blocks comprise two projecting wings plus a deep central recess.
    # Blank panel fields and tall white screens are prominent on E.
    z=grades.floors[name]+.175
    group(name+' · 楼板及楼面')
    slab(g,-.31,z+.332,'a1a4a3')
    slab(g,z,7*step,stucco,'9ba4a5')
    slab(g.buffer(.143,join_style=2)-g.buffer(-.23,join_style=2),z+7*step,.577,stucco)
    count=0
    for p,q,d,a,f in edges(g.simplify(.23)):
        railings(f,a,d/2,.0,z+7*step+.56,d,.364)
        if 11<d<12.5 and .2<a<.31:
            group(name+' · 山墙与侧阳台')
            if not count:
                from loggia import corner
                corner(f,a,d,z,name[2])
                count+=1
                continue
            for y in range(8):
                box(*f(d*.5,-.017),z+step*y-.11,d,.027,.017,'8e959a',a)
            for x in [2.43,4.53,6.53,8.51]:
                box(*f(x,-.023),z, .018,.029,7*step,'898f97',a)
            count+=1
            for j in range(7):
                b=z+step*j
                window(f,a,1.19,-.043,b+.1,1.43,2.71,'214253')
                box(*f(1.17,-.21),b+.023,2.25,.55,.675,'ecece8',a)
                for m in range(6):
                    box(*f(1.19,-.506),b+.071+.083*m,1.96,.033,.048,'9ca49f',a)
                box(*f(1.244,-.27),b+2.876,2.55,.766,.31,stucco,a)
            balconies(frame(*f(8.52,.0),a),a,z,d-8.56,1,7,'E')
            for i in range(2):
                for j in range(7):
                    x=9.14+1.79*i
                    b=z+step*j
                    for k in range(8):
                        box(*f(x+.164*k,-1.445),b+1.126,.019,.025,2.15,'555d65',a)
            box(*f(d*.62,1.16),z+step*7,7.42,2.21,1.34,stucco,a)
            railings(f,a,d*.62,.13,z+step*7+1.335,7.46,.36)
        elif d>54:
            group(name+' · 长廊')
            facade(p,q,7,step,'dorm',z,detail=2)
            for j in range(7):
                b=z+step*j
                box(*f(d*.5,-.91),b,d,1.921,.24,stucco,a)
                box(*f(d*.5,-1.77),b+.12,d,.187,.782,'b6b3ae',a)
                railings(f,a,d*.5,-1.758,b+.887,d,.296)
            piers(lambda u,v:f(u,v-1.63),a,d,z,step*7,5.)
            import roofline
            roofline.arrays(f,a,d,z+step*7,name)
        elif 10<d<11:
            group(name+' · 生活阳台')
            balconies(f,a,z,d,3,7,'E')
        elif d>2.75:
            facade(p,q,7,step,'dorm',z,detail=2)
