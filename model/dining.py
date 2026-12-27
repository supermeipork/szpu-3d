"""Liuyuan dining hall. Plan constrained by the mapped building and curb.

Frontages are fitted to published 14176 and 14195 panoramas of the two
entrances and the university gallery. The GIS and gallery differ in date.
The columns, windows and canopy positions here are approximate.
"""
from buildings import *
from garden import tree
from halls import window

angle = radians(20.18)
A = frame(52.92,170.87,angle)
sw=(8.36,4.49,4.56)
nw=(14.27,51.14,10.47)

def round_edge(c,t,dr=0):
    x,y,r=c
    return A(x+(r+dr)*cos(t),y+(r+dr)*sin(t))

def footprint(g):
    # The nominal OpenStreetMap wall intersects the modeled street. Set the
    # west side back to allow a raised kerb against the west windows and a
    # rounded recessed corner at each entry. Preserve the east service wing.
    coords=list(g.exterior.coords)
    start=min(range(len(coords)),key=lambda i:math.dist(coords[i],(67.39,243.32)))
    if g.exterior.is_ccw: raise ValueError('check dining orientation')
    seq=coords[start:-1]+coords[:start]
    assert math.dist(seq[10],(68.12,176.38))<.1
    new=seq[:11]+[round_edge(sw,t) for t in np.linspace(1.5*pi,pi,10)]
    new+=[round_edge(nw,t) for t in np.linspace(pi,.5*pi,16)]
    base=Polygon(new)
    assert base.is_valid and base.area>.862*g.area
    return base

def fascia(f,a,l,u,b,h,c):
    quad(f(l,0,b),f(u,0,b),f(u,0,b+h),f(l,0,b+h),c)

def unit(f,a,x,b,depth):
    def panel(u,v,z,w,d,h,c):
        box(*f(u,depth+v),z,w,d,h,c,a)
    panel(x,-.239,b,.963,.465,.796,'dddbd1')
    panel(x+.08,-.481,b+.044,.715,.038,.701,'808684')
    for m in range(7):
        panel(x+.08,-.507,b+.089+m*.099,.709,.026,.037,'b7bcba')
    for side in [-.3,.3]:
        panel(x+side,-.261,b-.062,.041,.64,.062,'687475:metal')
        beam(f(x+side,depth-.016,b-.341),f(x+side,depth-.481,b-.065),.022,'5c6868:metal',4)

def windows(p,q,depth=0,tall=False):
    a=atan2(q[1]-p[1],q[0]-p[0])
    f=frame(*p,a)
    d=math.dist(p,q)
    if d<2: return
    r=random.Random(round(1442+d*310))
    n=max(1,round(d/(4.89 if tall else 5.33)))
    pitch=d/n
    for j in range(n):
        u=pitch*(j+.5)
        width=pitch*(.861 if tall else .72)
        if tall:
            for h in (4.159,8.262):
                box(*f(u,depth-.24),h,pitch-.033,.54,.201,'e4e6e3',a)
        for k,(b,h) in enumerate([(.981,2.237),(5.164,2.272),(9.051,2.132),(11.783,.832)]):
            x=depth-(.261 if tall and k else .014)
            c=r.choice(['44545a','355360','385469','465c64','354552','425e6d','748b97'])
            window(f,a,u,x,b,width,h,c)
            for i in [-1,1]:
                box(*f(u+width*.25*i,x-.037),b+.02,.058,.054,h-.055,'d5d9d8',a)
            if k and k<3:
                if (tall and r.random()<.74) or (not tall and r.random()<.26):
                    unit(f,a,u+r.choice([-.19,.169])*width,b-.721,x)
        if tall:
            box(*f(u+pitch*.5,-.383),4.13,.111,.406,8.845,'ced8d7',a)
            beam(f(u+pitch*.5,-.33,12.053),f(u+pitch*.5,-1.32,12.961),.075,'d1dcdf',6)
    for u in [.236,d-.236]:
        cylinder(*f(u,-.084),.189,.073,12.83,'b4bbba',8)

def band(c,t1,t2,r1,r2,z,h,color):
    pts=np.linspace(t1,t2,max(5,1+round((t2-t1)*14)))
    slab(Polygon([round_edge(c,t,r1) for t in pts]+[round_edge(c,t,r2) for t in pts[::-1]]),z,h,color)

