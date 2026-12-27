"""North end of Donghu at the base of the Liuyuan hill.

The GIS aerial stop 15557 shows curved seating terraces, stair openings and
a palm-lined promenade. This keeps the surveyed ends of the shoreline and
uses a fitted circular arc for the intervening section. The steps, bench
profiles and planting are an interpretation of the published image.
"""
from garden import *

R = 14.46
FOCUS = (-7.39,264.0)
def arc(angle,dr=0):
    return FOCUS[0]+(R+dr)*cos(angle), FOCUS[1]+(R+dr)*sin(angle)

def shore(p):
    points=list(p.exterior.coords)
    first=min(range(len(points)),key=lambda n:math.dist(points[n],(-22.85,263.13)))
    last=min(range(len(points)),key=lambda n:math.dist(points[n],(6.86,255.15)))
    assert first<last and abs(points[last][0]-6.86)<.15
    outline=points[:first+1]+[(-21.77,264.46),(-21.18,266.1)]
    outline.extend(arc(j) for j in np.linspace(2.877,.061,45))
    result=Polygon(outline+points[last:],p.interiors)
    assert result.is_valid and abs(result.area-p.area)<90
    return result

def strip(a,b,r,width):
    steps=np.linspace(a,b,1+max(1,round((b-a)*31)))
    return Polygon([arc(t,r) for t in steps]+[arc(t,r+width) for t in steps[::-1]])

def terrace():
    group('东湖 · 柳园亲水台阶')
    # Inner walkway and small bands of planting below the seats.
    slab(strip(.31,2.896,.63,1.88),.09,.201,'b5b3a6','c5c3bb:paving')
    slab(strip(.342,2.88,2.507,.384),.127,.219,'9f9d8f','708d3a:grass')
    tone=random.Random(7361)
    for lo,hi in [(.382,1.917),(2.064,2.805)]:
        for k in range(4):
            rad=2.819+1.176*k
            step=.437+.184*k
            # Separate the stone underside, projecting nosings and lawn strips.
            body=strip(lo,hi,rad,1.199)
            slab(body,.071,step-.105,'9c9890','b3b4af')
            slab(strip(lo,hi,rad-.043,.904),step-.047,.047,'c7c4b9','d5d1c4:paving')
            slab(strip(lo+.018,hi-.018,rad+.907,.26),step-.038,.047,'5f762f','789745:grass')
            for t in np.arange(lo+.081,hi-.029,.076):
                line(arc(t,rad-.044),arc(t,rad+.86),step,.012,.004,'919188')
            for t in np.arange(lo+.046,hi-.042,.054):
                x,y=arc(t,rad+1.036)
                sphere(x,y,step+.026,.141,tinted('719337',tone.uniform(.81,1.131)),1,.414,5)
    for j in range(6):
        slab(strip(1.917,2.064,2.52+j*.837,.847),.12,.239+.118*j,'a8aaa6','d9d6cc:paving')
    for a in [1.914,2.068]:
        beam((*arc(a,2.628),1.172),(*arc(a,7.697),1.852),.036,'a6adb0:metal',7)
        for d in [2.702,4.97,7.384]:
            cylinder(*arc(a,d),.32+(d-2.7)*.135,.025,.873,'89989e:metal',7)
    slab(strip(.381,2.805,7.51,1.396),.08,.967,'969993','bcbab3:paving')
    for j,(t,h) in enumerate(zip(np.linspace(2.53,.22,7),[11.67,13.28,12.09,13.74,12.59,13.41,12.21])):
        x,y=arc(t,1.577+.131*cos(j))
        # The characteristic narrow, ringed palm trunks are in front of the tiers.
        palm(x,y,h,.282)
        for k in range(10):
            cylinder(x,y,1.657+k*.744,.41-.0132*k,.042,'817d69',9)
        ring(x,y,.837,.095,.29,'b4b3a5',.053)
        if j%2==1:
            lamp(*arc(t+.152,2.24),3.23,.287)

