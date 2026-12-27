"""Open, high branching crowns in front of Junyuan. Coordinates in metres.

Tall trees have long trunks rather than stretched leaf cards. Separate bark,
branch clusters and a few thousand curled leaves at the outside of the crown.
"""
from kit import *
from avenue import grow, radial, V, U, span
from garden import trees

def spray(g, origin, axis, sun, length):
    def tip(b, ang, hue):
        l = g.uniform(.183,.367)*length
        across = radial(ang+pi/2, g.uniform(.047,.066)*length, g.uniform(-.02,.02))
        d = radial(ang, g.uniform(.081,.211)*length, -l)
        end=b+d
        bend = d*.41+U*.062
        mid = b+bend
        v = [tuple(b), tuple(mid-across), tuple(mid+U*.031), tuple(mid+across), tuple(end)]
        emit(v,[(0,1,2),(1,4,2),(2,4,3),(2,3,0)],hue+':leaf')
    p=origin+axis
    beam(origin,p,.012,'76715e',4,.0045)
    a=g.uniform(0,2*pi)
    for j in range(9):
        b=origin.lerp(p,.26+j*.092)
        hue=g.choice(['8eb342','658a27','779c42','5f8b37','54813c','75a22d','76a956'])
        tip(b,a,tinted(hue,sun*g.uniform(.8,1.07)))
        a+=2.39996

def flush_of_leaves(g,b,angle,hue,extent):
    """Rosettes of alternate leaves on the ends of pollarded branches."""
    next0=b+radial(angle,.155*extent,.356*extent)
    beam(b,next0,.017,"926f43",5,.009)
    a=angle+g.uniform(-.56,.56)
    for n in range(g.randrange(7,12)):
        a+=2.39996
        p=b.lerp(next0,.48+.047*n)
        lg=g.uniform(.32,.553)*extent
        width=lg*g.uniform(.143,.193)
        across=radial(a+pi/2,width,g.uniform(-.026,.034))
        tilt=g.uniform(.34,.85)
        bend=g.uniform(-.26,.21)
        hinge=p+radial(a,lg*tilt*.624,lg*g.uniform(.00,.27))
        belly=hinge+radial(a+bend,lg*tilt*.431,-lg*.256)
        tip=belly+radial(a+bend,lg*.103,-lg*.417)
        v=[p,hinge-across,hinge+U*.025,hinge+across,belly-across*.918,
           belly+radial(a,.027,.013),belly+across*.914,tip]
        c=tinted(g.choice(['88ae29','86b113','658d16','688d13','7cab21','517e1f',
                           '749d24','97be3e','a7c939','5f9a27']),hue)
        emit([tuple(q) for q in v],[(0,2,1),(1,2,5,4),(4,5,7)],c+':leaf')
        emit([tuple(q) for q in v],[(0,3,2),(2,3,6,5),(5,6,7)],tinted(c,.866)+':leaf')

