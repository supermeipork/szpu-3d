"""Subtropical avenue trees. Geometry in metres. One Blender data-block per
growth pattern, shared by all the trees of its type, including in the GLB.
"""
from kit import *

locations=[]
# On narrow verges the canopy grows away from the balcony. Each bearing is
# the local outward vector from the trunk towards the nearest occupied wall.
verge={
 (35.69,259.2):-.17,(35.53,269.8):.26,(37.92,278.5):-1.70,
 (-178.02,189.38):1.12,(-174.11,188.53):1.825,(-185.10,199.10):.259,
 (-193.33,206.23):.259,(-167.41,238.74):1.826,(-157.10,241.28):1.826,
 (-182.47,214.99):-1.316,(-188.64,214.39):-1.316,(21.88,302.42):1.692
}
def plant(x,y,r,h,z):
    g=random.Random(round((x+865)*994+(y+871)*8015))
    direction=verge.get((round(x,2),round(y,2)))
    a,t=(g.uniform(0,2*pi),g.randrange(5)) if direction is None else (direction,5)
    import courtyard
    r,h,a=courtyard.growth(x,y,r,h,a)
    locations.append((x,y,z+float(grades.value(x,y)),r,h,a,t))
    return r,h

U=Vector((0,0,1))
V=Vector

def radial(a,r=1,h=0):
    return V((cos(a)*r,sin(a)*r,h))

def grow(rng,ps,radii,n,white=False,wood="bark"):
    """A continuous tapered limb with an unwrapped cylindrical bark texture."""
    p=[V(v) for v in ps]
    u=(p[-1]-p[0]).normalized().orthogonal().normalized()
    points=[]; uv=[]; fs=[]
    strips=[]
    y=rng.uniform(0,1)
    for j,(q,r) in enumerate(zip(p,radii)):
        axis=(p[min(len(p)-1,j+1)]-p[max(j-1,0)]).normalized()
        v=axis.cross(u).normalized()
        u=v.cross(axis).normalized()
        if j: y+=(p[j]-p[j-1]).length*.53
        for k in range(n+1):
            ang=2*pi*k/n
            dr=r*(1+.058*cos(3*ang+j*.7)+.049*sin(4*ang-j*.44))
            points.append(tuple(q+(u*cos(ang)+v*sin(ang))*dr))
            uv.append((k/n,y))
            if j and k>0:
                i=(j-1)*(n+1)+k-1
                fs.append((i,i+1,i+n+2,i+n+1))
    emit(points,fs,"fffdf5:"+wood if not white else "fcfcfa:lime",uv)

