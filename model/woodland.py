"""Closed, irregular forest canopies at the north edge of the Xili Lake model.

Each plant has a shaded inner crown and overlapping lateral branches. The
branches have a curved outer envelope with the UVs of a procedurally rendered
leaf cluster. Cluster orientation follows the branch, not the viewer. The same
linked prototypes are instanced in the editable Blender and mobile GLB scenes.
"""
import kit
from mathutils import Vector
from math import sin,cos,pi,sqrt
import random
import bpy

sites=[]
species=7
distant_species=4

def seed(x,y,ground,r,h,far=False):
    # Seed independently. The survey geometry and the placement sequence of
    # all street fixtures are independent of the variations in the woods.
    g=random.Random(round(17393*x+12913*y))
    template=(species+g.randrange(distant_species)) if far else g.randrange(species)
    if far:
        ground-=.19*r
    else:
        ground+=float(kit.grades.value(x,y)) if ground<.18 else 0
        h=max(7,min(h,23.21+g.uniform(-1.3,.9)))
    sites.append((float(x),float(y),float(ground),float(r),float(h),g.uniform(-pi,pi),template))

def prototype(index):
    kit.group(f"山林树冠母本{index:02}")
    g=random.Random(217714+index)
    f=g.uniform
    far=index>=species
    m=':crown'+str((0,2,3,1,0,3,2,3,2,0,1)[index])
    # Narrow tonal range across each tree, broad changes in chroma and
    # silhouette between neighbours. Lower portions are in shade.
    tint=('aacad0','c7c9b3','9ebca3','82a799','aec69f','b0bec7','b6d2dc',
          'aac4db','aebec3','98adac','8aa6bd')[index]
    phase=f(0,pi*2)
    top=Vector((f(-.08,.07),f(-.09,.06),.951))
    depth=.54 if far else f(.27,.385)
    def lobe(origin,r,heading,tilt,tone,steps,bow):
        out=Vector((cos(heading)*sin(tilt),sin(heading)*sin(tilt),cos(tilt)))
        u=Vector((-sin(heading),cos(heading),0))
        v=out.cross(u).normalized()
        # Positions are in unit plan radius, twice that span vertically.
        def xyz(p):return (p.x,p.y,p.z*.5)
        pts=[xyz(origin+out*bow)]
        uv=[(.5,.5)]
        yaw=f(-.49,.49)
        for j in range(steps):
            a=j*2*pi/steps
            offset=(u*cos(a)+v*sin(a)*f(.86,1.08))*r*f(.92,1.094)
            pts.append(xyz(origin+offset+out*f(-.09,.09)*r))
            uv.append((.5+.49*cos(a+yaw),.5+.49*sin(a+yaw)))
        faces=[(0,i+1,1+(i+1)%steps) for i in range(steps)]
        kit.emit(pts,faces,kit.tinted(tint,tone)+m,uv)
    # Ground-aligned undergrowth shades the stem in the lower storey.
    bottom=2*(top.z-depth)
    lobe(Vector((0,0,bottom-.175)),1.19,phase,.06,.56,9,.41)
    # The middle- and upper-canopy lobes meet on offset radii. There is no
    # flat roof between the branches, even seen from steep drone angles.
    turns=(6,4) if far else (8,6)
    for level,count in enumerate(turns):
        low=level==0
        for j in range(count):
            angle=phase+(j+.39*level)*2*pi/count+f(-.18,.18)
            radius=f(.535,.695) if low else f(.282,.465)
            z=2*top.z-depth*(1.94 if low else .84)+f(-.102,.083)
            o=Vector((radius*cos(angle)+top.x,radius*sin(angle)+top.y,z))
            size=f(.597,.786) if low else f(.504,.694)
            lobe(o,size,angle, f(.86,1.38) if low else f(.32,.91),
                 f(.64,.83) if low else f(.859,1.136),6 if far else 7,size*f(.336,.622))
    for k in range(1 if far else 3):
        a=k*2.4+phase
        o=Vector((.185*cos(a)+top.x,.185*sin(a)+top.y,1.78+f(-.058,.077)))
        lobe(o,f(.497,.622),a,f(.01,.37),f(.93,1.17),8,.231)
    if not far:
        # Smaller, uneven shoots break up the circular outline.
        for j in range(7):
            a=phase+j*2.399964
            z=f(.84,1.72)
            r=.943-.29*((z-1.23)*1.5)**2
            lobe(Vector((r*cos(a),r*sin(a),z)),f(.24,.394),a,
                 f(.32,1.53),f(.8,1.167),5,.143)

def instantiate():
    kit.flush()
    for i in range(species+distant_species):
        prototype(i)
    kit.flush()
    prototypes={}
    for ob in list(bpy.context.scene.objects):
        if not ob.name.startswith('山林树冠母本'):
            continue
        i=int(ob.name[len('山林树冠母本'):][:2])
        prototypes[i]=mesh=ob.data
        for p in mesh.polygons:
            p.use_smooth=True
        bpy.data.objects.remove(ob,do_unlink=True)
    assert len(prototypes)==species+distant_species
    groups=[kit.collection("植被 · "+('远山' if i>=species else '林地')+f" {i:02}") for i in range(len(prototypes))]
    for j,(x,y,z,r,h,a,t) in enumerate(sites):
        ob=bpy.data.objects.new(f'山林{j:05}·{t:02}',prototypes[t])
        groups[t].objects.link(ob)
        ob.location=(x,y,z)
        ob.scale=(r,r,h)
        ob.rotation_euler=(0,0,a)
    print('WOODLAND',len(sites),'canopies',len(prototypes),'linked shapes',flush=True)

