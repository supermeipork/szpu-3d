"""Shared commuter, step-through and mountain bike assemblies in real metres.

Local +X points toward the front wheel. The ground plane goes through both
tyre contacts. Each row is a collection of linked Blender meshes. The WebGL
viewer groups those same instances into nearby batches on load.
"""
from kit import *
import grades

models = [
    ("通勤", "25577a"), ("通勤", "e5e4d5"), ("通勤", "287d76"),
    ("城市", "ae3547"), ("城市", "87b4c6"), ("城市", "33414a"),
    ("山地", "333a43"), ("山地", "a3b3b4"), ("山地", "7f2433"),
    ("折叠", "dd8f2f"), ("折叠", "9eb59e"), ("山地", "394078"),
]


def bicycle(kind, paint, variant):
    def dye(x):
        return x + ":cycle"

    paint = dye(paint)
    silver, rim, tire, black, gold, brick = [dye(c) for c in
        ("b8c1c5", "99a5ae", "202326", "2b3034", "f6a643", "ad2220")]
    dark = dye("4b5456")
    saddle = dye("6c4330") if variant in [2, 3, 4, 10] else tire
    mountain = kind=="山地"
    folding = kind=="折叠"
    basket = kind=="城市" or (kind=="通勤" and variant!=1)
    R = .242 if folding else .343 if mountain else .318
    r = .027 if mountain else .022
    half = .463 if folding else .528
    def loop(x,y,z,R,r,c,begin=0,end=2*pi,n=28,s=6):
        points=[]
        for i in range(n+1):
            a=begin+(end-begin)*i/n
            for j in range(s):
                b=j*2*pi/s
                f=R+r*cos(b)
                points.append((x+cos(a)*f,y+r*sin(b),z+sin(a)*f))
        faces=[]
        for i in range(n):
            for j in range(s):
                a=i*s+j
                b=i*s+(j+1)%s
                faces.append((a,b,b+s,a+s))
        emit(points,faces,c)

    # Rubber, brushed metal rims, paired spokes, quick releases and reflectors.
    for sign in (-1,1):
        x=sign*half
        loop(x,0,R,R-r,r,tire)
        loop(x,0,R,R-2*r-.008,.013,rim if not mountain else dark,s=4)
        beam((x,-.077,R),(x,.077,R),.021,silver,8)
        for i in range(18):
            a=i*pi/9+.1*variant
            u=x+(R-2*r-.014)*cos(a)
            v=R+(R-2*r-.014)*sin(a)
            beam((x,(-1)**i*.039,R),(u,0,v),.0022 if not mountain else .0028,rim,3)
            if i==2:
                box(x+.65*(u-x),0,R+.65*(v-R)-.014,.058,.014,.026,gold)
        if not mountain:
            loop(x,0,R,R+.022,.019,dark if variant%2 else silver,
                  -.03 if sign<0 else .89, 3.43 if sign<0 else 3.4,n=16,s=5)
            for side in [-1,1]:
                beam((x,side*.052,R),(x+.322*sign,side*.019,R+.126),.0045,dark,4)
        else:
            loop(x,.049,R,.075,.014,silver,n=14,s=4)
            cylinder(x+.032,.051,R+.021,.021,.048,dark,5)
    # The top tube and down tube vary between step-throughs and diamond frames.
    bb=(-.113,0,.263)
    seat=(-.205,0,.71 if mountain else .606 if not folding else .489)
    fork=(.4,0,.802 if mountain else .769)
    low=(.434,0,.662 if not folding else .47)
    beam(bb,seat,.025,paint)
    beam(bb,low,.029 if mountain else .022,paint)
    if mountain or kind=="通勤":
        beam(seat,fork,.021,paint)
    else:
        beam((-.137,0,.369),(.224,0,.429),.023,paint)
        beam((.224,0,.429),low,.024,paint)
    beam(low,fork,.032,paint)
    for d in (-1,1):
        hub=(-half,d*.053,R)
        beam(hub,(-.123,d*.025,.266),.0134,paint,5)
        beam(hub,seat,.012,paint,5)
        a=(half,d*.054,R)
        b=(.478,d*.047,.551)
        beam(a,b,.021 if mountain else .014,dark if mountain else paint,6)
        beam(b,low,.014,silver if mountain else paint,6)
        if not mountain:
            beam(hub,(-.478,d*.053,.725),.007,dark,4)
            beam((-.726,d*.053,.724),(-.216,d*.053,.724),.009,dark,4)
    if not mountain:
        for j in range(7):
            beam((-.68+j*.066,-.059,.722),(-.68+j*.066,.059,.722),.005,dark,4)
        box(-.72,0,.674,.023,.082,.047,brick)
    # Seatpost, saddle, drive, crank, pedal blocks and side stand.
    beam(seat,(-.235,0,.838),.0154,silver,8)
    sphere(-.251,0,.854,.123,saddle,.71,.28,n=10)
    sphere(-.152,0,.849,.079,saddle,.49,.27,n=8)
    loop(bb[0],-.061,bb[2],.082,.014,dark,n=18,s=5)
    for d in [-1,1]:
        beam((-.113,-.068,.263+.079*d),(-half,-.056,R+d*.045),.005,tire,4)
        p=(-.116+.085*d,d*.083,.263+.128*d)
        beam((-.122,d*.07,.263),p,.011,silver,5)
        box(p[0],d*.121,p[2]-.01,.06,.089,.021,black)
    beam((-.32,.037,.305),(-.397,.178,.013),.0095,dark,5)
    # Brake housings, swept bars, grips and bell.
    stem = .985 if mountain else 1.093
    beam(fork,(.36,0,stem-.056),.017,silver,6)
    beam((.36,0,stem-.056),(.431,0,stem),.016,dark,6)
    for d in [-1,1]:
        a=(.41,d*.165,stem+.021)
        beam((.431,0,stem),a,.014,silver)
        b=(.4 if mountain else .328,d*.298,stem+.023)
        beam(a,b,.019,tire)
        beam((.426,d*.157,stem-.022),(.46,d*.253,stem-.047),.0079,dark,5)
        rail([a,(.47,d*.142,stem-.141),(.486,d*.092,.735),(.43,d*.019,.684)],.0035,tire,4)
    sphere(.418,.113,stem+.047,.032,silver,1,.67,8)
    box(.478,0,.771,.047,.051,.047,dark)
    box(.506,0,.778,.017,.037,.033,dye("fff7db"))
    if basket:
        # Wire basket with open top, rim, struts and perforations.
        for z,ww,dd in [(.742,.122,.144),(.833,.139,.156),(.949,.154,.183),(.967,.155,.184)]:
            rail([(.607+ww*a,dd*b,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]],
                 .006 if z<.95 else .009,black,4)
        for i in range(9):
            v=i/4-1
            for d in [-1,1]:
                for a,b in [(v,d),(d,v)]:
                    beam((.607+.122*a,.144*b,.742),(.607+.155*a,.184*b,.969),.0037,black,3)
        box(.606,0,.739,.236,.264,.009,dark)
        beam((half,0,R),(.646,0,.739),.009,dark,5)
        if variant in [2,4]:
            box(.591,.031,.75,.134,.19,.134,dye("ad9473"),.3)
    # Reflective black U-shaped lock.
    loop(-.171,.043,.449,.073,.009,black,n=11,s=4)
    box(-.177,.046,.394,.126,.024,.027,dark)


def instantiate(layout):
    if not layout: return
    flush()
    for idx,(kind,colour) in enumerate(models):
        label=f'单车 · {kind} · {idx:02d}'
        group(label)
        bicycle(kind,colour,idx)
    flush()
    originals = [o for o in bpy.context.scene.objects if o.name.startswith('单车 · ')]
    prototypes = {int(o.name.split(' · ')[2]):o.data for o in originals}
    for ob in originals:
        bpy.data.objects.remove(ob,do_unlink=True)
    for n, (row,x,y,heading,scale,lean,kind) in enumerate(layout):
        dz=float(grades.value(x+.47*cos(heading),y+.47*sin(heading))-
                 grades.value(x-.47*cos(heading),y-.47*sin(heading)))
        z=float(grades.value(x,y))+.223
        ob=bpy.data.objects.new(f'{row} · {n+1:03d}',prototypes[kind])
        assembly=collection('停放单车 · '+row)
        assembly.objects.link(ob)
        ob.location=(x,y,z)
        ob.scale=(scale,)*3
        ob.rotation_euler=(lean,-atan2(dz,.94),heading)
    print('BICYCLES',len(layout),'using',len(prototypes),'linked geometries',flush=True)