def span(rng,base,axis,w,c,material="spray"):
    along=axis.normalized()
    right=along.orthogonal().normalized()
    up=along.cross(right)
    t=rng.uniform(-pi,pi)
    right=(right*cos(t)+up*sin(t)).normalized()
    perp=along.cross(right)
    v=[]; uv=[]; fs=[]
    tile=rng.randrange(4)
    ox=(tile%2)*.5; oy=(tile//2)*.5
    bend=rng.uniform(-.24,.24)
    for j in range(3):
        for k in range(3):
            a,b=k*.5,j*.5
            q=base+axis*(b-.053)+right*((a-.5)*w)
            q+=perp*((.13*abs(k-1)+bend*sin(b*pi))*w)
            q.z-=b*b*.11*w
            v.append(tuple(q))
            uv.append((ox+.001+a*.498,oy+.001+b*.498))
            if k and j:
                l=3*j+k-4
                fs.append((l,l+1,l+4,l+3))
    emit(v,fs,c+":"+material,uv)

def specimen(i):
    group("行道树母本"+str(i))
    rr=random.Random(40830+i*397)
    f=rr.uniform
    trunk=f(.238,.333)
    th=f(0,2*pi)
    lean=f(.1,.61)
    tilt=radial(th,lean) if i!=5 else radial(pi+.18,.79)
    core=[V((0,0,-.25)),V((0,0,.074)),tilt*.05+U*.41,tilt*.14+U*1.19]
    grow(rr,core,[trunk*1.62,trunk*1.38,trunk*1.12,trunk],12,True)
    # Irregular low root flare. Keep even the biggest avenue tree within
    # the well when it appears on the raised, sloping footway.
    root=random.Random(85420+473*i)
    for j in range(9):
        a=j*2*pi/9+root.uniform(-.224,.216)
        turn=root.uniform(-.43,.37)
        lift=root.uniform(.294,.576)
        l=f(.454,.557)
        grow(rr,[radial(a,trunk*.62,lift),radial(a+turn*.31,trunk+.061,.193),
                 radial(a+turn*.63,l-.064,.084),radial(a+turn,l,-.111)],
             [root.uniform(.096,.154),.098,.054,.016],7,True)
    spine=[core[-1]-U*.012,tilt*.4+U*2.46,tilt*.82+U*3.04,
           tilt+U*4.15,tilt*.81+U*5.42,tilt*.5+U*6.78,tilt+U*8.45]
    grow(rr,spine,[trunk,trunk*.98,trunk*.96,trunk*.83,trunk*.64,.11,.04],12)
    count=[9,10,11,10,9,10][i]
    basecol=["adc6ac","b0c6c6","96b5a4","b8c9ac","9cb2c2","b5c5bf"][i]
    for j in range(count):
        a=th+2.39996*j+f(-.32,.32)
        if i==5: a=pi+(((j*.381966+.063)%1.)-.5)*3.018
        t=j/(count-1)
        start=spine[min(5,int(t*5)+1)]
        length=(1-.76*t*t)*f(2.8,3.72)
        h=5.54+3.76*t+f(-.61,.46)
        end=radial(a,length,h)+tilt
        mid=start.lerp(end,.51)+radial(a+pi*.5,f(-.61,.35),f(-.65,.18))
        knee=start.lerp(mid,.49)+radial(a,f(-.34,.3),f(-.16,.32))
        radius=f(.117,.195)*(1-t*.44)
        grow(rr,[start,knee,mid,end],[radius,radius*.88,radius*.65,.037],7)
        for k in range(6):
            q=mid.lerp(end,(k+.24)/6.)
            da=a+(1 if k%2 else -1)*f(.38,1.85)
            r=f(.56,1.58)
            child=q+radial(da,r,f(-.84,1.57))
            elbow=q.lerp(child,.66)+radial(da+.95,.2,f(-.29,.21))
            grow(rr,[q,elbow,child],[.057,.032,.011],5)
            for l in range(4):
                origin=elbow.lerp(child,f(.06,.88))
                az=da+1.53*l+f(-.71,.71)
                axis=radial(az,f(.31,1.65),f(-1.14,1.96))
                if l==0: axis.z=f(1.2,2.4)
                axis=axis.normalized()*f(1.76,2.71)
                radialdist=(origin+axis*.5).xy.length
                v=f(.82,1.12)*min(1.14,.59+.071*(origin.z+axis.z*.6-4.)+.073*radialdist)
                span(rr,origin,axis,f(1.65,2.42),tinted(basecol,v))

def prototypes():
    flush()
    for i in range(6): specimen(i)
    flush()
    result={}
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("行道树母本"):
            v=int(ob.name[len("行道树母本")])
            mesh=ob.data
            if v==5:
                # Soften the small branch tips at the building side of the crown.
                for point in mesh.vertices:
                    if point.co.x>.417 and point.co.z>2.0:
                        point.co.x=.417+.411*(1-math.exp(-2.43*(point.co.x-.417)))
                mesh.update()
            if mesh.materials[0].name in ("bark","lime"):
                for face in mesh.polygons: face.use_smooth=True
            result.setdefault(v,[]).append(mesh)
            bpy.data.objects.remove(ob,do_unlink=True)
    return result

def instantiate():
    parts=prototypes()
    for i,(x,y,z,r,h,a,t) in enumerate(locations):
        for mesh in parts[t]:
            oid=f"植株{i:04d}·{t}·"+mesh.materials[0].name
            ob=bpy.data.objects.new(oid,mesh)
            collection("景观 · 亚热带行道树 "+str(t)).objects.link(ob)
            ob.location=(x,y,z)
            ob.scale=(r/5,r/5,h/11)
            ob.rotation_euler=(0,0,a)
    print("STREET TREES",len(locations),"using",sum(len(t) for t in parts.values()),"linked geometries",flush=True)