def curved(c,t1,t2,r,num,b,h,blue=False):
    for j in range(num):
        ta=t1+(t2-t1)*j/num
        tb=t1+(t2-t1)*(j+1)/num
        p,q=round_edge(c,ta,r),round_edge(c,tb,r)
        a=angle+(ta+tb)/2+pi/2
        f=frame(*p,a)
        w=math.dist(p,q)
        col=['34567a','244065','486491','426d93'] if blue else ['5a737f','406070','4c5f67','48616a']
        fascia(f,a,0,w,b,h,col[(j*3+1)%4]+':glass')
        box(*p,b,.066,.109,h,'ccd6d9',a)
        for dy in [0,h*.796,h]:
            box(*f(w*.5,-.034),b+dy-.022,w+.082,.091,.064,'d7dbd7',a)

def door(p,a,w,sign,tall=True):
    f=frame(*p,a)
    def part(u,v,b,width,d,h,c):
        box(*f(u,v),b,width,d,h,c,a)
    floor=.618 if tall else .414
    part(0,.493,.147,w+1.56,1.167,4.031,'e6e8e3:ceramic')
    part(0,.014,floor,w+.3,.217,2.411,'35414b')
    part(0,-.157,floor+.07,w,.066,2.205,'253747:glass')
    part(0,-.214,floor+2.24,w+.166,.102,.087,'9ca9aa')
    for k in range(5):
        part(w*(k/4-.5),-.257,floor,.053,.131,2.226,'829293:metal')
    for u in [-.148,.148]:
        part(u,-.381,floor+.61,.052,.055,1.015,'b4babb:metal')
    if tall:
        glyph('柳园',f(0,-.296,3.686),1.93,.621,a,'19282e','sign',.053)
        glyph('学生餐厅',f(0,-.288,3.142),1.65,.264,a,'172b33','sign',.042)
    else:
        part(.03,-.244,2.991,w+.65,.352,.828,'78838c')
        glyph(sign,f(.03,-.475,3.423),w*.65,.447,a,'efeeda','sign',.057)
    part(0,-.782,floor-.197,w+.64,1.521,.185,'7c807c')
    part(0,-.814,floor-.012,w*.89,1.154,.017,'923735')
    for j in range(3):
        part(0,-1.557-j*.348,.089,w+.88+.358*j,.512,max(.12,floor-.223-j*.131),'999d92')
    for s in [-1,1]:
        part(s*(w*.5+.345),-.23,floor+.95,.368,.081,.784,'2b4c7c' if s<0 else 'b34540')
        for i in range(4):
            part(s*(w*.5+.345),-.278,floor+1.52-.09*i,.283,.016,.016,'e6ece9')

def clearings():
    return [rect(32,226.1,63,244.27),rect(49,165.1,69.13,177.21)]

