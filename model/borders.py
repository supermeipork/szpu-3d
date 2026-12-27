"""Ground planting, pots, leaf fall and verges along the dormitory streets."""
from kit import *

rng=random.Random(9017)
f=rng.uniform
pick=rng.choice
herbs=('6b9b2b','688227','789943','517738','46632d','4a6133','4b783a','91ac57')
shade=('719475','5c794f','7ca65a','658346','8da34e','78814c')
litter=('655338','b2944a','77602c','876f31','929340','9d5933','a09044','baa953')
def clump(x,y,z,r,h,swatch="aabba4"):
    for i in range(4):
        b=f(-pi,pi)
        a=b+f(1.,2.)
        u=Vector((cos(a),sin(a),.02))*r*f(.65,1)
        v=Vector((r*cos(b)*.62,r*sin(b)*.62,f(.74,1.26)*h))
        base=Vector((x,y,z))-v*.068
        tip=base+v
        p=tip+u-v*.09
        q=tip-u-v*.15
        tile=rng.randrange(4)
        ox,oy=(tile%2)*.5,(tile//2)*.5
        vs=[base-u*.75,base+u*.75,p,q,base+v*.54+Vector((.025,0,.09))]
        uv=[(ox+.002,oy+.002),(ox+.498,oy+.002),(ox+.498,oy+.498),(ox+.002,oy+.498),(ox+.25,oy+.25)]
        emit([tuple(t) for t in vs],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
            tinted(swatch,f(.86,1.14))+":groundflora",uv)

def blade(x,y,z,ang,length,c,lean,waist=.11):
    axis=Vector((cos(ang),sin(ang),0))*length*lean
    cross=Vector((-sin(ang),cos(ang),0))*length*waist
    up=Vector((0,0,length))
    root=Vector((x,y,z))
    mid=root+axis*.33+up*.393
    end=root+axis*.69+up*.77
    tip=root+axis+up*(1.09-lean*.56)
    points=[root,mid+cross,mid+up*.044,mid-cross,end+cross*.7,end+up*.029,end-cross*.7,tip]
    emit([tuple(p) for p in points],[(0,2,1),(1,2,5,4),(4,5,7)],c)
    emit([tuple(p) for p in points],[(0,3,2),(2,3,6,5),(5,6,7)],tinted(c,.783))

def planter(x,y,h):
    for z,w,d,c in [(.022,.396,.452,"776657"),(.459,.465,.465,"928476"),(.523,.466,.463,"ab9581"),(.557,.419,.41,"463829")]:
        cylinder(x,y,h+z,w,.45 if z<.04 else .052,c,22,d)
    for j in range(5):
        a=j*2.4
        clump(x+.22*cos(a),y+.22*sin(a),h+.55,.393,.62,"a4bd92")
    for i in range(21):
        blade(x,y,h+.54,i*2.4,f(.53,1.021),pick(herbs),f(.31,.93),.114)

def bed(p,q,height=.74,width=.86):
    length=math.dist(p,q)
    ang=atan2(q[1]-p[1],q[0]-p[0])
    trans=frame(*p,ang)
    line(p,q,.126,width,.074,'51482c')
    for sign in [-1,1]:
        v=width*.5*sign
        n=max(1,round(length/1.41))
        for j in range(n):
            box(*trans((j+.5)*length/n,v),.109,length/n-.013,.092,.165,'a5aaa4',ang)
    for t in np.arange(0,length,.316):
        x,y=trans(t,f(-.16,.16))
        clump(x,y,.187,.44,f(.85,1.08)*height,pick(['a0b890','a1bb90','92a679','a1b48a']))
    for t in np.arange(.17,length,.88):
        x,y=trans(t,f(-.17,.17))
        for j in range(7):
            blade(x,y,.181,j*2.4,f(.74,1.34)*height,pick(herbs),f(.11,.68),f(.059,.094))

def tree_soil(x,y,k=1):
    stones=random.Random(round(1129*x+937*y))
    between=stones.uniform
    colours=('483923','635141','735f47','816e4e','54483c','80654e')
    for j in range(41):
        a=between(0,2*pi)
        d=between(.37,.643)*k
        xx,yy=x+d*cos(a),y+d*sin(a)
        if j<28:
            sphere(xx,yy,.231,between(.007,.027),stones.choice(colours),between(.54,1.5),.57,6)
        else:
            fall=frame(xx,yy,between(0,2*pi))
            q=between(.031,.071)
            emit([fall(-q,0,.232),fall(-q*.3,-q*.48,.238),fall(q,0,.236),
                  fall(-q*.1,q*.43,.245),fall(-q*.25,0,.248)],
                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],stones.choice(litter))
    for j in range(6):
        a=j*2.384+between(-.29,.28)
        reach=between(.412,.58)*k
        start=frame(x,y,a)
        mid=start(reach*.76,between(-.036,.036),.248)
        beam(start(.24,0,.284),mid,.083,'584738',7,.045)
        beam(mid,start(reach,between(-.067,.069),.229),.045,'584738',7,.013)

def verges():
    group('生活区 · 随坡树下草本')
    for p,q in [((18.14,254.4),(17.16,276.21)),((34.96,252.77),(34.96,274.37)),
              ((-188.47,175.33),(-202.86,196.5)),((-179.86,191.03),(-186.94,200.9)),
              ((-192.66,209.5),(-196.16,214.45)),
              ((-179.92,217.74),(-157.52,223.49)),((-42.07,356.84),(-62.63,359.89)),
              ((-45.2,336.8),(-69.91,340.81)),((-36.53,353.27),(-40.42,353.91))]:
        direction=atan2(q[1]-p[1],q[0]-p[0])
        trans=frame(*p,direction)
        for j in np.arange(0,math.dist(p,q),.41):
            x,y=trans(j+f(-.1,.1),f(-.15,.15))
            for k in range(5):
                blade(x,y,.125,f(0,2*pi),f(.19,.451),pick(shade),f(.41,1.21),.053)
    # A few clustered leaves catch in the gutters and at the feet of the trees.
    for p,q in [((22.54,251.46),(21.95,273.13)),((30.06,254.93),(30.16,267.55)),
                ((-190.9,187.28),(-207.63,210.79)),((-184.58,191.24),(-200.74,213.91))]:
        n=math.dist(p,q)
        t=atan2(q[1]-p[1],q[0]-p[0])
        trans=frame(*p,t)
        for j in range(31):
            loc=f(0,n)
            for k in range(rng.randrange(2,6)):
                x,y=trans(loc+f(-.65,.65),f(-.5,.9))
                h=.1191+f(0,.0012)
                a=frame(x,y,f(-pi,pi))
                r=f(.028,.093)
                c=pick(litter)
                emit([a(-r,0,h),a(0,-.42*r,h+.004),a(r,.07*r,h+.006),a(0,.41*r,h+.004),a(0,0,h+.013)],
                     [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],c)
    group('生活区 · 随坡花坛')
    bed((-35.14,355.77),(-57.77,359.01),1.071,.89)
    bed((-63.19,340.37),(-74.85,342.46),.681,.79)
    bed((-182.54,217.9),(-161.32,223.29),.61,.701)