def specimen(x,y,r,h,seed,dx=0,dy=0,light=1.0):
    ground=.166
    trees.append((x,y,r,h,ground))
    base=V((x,y,float(grades.value(x,y))+ground))
    g=random.Random(seed)
    f=g.uniform
    def trunk(pts,rs,n=6):
        grow(g,pts,rs,n,wood="stem")
    axis=V((dx,dy,0))
    stem=[base-.12*U,base+U*.11,base+U*1.213,base+axis*.24+U*3.971,
          base+axis*.43+U*(h*.49),base+axis*.86+U*(h*.73),base+axis+U*(h-.25)]
    # Continuous bark and lime paint share a boundary. The former outer
    # cylinder exposed strips of bark where it intersected the irregular stem.
    trunk(stem[2:],[.357,.306,.251,.184,.079],14)
    roots=random.Random(seed+4311)
    grow(roots,stem[:3]+[stem[2]+U*.026],[.478,.424,.337,.33],17,True)
    for j in range(10):
        a=j*2.399963+roots.uniform(-.24,.24)
        bend=roots.uniform(-.26,.26)
        reach=roots.uniform(.476,.709)
        grow(roots,[base+radial(a,.275,roots.uniform(.33,.66)),
                    base+radial(a+bend,.414,.224),base+radial(a+.6*bend,reach,.041),
                    base+radial(a+.4*bend,reach+.048,-.158)],
             [.123,.092,.056,.022],7,True)
    buds=random.Random(seed*7187)
    foliage=random.Random(seed*821)
    for j in range(11):
        a=j*2.39996+f(-.23,.23)
        t=j/10
        reach=r*(1-.37*t**4)*f(.74,1.31)
        end=base+axis+radial(a,reach*.72,h-1.261-(1-t)*5.66+f(-.57,.28))
        start=stem[3].lerp(stem[5],t*.89)
        elbow=start.lerp(end,.53)+radial(a+pi*.5,f(-.362,.362),f(.1,.4))
        node=elbow.lerp(end,.61)+radial(a+pi*.5,f(-.18,.18),f(-.31,.05))
        trunk([start,elbow,node,end],[.172-.076*t,.097,.064,.038],7)
        for k in range(5):
            b=node.lerp(end,(k+.3)/5)
            da=a+f(-1.62,1.62)
            q=b+radial(da,f(.36,.81)*min(r*.54,1.2),f(.21,1.73))
            elbow=b.lerp(q,.49)+radial(da+pi/2,f(-.184,.17),-.15)
            trunk([b,elbow,q],[.043,.026,.009],5)
            bright=light*(.75+.37*t)
            if seed in (244,262) and k%2==0:
                # Youthful, open twigs across the lower edge of the gable.
                for t0 in range(4):
                    start0=q.lerp(elbow,.30*t0)
                    az=da+foliage.uniform(-1.4,1.4)
                    twig=radial(az,foliage.uniform(.58,1.49),foliage.uniform(.04,.61))
                    spray(foliage,start0,twig,bright*1.24,.881)
                    for d in [-1,1]:
                        twig0=radial(az+1.14*d,foliage.uniform(.29,.58),foliage.uniform(.13,.46))
                        spray(foliage,start0+twig*.865,twig0,bright*1.34,.83)
            if seed in (173,294):
                for s0 in (0,.27,.58):
                    flush_of_leaves(buds,q.lerp(elbow,s0),da+s0*8.,bright,
                                    buds.uniform(.71,1.51)*(1.16 if seed==173 else 1.02))
            if seed in (173,294) and (j+k)%3!=1:
                # The pruned branches visible in the E-building picture end
                # in clusters of large drooping leaves with bent tips.
                for c in range(2):
                    base0=q.lerp(elbow,.37*c)
                    ax=da+foliage.uniform(-1.03,.742)
                    jump=radial(ax,foliage.uniform(.15,.44),foliage.uniform(.07,.33))
                    spray(foliage,base0,jump,bright*1.13,1.44)
            for m in range(3):
                c=q.lerp(elbow,m*.311)
                v=radial(da+f(-1.4,1.4),f(.42,1.32),f(-.62,1.17))
                hue=tinted(g.choice(['dae7a4','e5e7c1','bbdeaf','d6e8b9']),bright)
                span(g,c,v,f(.88,1.615),hue,'groundflora')
            if k%2 or t>.84:
                for l in range(3):
                    direction=radial(da+l*2.19,f(.473,.791),f(-.08,.432))
                    spray(g,q,direction,bright,1.14)

def junyuan():
    # Raised granite curb around each cutout. The annulus follows the
    # footway grade. Modelled stems above project instead from a fixed base.
    import residential_streets, borders
    group("生活区 · 随坡阔叶树池")
    for j,(x,y) in enumerate(((-207.28,228.94),(-200.2,229.28),
                            (-193.84,231.38),(-185.76,230.51))):
        outer=.869 if j%2 else .902
        residential_streets.wells.append((x,y,outer))
        cylinder(x,y,.037,outer,.196,"92958d",48)
        cylinder(x,y,.233,outer,.031,"b7b6ac",48,outer-.012)
        cylinder(x,y,.262,outer-.121,.012,"534235:mulch",48)
        for n in range(12):
            a=2*pi*n/12
            box(x+(outer-.071)*cos(a),y+(outer-.071)*sin(a),.263,.112,.009,.0017,"656961",a)
        r=random.Random(66479+j)
        for i in range(43):
            a=i*2.399963
            d=r.uniform(.499,outer-.15)
            borders.blade(x+d*cos(a),y+d*sin(a),.272,a,r.uniform(.113,.231),
                          r.choice(borders.shade),r.uniform(.18,.83),.029)
    group("均园 · 坡顶阔叶树")
    specimen(-207.28,228.94,4.06,25.13,173,-.86,-.61,1.19)
    specimen(-200.2,229.28,4.38,17.49,244,-.08,-.35,1.17)
    specimen(-193.84,231.38,4.14,17.65,262,-.15,-.88,1.19)
    specimen(-185.76,230.51,3.81,22.06,294,1.78,.02,1.23)

