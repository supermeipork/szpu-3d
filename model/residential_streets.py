"""Willow Garden and Junyuan. Local road frames follow the mapped centre lines.

Keep the broad arrangement independent of guessed street furniture. The start,
end and side of each rack, sign or gate can be recalibrated from a field survey.
"""
from garden import *
from bikes import instantiate
import grades

layout = []
centre_lines = {}
speed_bars = []
rail_feet = []
parking = []
free = []
blocks = []
RNG = random.Random(431986)
blue = "154881"
ink = "203648"
railmetal = "9ba9ab:metal"

def area(f, u,v,w,d):
    return Polygon([f(u+i*w*.5,v+j*d*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])

def base(x,y):
    return float(grades.value(x,y))

# Only encroach beneath the asphalt. The edges of a raised forecourt,
# including the entrance in front of E, must stop at the road edge.
road_edge=None
terraces=[]
wells=[]

def landing(g,c='bebdb3:paving',z=.198):
    free.append(g.buffer(.88))
    if road_edge is not None and z>.118 and g.intersects(road_edge):
        g=g.difference(road_edge)
    if g.is_empty:
        return
    if z>.118:
        terraces.append(g)
    group("生活区 · 坡道铺装")
    slab(g,z,0,c)
    import streetsurface
    streetsurface.skirts(g,z,.057,"adaea9")

def pad(x,y,angle,label,short):
    # Different roof profiles and siding on the two prefabricated booths.
    f=frame(x,y,angle)
    h=base(x,y)+.29
    awning=2.05 if short else 2.37
    body='dfded6' if short else 'd8e0df'
    theme='183e67' if short else '164d7f'
    landing(area(f,0,-.24,6.25,4.78),'acb2af:paving',.206)
    blocks.append(area(f,0,0,3.05,2.53))
    group(label+" · 保安亭")
    def cub(u,v,z,w,d,k,c):
        box(*f(u,v),h+z,w,d,k,c,angle)
    def sign(txt,u,v,z,w,t,dir=0,c='ffffff'):
        glyph(txt,f(u,v,h+z),w,t,angle+dir,c,'sign',.006)
    cub(0,0,-.65,3.56,2.86,.674,'868681')
    cub(0,0,0,3.25,2.56,.19,'404b55')
    cub(0,0,.19,3.21,2.48,.87,body)
    cub(0,0,.31,3.24,2.53,.11,theme)
    cub(0,0,.975,3.32,2.59,.107,ink)
    # Separate panes look into a furnished booth instead of a solid block.
    for k in [-1,1]:
        quad(f(-1.59,k*1.231,h+1.082),f(1.59,k*1.231,h+1.082),
             f(1.59,k*1.231,h+2.54),f(-1.59,k*1.231,h+2.54),'6e94a0:kiosk')
        quad(f(k*1.607,-1.235,h+1.082),f(k*1.607,1.235,h+1.082),
             f(k*1.607,1.235,h+2.54),f(k*1.607,-1.235,h+2.54),'729497:kiosk')
    cub(-.337,-.826,1.058,2.16,.59,.059,'ad8e6d')
    cub(.009,-.851,1.112,.37,.184,.038,ink)
    cub(.009,-.851,1.15,.063,.067,.221,ink)
    cub(.009,-.851,1.283,.623,.055,.388,'323739')
    cub(.009,-.819,1.308,.57,.02,.323,'547e94')
    for i in range(3):
        cub(-.956+i*.078,-.942,1.118,.077,.281,.335,['21455a','427297','355372'][i])
        cub(-.956+i*.078,-1.085,1.257,.051,.012,.137,'dadfd9')
    cub(-.14,.32,1.035,.61,.11,.45,'292e32')
    cub(-.14,.37,1.484,.288,.103,.132,'2b3234')
    cub(.33,.89,1.086,1.72,.432,1.047,'a9b3b6')
    for i in range(5):
        cub(-.33+i*.31,.658,1.143,.275,.018,.93,'e0ded1')
        cub(-.33+i*.31,.643,1.466,.09,.02,.054,railmetal)
    for k in [.062,.379,.745]:
        cylinder(*f(k,-.89),h+1.125,.044,.151,'d6e4e5',12)
    for j in range(7):
        cub(0,1.19,2.03+j*.055,3.126,.08,.023,'b8b8b2')
    for s in [-1,1]:
        for j in range(4 if short else 8):
            cub(1.64*s,0,2.454-j*.057,.12,2.45,.021,'b8c2c3')
        for v in [-1.23,-.41,.41,1.23]:
            cub(1.65*s,v,.133,.102,.102,2.63,'dae0de:metal')
        for z in [1.09,2.17,2.52]:
            cub(1.654*s,0,z,.068,2.46,.069,ink)
        for v in [1.24*s,1.26*s]:
            for u in [-1.59,-.61,.6,1.57]:
                cub(u,v,1.035,.059,.073,1.52,body)
            cub(0,v,2.147,3.24,.054,.082,body)
            if s>0:cub(0,v,.2,.042,.052,.77,ink)
        for u in [1.23,.33,-.52,-1.23]:
            cub(u,s*.92,2.525,.19,.19,.048,'fff1cd:light')
    cub(-.52,-1.31,1.046,1.87,.295,.048,'aab7bc:metal')
    cub(1.105,-1.301,.211,.88,.05,.931,ink)
    cub(1.105,-1.301,2.054,.88,.05,.094,ink)
    quad(f(.71,-1.321,h+1.14),f(1.5,-1.321,h+1.14),f(1.5,-1.321,h+2.067),f(.71,-1.321,h+2.067),'6c939b:kiosk')
    cub(1.105,-1.34,.22,.81,.042,.86,body)
    for k in [-1,1]:
        cub(1.105+k*.377,-1.357,1.124,.027,.047,.922,'c5cccd')
    beam(f(.824,-1.388,h+1.02),f(.824,-1.388,h+1.35),.018,railmetal)
    # Front service window, blinds, security insignia and a small notice.
    for i in range(10):
        cub(-.49,-1.285,2.103-i*.027,2.12,.054,.014,'919f9d')
    cub(-.53,-1.306,1.48,.325,.018,.432,'eae7dc')
    cub(-.53,-1.32,1.825,.319,.012,.082,'b82d2f')
    import frontage
    frontage.booth(f,h,angle,short,label)
    cub(0,-.04,2.54,3.53,2.94,.115,ink)
    cub(0,-.115,2.655,awning*2,3.29,.42,theme)
    cub(0,-.115,3.045,awning*2+.04,3.34,.105,'d8e2ea:metal')
    cub(0,-.08,3.148,3.6,2.87,.04,'7f9196')
    cub(0,-1.795,2.666,awning*2,.07,.045,'f1dfba:light')
    sign("校园安保",0,-1.783,2.88,1.456,.278)
    # The raised plaque and screws are attached to the front bay.
    for s in [-1,1]:
        sign("安保值班室",(awning+.013)*s,-.133,2.884,1.438,.255,s*pi/2)
        cub(s*awning,-.114,2.674,.037,3.29,.04,'f8efda:light')
    if not short:
        # Thin riveted stainless edging along the oversailing flat roof.
        for i in range(6):
            cub(0,-1.66+i*.58,3.2,4.74,.032,.036,railmetal)
    # Ventilated condenser unit set behind the booth.
    cub(.34,1.65,.27,.94,.46,.82,'d7d6c8')
    for i in range(11):
        cub(.36,1.891,.399+i*.048,.75,.042,.02,'868d8e')
    for a in [-1,1]:
        for u in [-1,1]:
            cub(u*1.53,a*1.25,.025,.14,.16,2.55,railmetal)
    for u in [-2.7,2.63]:
        v=-1.51
        a,b=f(u,v)
        d=base(a,b)
        import borders
        frontage.glazed_pot(a,b,d+.178)

def parking_sign(x,y,a):
    h=base(x,y)+.19
    f=frame(x,y,a)
    group('生活区 · 停车标志')
    cylinder(x,y,h,.052,2.63,'879194:metal',9)
    box(x,y,h+1.78,.67,.08,.84,'d8dfe1',a)
    for q in [-1,1]:
        b=a+(pi if q>0 else 0)
        box(*f(0,q*.052),h+1.812,.612,.038,.78,'1e5f94',a)
        glyph('P', f(0,q*.077,h+2.301),.28,.351,b,W,'sans',.005)
        glyph('非机动车',f(0,q*.078,h+1.964),.488,.113,b,W,'sign',.0045)

def park(label,start,end,side,spacing=.86):
    x,y=start
    t=atan2(end[1]-y,end[0]-x)
    f=frame(x,y,t)
    length=math.dist(start,end)
    rack=area(f,length/2,0,length+1,2.39)
    landing(rack.buffer(.185,join_style=2),'b5b3a8:paving',.219)
    blocks.append(rack.buffer(-.20))
    parking.append((label,list(rack.exterior.coords)))
    group("生活区 · 路缘与标线")
    slab(rack-rack.buffer(-.07,join_style=2),.2211,0,'efe8cc')
    # Repeated short blue dividers break up the stripe without narrowing the lane.
    count = round(length/spacing)
    stride=length/count
    for i in range(count+1):
        if not i%5:
            slab(area(f,i*stride,0,.067,2.32),.2216,0,'e8e5d7')
        if i==count: continue
        r=RNG.random()
        if r<.085: continue
        heading=t+side*(pi/2+RNG.uniform(-.19,.2))+(pi if r<.31 else 0)
        u,v=f((i+.49)*stride+RNG.uniform(-.088,.088),RNG.uniform(-.115,.18))
        layout.append((label,u,v,heading,RNG.uniform(.919,1.053),RNG.uniform(-.20,-.012),RNG.randrange(len(__import__('bikes').models))))
    # Galvanised wheel stops, alternating with short locking rails.
    group('生活区 · 随坡车架')
    for s in range(0,count,4):
        u=s*stride+.04
        p=f(u,-side*.8,.218)
        q=f(u,side*.79,.218)
        rail([p,f(u,-side*.8,.9),f(u,-side*.73,.98),f(u,side*.72,.98),f(u,side*.79,.9),q],
             .021,railmetal,5)
        beam(f(u,0,.63),f(u,side*.81,.63),.017,railmetal,5)
    if 'G 栋' not in label: parking_sign(*f(.1,1.23*side),t+pi/2 if side>0 else t-pi/2)

def bollard(x,y,h=.73):
    z=base(x,y)+.15
    cylinder(x,y,z,.091,h,'a3acac:metal',18)
    cylinder(x,y,z+h-.198,.092,.09,'c9251f',18)
    cylinder(x,y,z+h-.08,.092,.084,'afbdbf:metal',18)
    cylinder(x,y,z+h-.08,.094,.016,'737f7f',18)
    cylinder(x,y,z+h+.003,.092,.025,'b0b6b7:metal',18,.07)
    cylinder(x,y,z,.139,.073,ink,18)
    for i in range(3):
        cylinder(x+.115*cos(i*2.094),y+.115*sin(i*2.094),z+.069,.017,.027,'939d9d:metal',6)

def portal(label, x,y, key, facing):
    # Street and markings must use the same mapped line. The Willow road
    # changes tangent several metres before the railings.
    axis,span=centre_lines[key]
    station=axis.project(Point(x,y))
    def local(u):
        s=station+facing*u
        p=axis.interpolate(s)
        q=axis.interpolate(s+.01*facing)
        return frame(p.x,p.y,atan2(q.y-p.y,q.x-p.x))
    width=span+.46
    f=local(0.)
    group(label+" · 社区入口")
    for sign in [-1,1]:
        for u in [-2.3,-1.26,1.28,2.35]:
            bollard(*f(u,sign*(width*.5+.81)))
        p,q=f(-1.81,sign*width*.5),f(1.86,sign*width*.5)
        h1=base(*p)+.19
        h2=base(*q)+.19
        for z in [.29,1.01]:
            beam((*p,h1+z),(*q,h2+z),.034,railmetal)
        for u in np.arange(-1.8,1.95,.44):
            v=sign*width*.5
            w=f(u,v)
            rail_feet.append((label,*w))
            cylinder(*w,base(*w)+.151,.036,1.069,railmetal,12)
            cylinder(*w,base(*w)+.153,.058,.115,'7f8989:metal',12)
            cylinder(*w,base(*w)+.179,.076,.03,'909594:metal',12)
            cylinder(*w,base(*w)+1.21,.037,.033,'c8cecb:metal',12,.017)
            if u<-.96 or u>1.2:
                cylinder(*w,base(*w)+1.05,.037,.083,'b3382e',12)
        # Spherical concrete barriers beside the pedestrian channel.
        for u in [3.75,5.25,6.75]:
            p=local(u)(0,sign*(width*.5+.138))
            if road_edge.distance(Point(p))<.272:continue
            z=base(*p)
            cylinder(*p,z+.141,.225,.071,'a6aaa5',10)
            sphere(*p,z+.45,.265,'b5b9b4@sphere',1,1,24)
    group('生活区 · 路缘与标线')
    start=-5.42 if label=='柳园' else -1.69
    near,far=.381,span*.5-.707
    for u in np.arange(start,start+2.7,.58):
        cross=local(u)
        for v in [-1.,1.]:
            bar=area(cross,0,v*(near+far)*.5,.29,far-near)
            assert axis.distance(bar)>.373
            speed_bars.append([label,list(bar.exterior.coords)])
            slab(bar,.1215,0,'d5d2c6@roadstripe')

def traffic(x,y,direction,length,side=1):
    f=frame(x,y,direction)
    # Curb, gully channel and rainwater grates follow the exact graded road.
    group('生活区 · 随坡边沟')
    for n in range(int(length//1.22)):
        u=n*1.22+.61
        RNG.choice(['a2a3a0','afb0ae','b4b5b1'])
        if n%8==5:
            box(*f(u,.27*side),.1185,.65,.358,.006,'4a504f',direction)
            for i in range(-5,6):
                box(*f(u+i*.056,.27*side),.1242,.026,.31,.003,'252c30',direction)
    for u in [4.5,length-2.38]:
        v=.42*side
        for j in range(4):
            box(*f(u+.42*j,v),.11985,.116,.48,.0023,'e2decb',direction)

def note(label,x,y,a):
    f=frame(x,y,a)
    t=base(x,y)
    group(label+" · 导视")
    box(x,y,t+.153,.89,.26,2.314,blue,a)
    box(*f(.518,0),t+.16,.141,.31,2.448,'b52339',a)
    box(x,y,t+.10,1.45,.62,.226,'888c86',a)
    glyph(label,f(.01,-.145,t+1.87),.672,.327,a,W,"sign",.008)
    glyph("学生公寓",f(.01,-.145,t+1.401),.69,.155,a,W,"sign",.007)
    glyph('下车推行',f(.01,-.145,t+.84),.584,.124,a,W,'sign',.007)
    box(*f(.01,-.143),t+1.183,.61,.019,.019,W,a)


def hall_entrance(x,y,z,a,label,width):
    # Portico, sliding doors, parcel shelving, handles and a strip of wall mailboxes.
    f=frame(x,y,a)
    group(label+' · 入户门廊')
    for s in [-1,1]:
        box(*f(s*width*.453,-1.76),z-.34,.34,.45,4.34,L,a)
        box(*f(s*width*.453,-1.76),z-.31,.38,.49,.93,'787d7b',a)
    box(*f(0,-.88),z+3.64,width,.24,1.15,'dcded9',a)
    box(*f(0,-1.13),z+3.43,width+.42,2.97,.36,'f4f5ef',a)
    box(*f(0,-2.496),z+3.85,width+.32,.32,1.03,'eff1ec',a)
    glyph(label,f(0,-2.687,z+4.37),min(width-1,4.28),.74,a,'174588','sign',.035)
    for u in np.arange(-width*.33,width*.34,2.19):
        box(*f(u,-2.25),z+3.37,.67,.15,.082,'fff7d7:light',a)
    box(*f(0,-.01),z+.044,width*.81,.19,3.32,'1b2c33',a)
    for j in range(5):
        u=(j-2)*width*.156
        w=width*.154
        box(*f(u,-.14),z+.165,w,.059,2.37,'254552:glass',a)
        box(*f(u,-.14),z+2.605,w,.059,.69,'477b8b:glass',a)
        box(*f(u,-.182),z+1.32,w,.025,.122,'5184a8',a)
        box(*f(u-w*.5,-.195),z+.16,.051,.054,3.227,L,a)
        if 0<abs(j-2)<1.9:
            p,q=f(u,-.261,z+.858),f(u,-.26,z+1.74)
            beam(p,q,.024,railmetal)
    for i in range(2):
        box(*f(0,-1.35-i*.235),z-.23-i*.16,width-.18+i*.52,2.9+i*.35,.37,'a7a6a1',a)
    box(*f(width*.318,-.47),z+.21,1.32,.61,1.62,'a08f7d',a)
    for j in range(7):
        box(*f(width*.318,-.789),z+.21+j*.235,1.34,.026,.022,'48423e',a)
        for k in range(4):
            if RNG.random()<.25: continue
            u=width*.318+(k-1.5)*.298
            box(*f(u,-.823),z+.245+j*.235,.271,.211,.173,
                RNG.choice(['bd975c','c49c63','cca783','918785','ddd8c2']),a)
            box(*f(u,-.938),z+.31+j*.235,.102,.011,.082,'fbede2',a)

def balconies(ag):
    # Service ducts, air-conditioner fins and rails cast their own shadows.
    from buildings import edges
    for k,g in ag.items():
        name=geo.areas[k][1].get('name','')
        if name not in grades.floors or not name.startswith(('柳园','均园')): continue
        if name in ("柳园F栋","柳园G栋","均园D栋","均园E栋"): continue
        h=grades.floors[name]
        group('生活区 · 台基与散水')
        # Vertical, continuous foundation backing where streets fall past buildings.
        slab(g.simplify(.15),-.12,h+.31,'888e89','a8aca6')
        group(name+' · 外廊')
        for p,q,d,a,f in edges(g.simplify(.24)):
            if d<14:continue
            for u in (.74,d-.8):
                cylinder(*f(u,-.96),h+.11,.07,23.96 if name[0]=='均' else 27.39,'b2b5ad',8)
            if name[2] not in 'DEFGA':continue
            floors=7 if name.startswith('均园') else 8
            n=max(2,round(d/3.7))
            step=(d-1.42)/n
            for j in range(1,floors):
                z = h+.12+j*3.43
                # Light-coloured slab edge and individual slender balcony posts.
                box(*f(d*.5,-.72),z,d-.19,1.48,.17,'d5d9d9',a)
                box(*f(d*.5,-1.41),z+1.17,d-.31,.044,.057,'47575f',a)
                for rail_height in [.37,.56,.75]:
                    box(*f(d*.5,-1.397),z+rail_height,d-.38,.042,.036,'879395',a)
                for i in range(n):
                    u=.69+step*(i+.5)
                    for v in [-.45,-.22,0,.26,.43]:
                        box(*f(u+step*v,-1.38),z+.172,.039,.056,1.03,'747a79',a)
                    if not (i+j)%2:
                        box(*f(u+1.2,-.84),z+.228,.728,.514,.646,'d3d0c8',a)
                        box(*f(u+1.21,-1.108),z+.309,.566,.033,.472,'707b77',a)
                        for s in range(4):
                            box(*f(u+1.21,-1.131),z+.339+.11*s,.547,.021,.036,'aea9a1',a)
                    if RNG.random()<.56:
                        for off in range(RNG.randrange(1,5)):
                            colour=RNG.choice(['596878','aec0b8','c29395','70969e','e4e2da','bb6e61','606866'])
                            u0=u-.95+.365*off
                            box(*f(u0,-1.051),z+1.185,.314,.077,RNG.uniform(.5,1.1),colour,a)

def approach(road):
    global road_edge
    road_edge=road.buffer(.007,quad_segs=3)
    # Use the centre lines and measured orientation of each mapped street, not a mirrored layout.
    landing(LineString([(28.3,289),(34.2,318.9),(28,335),(29,343),(34.3,368)]).buffer(4.4),'aaa9a1:paving',.192)
    landing(Polygon([(34,300),(48,298),(65,310),(59,316),(38,338),(30,338)]),'b6b7b1:paving')
    landing(Polygon([(-30,338),(-72,345),(-79,345),(-79,351.7),(-69,359),(-32,355)]),'c2c3c0:paving')
    free.append(Polygon([(-83,344),(-31,333),(-28,357),(-73,364)]))
    free.append(Polygon([(-36,338),(-9,337),(-6,348),(-34,353)]))
    landing(LineString([(-201.5,221),(-153,234)]).buffer(7.98),'b7b7af:paving',.099)
    landing(LineString([(-183,227),(-185.7,249.4)]).buffer(5.42),'bfc0ba:paving')
    # The school photograph shows the full face of the wall. Keep the
    # nearest parking along the path behind the bed, clear of the ramp.
    court=frame(42.18,300.55,radians(-39.7))
    plaza=Polygon([court(u,v) for u,v in [
        (-10.4,-8.7),(-4.42,-13.27),(7.32,-13.04),(13.52,-9.14),
        (15.16,3.7),(14.65,10.19),(-16.37,10.82),(-16.84,-1.56)]])
    plaza=plaza.difference(road.buffer(.17))
    terraces.append(plaza)
    group('生活区 · 坡道铺装')
    slab(plaza,.183,0,"a8aaa9:paving")
    import streetsurface
    streetsurface.skirts(plaza,.183,.057,"969693")
    pad(35.57,285.36,-1.71,'柳园',False)
    pad(-202.51,226.79,.256,'均园',True)
    note('柳园',20.94,281.47,-.1)
    note('均园',-196.94,217.92,-.59)
    portal('柳园',28.31,285.58,"682194888",1.)
    portal('均园',-199.84,221.01,"535403494",-1.)
    # On the main ascent, both shoulders, then the F/G courtyard and B annex.
    park('柳园 · C 栋外',(33.64,251.63),(33.24,273.33),-1)
    park('柳园 · 正业路',(19.43,255.5),(19.08,273.8),1)
    park('柳园 · 湖侧',(18.98,275.1),(19.13,279.56),1)
    park('柳园 · 崇理书院',court(-13.31,7.57),court(.02,7.57),-1,.93)
    # Planting is generated from the reserved strip on the landscape plan.
    # Local changes to the cycle stands must not scatter trees all over again.
    dx,dy=43.26-32.95,297.39-305.86
    strip=frame(32.95,305.86,atan2(dy,dx))
    length=hypot(dx,dy)
    free[-1]=area(strip,length*.5,0,length+1,2.39).buffer(.185,join_style=2).buffer(.88)
    park('柳园 · D 栋',(16.92,290.82),(-3.8,294.55),1)
    park('柳园 · G 栋',(-40.57,354.99),(-63.2,358.06),-1,.83)
    park('柳园 · G 栋东',(-36.4,354.37),(-39.4,354.82),-1,.78)
    # Junyuan approaches Zhengxing Road from the other side of the lake.
    park('均园 · 坡道西',(-186.08,175.43),(-201.75,197.93),1)
    # Leave a real break between the two banks. A continuous rack would
    # strike the D wing near (-189.9, 202.3) as well as two mature tree wells.
    park('均园 · 坡道东下段',(-179.76,188.46),(-188.25,200.06),-1,.76)
    park('均园 · 坡道东上段',(-193.45,207.69),(-197.77,213.81),-1,.75)
    park('均园 · E 栋西',(-198.32,227.67),(-189.79,229.86),1,.81)
    park('均园 · E 栋东',(-175.47,233.69),(-155.21,239.12),1)
    park('均园 · D 栋',(-186.61,218.79),(-155.47,226.79),-1)
    import chongli
    chongli.complete(blocks,free)
    traffic(22.34,256,pi*.505,14,1)
    traffic(30.02,269.18,1.43,12,-1)
    traffic(-181.93,187.49,2.193,32,-1)
    traffic(-191.62,187.51,2.192,28,1)
    for i in range(10):
        x=-33.8+sin(i*.12)*.9
        y=340.42+1.51*i
        z=base(x,y)
        group('柳园 · 广场')
        cylinder(x,y,z+.191,.236,.094,'b2b7b5',10)
        sphere(x,y,z+.429,.251,'b3b6b4',1,1.04,24)

def plant():
    group('生活区 · 随坡花坛')
    for p,q in [((15.45,253.7),(15.73,279.1)),((36.22,254),(36.54,276.1)),
                ((-179.16,191.02),(-186.28,201.22)),
                ((-192.92,210.03),(-195.33,213.51)),
                ((-184.46,169.28),(-206.21,199.62)),((-176.47,235.6),(-154.9,241.08))]:
        import borders
        borders.bed(p,q,.798)
    # Local avenues of taller shade trees. Keep the visual axis at the entrance clear.
    group('生活区 · 行道树')
    for p,q,count in [((14.3,248),(13.1,283),5),((36.31,252.9),(37.92,278.5),4),
                    ((-45.9,338.14),(-70.2,342.82),4),((-44.8,327.6),(-42.9,335.4),3),
                    ((-186.14,170.27),(-214.6,208.43),6),((-176.11,191.02),(-195.52,215.17),4),
                    ((-177.73,236.2),(-157.1,241.28),3)]:
        for t in np.linspace(0,1,count):
            x,y=np.array(p)*(1-t)+np.array(q)*t
            r=RNG.uniform(4.11,5.61)
            if p[0]==36.31:
                # The bike canopy is bounded by the two projecting washrooms.
                if .18<t<.5: x,y,r=35.69,259.20,4.72
                if .5<t<.85: x,y,r=35.53,269.80,4.26
            if p[0]==-176.11:
                # Keep trunks outside the gallery, including the upper setback.
                if t<.18: x,y,r=-174.11,188.53,3.86
                if .18<t<.5: x,y,r=-178.02,189.38,3.299
                if .5<t<.85: x,y,r=-188.64,214.39,2.983
            z=base(x,y)
            if x<-40 and y>310:tree(x,y,r*.671,.12,RNG.uniform(8.9,11.4))
            else:tree(x,y,r,.11,RNG.uniform(10.6,13.35))
            free.append(Point(x,y).buffer(3))
    # The Zhengye Road gallery shows tall trees over the kerb with a
    # clear lower trunk and a filtered canopy. Keep the racks behind them.
    group('生活区 · 随坡树池')
    for x,y,r,h in [
        (21.38,247.8,5.4,13.42),(21.21,259.88,5.65,14.6),(21.01,270.28,5.22,12.74),
        (31.98,251.02,5.31,13.59),(31.66,261.84,5.82,14.93),(32.11,274.37,5.17,14.87),
        (-190.7,185.99,4.91,13.03),(-197.58,195.36,5.07,13.41),(-205.2,204.66,4.84,13.89),
        (-185.10,199.10,4.53,12.74),(-193.33,206.23,4.45,12.99),
        (-172.47,224.15,4.43,11.88),(-183.41,221.56,4.12,12.77)]:
        # Keep the planting areas at their original extent, adjusting only
        # individual trees and their wells where the cycle bays narrow.
        free.append(Point(x,y).buffer(2))
        x,y,outer={
            (21.21,259.88):(21.29,259.88,.715),
            (21.01,270.28):(21.09,270.28,.715),
            (31.98,251.02):(31.72,250.96,.708),
            (31.66,261.84):(31.50,261.84,.705),
            (32.11,274.37):(32.11,274.57,.717),
            (-172.47,224.15):(-172.53,224.35,.632),
            (-183.41,221.56):(-183.43,221.50,.598),
        }.get((x,y),(x,y,.74))
        tree(x,y,r,.195,h)
        wells.append((x,y,outer))
        cylinder(x,y,.131,outer,.089,'a6a399',36)
        cylinder(x,y,.219,outer,.009,'bcb9ae',36,outer-.013)
        cylinder(x,y,.221,outer-.079,.011,'554332:mulch',36)
        import borders
        borders.tree_soil(x,y,outer/.74)
        for j in range(66):
            p=j*2.399
            d=(.45+.192*((j*.1113)%1.))*outer/.74
            borders.blade(x+d*cos(p),y+d*sin(p),.229,p,.125+.103*sin(j*.88),borders.pick(borders.shade),.61,.029)
    group('生活区 · 路灯')
    for x,y in [(21.26,253.5),(31.05,267.02),(21.76,288.18),(29.01,313.76),
                (-38.6,352.52),(-200.36,226.19),(-156.8,237.3),(-193.11,209.97),
                (-206.44,207.64),(-178.79,187.72),(-179,231.85),(-44.2,318.1)]:
        lamp(x,y,5.79,base(x,y)+.112,False)

def build(ag,road):
    state=rand.getstate()
    rand.seed(22209)
    balconies(ag)
    approach(road)
    hall_entrance(-182.68,248.62,10.65,.255,'均园公寓',8.5)
    plant()
    import borders
    borders.verges()
    rand.setstate(state)
    instantiate(layout)
    return free
