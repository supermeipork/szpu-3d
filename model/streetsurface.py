"""Details shared by rendered streets, stills and the roaming mesh."""
from kit import *
import grades

def curves(g):
    if g.is_empty: return
    if g.geom_type in ('LineString','LinearRing'):
        yield g
    elif hasattr(g,'geoms'):
        for child in g.geoms:
            yield from curves(child)

def skirts(geometry,h,low,paint,mask=None,spacing=.78):
    # Close the projected polygon from the top of the paving down to the
    # substrate along its original exterior. Do not extrude triangulation seams.
    g=geometry.boundary
    if mask is not None: g=g.intersection(mask)
    for curve in curves(g):
        pp=list(shp.segmentize(curve,spacing).coords)
        for p,q in zip(pp,pp[1:]):
            if math.dist(p,q)>.003:
                quad((*p,low),(*q,low),(*q,h),(*p,h),paint)

def fittings(road,side):
    rng=random.Random(7974)
    group('生活区 · 路缘与标线')
    region=unary_union([rect(14,228,63,320),rect(-227,147,-141,257),rect(-96,293,24,383)])
    skirts(side,.16,.058,'959891',region)
    skirts(road,.118,.044,'575955',region)
    # Hex grey kerbstones run along the actual edge, with an expansion gap
    # and a chamfer at the top. Driveways use a lower flat profile.
    rects=unary_union([rect(19.5,229,31.75,280.9),rect(-214,165,-174,220.6)])
    for path in curves(road.boundary.intersection(rects)):
        if path.length<.64:continue
        n=max(1,round(path.length/1.027))
        for i in range(n):
            s=path.length/n
            p=path.interpolate(i*s+.007)
            q=path.interpolate((i+1)*s-.007)
            a=atan2(q.y-p.y,q.x-p.x)
            x,y=(q.x+p.x)*.5,(q.y+p.y)*.5
            sign=1 if road.contains(Point(frame(x,y,a)(0,.24))) else -1
            f=frame(x,y,a)
            w=p.distance(q)
            if w<.18: continue
            if Point(f(0,-.24*sign)).distance(side)>.16:continue
            box(*f(0,-.03*sign),.071,w,.246,.124,rng.choice(['b6b4a7','b5b3ac','afa99f','aca9a1']),a)
            box(*f(0,-.029*sign),.19,w-.013,.227,.014,'c6c4bc',a)
            box(*f(0,.134*sign),.118,w,.074,.004,rng.choice(['4f5253','454a4d','474a4e']),a)
    # Cast manhole covers: recessed rings and paired lifting slots.
    for x,y in [(25.41,252.32),(28.49,272.59),(-194.26,194.5),(-202.41,209.59),
                (-186.01,224.4),(-170.4,227.91)]:
        cylinder(x,y,.1184,.391,.006,'393d3e',32)
        cylinder(x,y,.1241,.352,.0021,'646362',32)
        cylinder(x,y,.126,.318,.0011,'525350',28)
        for j in range(-4,5):
            for k in range(-4,5):
                if j*j+k*k>17:continue
                box(x+.067*j,y+.067*k,.1268,.049,.016,.002,'686a67',.79*(-1)**(j+k))
        for k in [-1,1]:box(x+.21*k,y,.127,.049,.091,.0018,'212525')
    # Branching hairline cracks in the wearing course and a handful of patches.
    for x,y,d,l in [(29.73,254,2.93,2.23),(23,267,.415,2.21), (28.71,269.92,1.6,3.08),
                    (-188.1,185.4,.5,3.56),(-193.1,198.47,-2.94,2.46),(-187.92,221.73,2.34,2.57)]:
        f=frame(x,y,d)
        for i in range(4):
            y0=x0=0.
            z=.1202+i*.00033
            pts=[f(x0,y0)]
            for j in range(11):
                y0+=rng.uniform(-.105,.1)
                x0+=rng.uniform(.049,.215)
                pts.append(f(x0,y0))
            if i==0:
                f=frame(*pts[7],d+rng.uniform(-1.06,1.09))
            else:f=frame(*pts[2],d+rng.uniform(-1.11,1.08))
            slab(LineString(pts).buffer(rng.uniform(.002,.007),quad_segs=1).intersection(road),z,0,'383d41')