def promenade():
    group('生活区 · 坡道铺装')
    spine=LineString([(39.29,159.21),(26.04,194.64),(9.34,234.17),(8.84,254.91),(9.1,265.54)])
    foot=Polygon([(38.39,159.27),(25.09,194.28),(8.59,233.95),(7.89,255.14),
                  (8.2,265.55),(15.45,266.2),(15.32,255.06),(16.11,236.38),
                  (32.24,196.68),(45.24,161.83)])
    slab(foot,.188,0,'b6b5b0:paving')
    slab(spine.buffer(.377,cap_style=2),.208,0,'787e71:grass')
    slab(spine.parallel_offset(.71,'left').buffer(.102,cap_style=2),.201,0,'767b79')
    for start in np.arange(1,spine.length-1,2.87):
        p=spine.interpolate(start)
        q=spine.interpolate(start+.71)
        angle=atan2(q.y-p.y,q.x-p.x)
        f=frame(p.x,p.y,angle)
        slab(LineString([f(0,-6.22),f(0,-.44)]).buffer(.038,cap_style=2),.198,0,'878c89')
    group('景观 · 湖滨树池与休憩处')
    for j,start in enumerate(np.arange(1.32,spine.length,4.4)):
        if 66.5<start<79: continue
        p=spine.interpolate(start)
        q=spine.interpolate(start+.61)
        angle=atan2(q.y-p.y,q.x-p.x)
        f=frame(p.x,p.y,angle)
        if j%3==0:
            lamp(*f(0,-.24),3.63,.19)
        if j%4==1:
            bench(*f(.71,-5.612),angle+pi)
        for k in range(6):
            x,y=f(k*.69-.98,.015)
            if y<230.4 or y>234.16:
                tree(x,y,.584,.204,rand.uniform(.71,1.037),'shrub')
    for y,h in [(239.82,10.56),(248.32,11.82),(256.107,10.84),(262.724,12.23)]:
        x=8.95+(255-y)*.031
        palm(x,y,h,.156)
        ring(x,y,.873,.09,.216,'8c9085',.056)

def understory(road,side,ag):
    # Keep collars of mature trees on the wooded western shore and along the
    # narrow space between the canteen and the promenade. Clear the bridge,
    # the regular trees, water and all actual building footprints.
    group('景观 · 东湖北岸林荫')
    buildings = [g for k,g in ag.items() if "building" in geo.areas[k][1] and g.distance(Point(0,232))<150]
    clear=unary_union([*buildings,road.buffer(.44),ag['r14579386'].buffer(.69)])
    occupied=[(x,y) for x,y,_,_,_ in trees if -75<x<65 and 127<y<326]
    def plant(x,y,r,h,sep=2.46):
        if any((x-a)**2+(y-b)**2<sep**2 for a,b in occupied): return
        if clear.intersects(Point(x,y)): return
        if abs(y-224.1-.34*x)<2.14 and -15<x<18:return
        tree(x,y,r,.137,h)
        occupied.append((x,y))
    g=random.Random(37827)
    for y in np.arange(166,235,5.82):
        x=np.interp(y,[166,210.9,235],[43.55,28.97,23.07])
        plant(x+g.uniform(-1.,.47),y,g.uniform(3.27,5.09),g.uniform(8.75,11.22))
    for i in range(244):
        x=g.uniform(-47,-1.37)
        y=g.uniform(147,273)
        if y>230 and x>-22:continue
        if y>246 and x<-18 and x>-26: continue
        if side.distance(Point(x,y))<.94:continue
        plant(x,y,g.uniform(3.87,6.26),g.uniform(10.95,16.29),4.07)
    for x,y,r,h in [(-13.72,287.91,4.74,11.64),(-23.73,282.74,4.39,12.26),
                    (5.61,287.94,4.39,11.91),(33.06,225.14,4.26,9.86),
                    (40.18,248.24,4.93,10.56),(39.89,181.32,4.91,9.82),
                    (47.58,164.53,4.39,10.37),(32.17,202.34,4.53,10.08)]:
        plant(x,y,r,h)

def build(road,side,ag):
    state=rand.getstate()
    rand.seed(69200)
    terrace()
    promenade()
    understory(road,side,ag)
    rand.setstate(state)