def entrance(road):
    group('柳园餐厅 · 弧形入口')
    # The white tiled corner and vertical blue panes on the lake side.
    band(sw,pi,1.5*pi,-.39,.67,4.118,8.981,'dfe3df:ceramic')
    for k,b in enumerate([5.63,9.329]):
        curved(sw,pi,1.5*pi,.721,10,b,2.068,True)
        curved(sw,pi+.323,1.5*pi-.323,.74,6,b-.718,.718,True)
    band(sw,pi,1.5*pi,-.09,1.35,12.96,.463,'b0bdc2')
    p=round_edge(sw,1.25*pi,.027)
    door(p,angle-pi*.25,4.13,'柳园',True)
    # Curved return at the uphill corner. A deep eave sits on red columns.
    group("柳园餐厅 · 北侧柱廊")
    band(nw,pi*.5,pi,-.638,1.955,8.215,.021,"9d9993")
    band(nw,pi*.5,pi,-.638,1.955,8.236,4.789,'dbdfda:ceramic')
    band(nw,pi*.5,pi,-.653,2.166,12.967,.374,'b5c6c8')
    curved(nw,pi*.51,pi*.967,1.992,21,9.997,1.79)
    curved(nw,pi*.51,pi*.944,.121,17,5.345,1.98)
    for t in [.575,.697,.82,.934]:
        x,y=round_edge(nw,pi*t,1.618)
        cylinder(x,y,.142,.218,8.164,'942543',14)
        cylinder(x,y,.148,.269,.396,'aba397',12)
        cylinder(x,y,8.149,.333,.114,'822344',12)
    for t in [.642,.799,.841]:
        p=round_edge(nw,pi*t,2.082)
        a=angle+pi*(.5+t)
        unit(frame(*p,a),a,0,9.393,.0)
    door(round_edge(nw,.629*pi,.029),angle+pi*1.129,3.68,'柳园餐厅',False)
    # Short dark awning on the service side and a covered outdoor table.
    f=frame(*A(18.8,62.06),angle+pi)
    for j in range(4):
        x=j*1.58
        box(*f(x,-.9),2.797,1.61,1.842,.189,'942338',angle)
        cylinder(*f(x+.71,-1.694),.167,.048,2.681,'a8a59a:metal',7)
        box(*f(x,-.574),.179,1.53,.763,.935,'737c7e:metal',angle)
    a=angle+pi*.318
    f=frame(39.06,235.83,a)
    ground=float(grades.value(39.06,235.83))
    fg=f
    f=lambda u,v,*rest:fg(u,v,*([rest[0]+ground] if rest else []))
    for i in [-1,1]:
        for j in [-1,1]:
            cylinder(*f(i*1.72,j*1.11),ground+.17,.036,2.16,'8c8481:metal',6)
        box(*f(0,i*.916),ground+.18,3.485,.515,.816,'a33042',a)
        box(*f(0,i*.916),ground+.984,3.588,.62,.075,'b1ae9d:metal',a)
        for j in range(17):
            box(*f((j-8)*.22,i*1.186),ground+2.204,.211,.071,.224,'ebe3dd' if j%2 else 'ac2336',a)
        quad(f(-1.982,i*1.246,2.392),f(1.982,i*1.246,2.392),f(1.86,0,2.91),f(-1.86,0,2.91),'9d2037')
    group('生活区 · 坡道铺装')
    apron=Polygon([A(x,y) for x,y in [(3.08,45.91),(-2.37,52.11),(-2.88,63),(8.02,67.42),
              (20.45,68.314),(29.717,67.613),(30.13,57.56),(11.9,55.082)]])
    slab(apron.union(Point(39.06,235.83).buffer(3.73)).difference(road.buffer(.223)),.175,0,'918e89:paving')
    entry=Polygon([A(x,y) for x,y in [(.43,5.881),(.768,-4.701),(14.891,-5.32),(14.97,3.87)]])
    slab(entry.difference(road.buffer(.223)),.182,0,'b6b5ac:paving')
    # Planting in the strip between the curb and the opening windows.
    group("景观 · 柳园餐厅绿篱")
    state=rand.getstate()
    rand.seed(967)
    for u,v in [(6.34,19.43),(21.41,37.64),(41.3,47.23)]:
        box(*A(3.21,(u+v)*.5),.123,.81,v-u,.196,"989e94",angle)
        for dy in np.arange(u,v,.458):
            x,y=A(3.24,dy)
            tree(x,y,.577,.25,rand.uniform(.666,.87),"shrub")
    for j in range(37):
        box(*A(1.746,5.888+j*1.114),.096,.153,1.081,.108,"d6af44" if j%2 else "413e3d",angle)
    rand.setstate(state)

def build(p,road):
    group("15 柳园餐厅")
    slab(p,-.174,13.02,"e4e7e3:ceramic","a4a6a3")
    slab(p.buffer(1.246,quad_segs=5),12.965,.412,"9eb4bc","dce3e1")
    slab(p.buffer(1.505,quad_segs=5)-p.buffer(1.209,quad_segs=5),13.146,.315,"b7c7cf")
    pts=list(orient(p,sign=1).exterior.coords)
    for u,v in zip(pts,pts[1:]):
        if math.dist(u,v)>3.246:
            windows(u,v,tall=math.dist(u,v)>32 or math.dist(u,A(8.3,0))<1.)
    # Low service structures, rooftop exhaust ducts and fan grilles.
    group("柳园餐厅 · 屋面")
    for i in range(22):
        u=4.6+i*1.56
        box(*A(u,28.2),13.4,.119,54.54,.059,'bac6ca',angle)
    for j in range(7):
        u=15.1+3.267*j
        box(*A(u,47.684),13.384,2.76,4.72,.342,'929ea3',angle)
        cylinder(*A(u,47.39),13.713,.854,1.318+(.45 if j%2 else 0),'98a7a8:metal',12)
        cylinder(*A(u,47.39),14.995+(.45 if j%2 else 0),1.093,.151,'738693:metal',12)
        box(*A(u,42.062),13.391,1.657,7.087,.684,'b2bfc4:metal',angle)
    for j in range(5):
        u=19.9+j*2.24
        box(*A(u,31.8),13.399,2.13,9.1,.178,'8aa3af:glass',angle)
        for k in range(5):
            box(*A(u,27.373+k*2.24),13.585,2.16,.106,.058,'98adb7',angle)
    entrance(road)

