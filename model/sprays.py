"""Bake a four-part branch atlas from curved leaves on an asymmetric branching tree.
The atlas replaces the previous single cutout per crown on avenue trees.
Run blender -b -noaudio --factory-startup -t 3 -P model/sprays.py.
"""
import bpy, sys, os
sys.path[:0]=[os.path.abspath(x) for x in [".bdeps","tools","model"]]
from kit import *

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.cycles.samples=int(os.getenv("RAYS","24"))
sc.cycles.use_denoising=False
sc.cycles.max_bounces=2
sc.cycles.transparent_max_bounces=32
sc.cycles.use_adaptive_sampling=False
sc.view_settings.view_transform="Standard"
sc.world=bpy.data.worlds.new("Diffuse skylight")
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.76,.87,1,1)
bg.inputs[1].default_value=1.15
prefs=bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type="CUDA"
    prefs.refresh_devices()
    for d in prefs.devices: d.use=d.type=="CUDA"
    if any(d.use for d in prefs.devices): sc.cycles.device="GPU"
except Exception as e: print(e)
cam=bpy.data.cameras.new("Crown")
cam.type="ORTHO"
cam.ortho_scale=4.16
sc.camera=bpy.data.objects.new("Bough portrait",cam)
sc.collection.objects.link(sc.camera)
sc.camera.location=(0,0,5)
bpy.ops.object.light_add(type='SUN',location=(1,1.5,1.3))
ob=bpy.context.object
ob.data.energy=3.25
ob.data.angle=.26
ob.data.color=(1,.94,.78)
ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
rand.seed(60761)
def foliage():
    m=mat("lamina")
    n=m.node_tree.nodes
    links=m.node_tree.links
    p=n.get("Principled BSDF")
    p.inputs['Roughness'].default_value=.49
    p.inputs['Specular IOR Level'].default_value=.22
    v=next(q for q in n if q.type=='VERTEX_COLOR')
    f=lambda x: ROOT+'/references/poly/island_tree_01_leaves_'+x
    diffuse=n.new("ShaderNodeTexImage")
    diffuse.image=bpy.data.images.load(f("diff_1k.jpg"))
    mask=n.new("ShaderNodeTexImage")
    mask.image=bpy.data.images.load(f("alpha_1k.png"))
    mask.image.colorspace_settings.name="Non-Color"
    mix=n.new("ShaderNodeMixRGB")
    mix.blend_type="MULTIPLY"
    mix.inputs[0].default_value=1
    links.new(v.outputs[0],mix.inputs[1])
    links.new(diffuse.outputs[0],mix.inputs[2])
    s=n.new("ShaderNodeVectorMath")
    s.operation='MULTIPLY'
    s.inputs[1].default_value=(1.47,2.85,2.1)
    links.new(mix.outputs[0],s.inputs[0])
    links.new(s.outputs[0],p.inputs['Base Color'])
    links.new(s.outputs[0],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=.28
    links.new(mask.outputs[0],p.inputs['Alpha'])
foliage()
def vector(a,tilt=0.):
    return Vector((cos(a)*cos(tilt),sin(a)*cos(tilt),sin(tilt)))
def leaf(base,a,l,w,c):
    left,right,bottom,top=rand.choice([(13,159,424,3),(165,358,398,8),(376,491,374,30),
                                       (534,676,405,10),(696,854,444,21),(16,193,1008,637),
                                       (226,379,1015,579),(430,597,1016,609)])
    axis=vector(a,rand.uniform(-.9,.84))
    normal=axis.cross(vector(a+pi/2))
    rot=rand.uniform(-1.02,1.02)
    across=vector(a+pi/2)*cos(rot)+normal*sin(rot)
    normal=axis.cross(across)
    vs=[]; uv=[]
    for j in range(3):
        t=j/2
        mid=base+axis*l*t+normal*(sin(pi*t)*l*.13)
        for k in range(3):
            p=mid+across*((k-1)*w/2)+normal*(abs(k-1)*w*.12)
            # Guarantee an empty seam even for the longest outlying leaves.
            if abs(p.x-C.x)>.999 or abs(p.y-C.y)>.999: return
            vs.append(p)
            uv.append(((left+(right-left)*k/2)/1024,1-(bottom+(top-bottom)*t)/1024))
    emit(vs,[(i,i+1,i+4,i+3) for i in (0,1,3,4)],c+":lamina",uv)
def shoot(p,q,a,br,style):
    beam(p,q,.004,"70583a",4,.001)
    n=rand.randrange(4,8)
    for j in range(n):
        t=(j+1)/(n+1)
        start=p.lerp(q,t)
        for side in (-1,1):
            rot=a+side*rand.uniform(.37,1.47)
            l=rand.uniform(.095,.173)*(1.1 if style==2 else 1)
            value=br*rand.uniform(.83,1.13)*(.86+t*.21)
            c=tinted(rand.choice(["e1f5ed","e7fbef","caeddc","ece3bf","c2e8f5","d6ede4"]) if style!=3 else "feeec0",value)
            leaf(start,rot,l,l*rand.uniform(.37,.6),c)
    leaf(q,a,.122,.052,"ecf6da")
for variant in range(4):
    group("Spray"+str(variant))
    C=Vector(((variant%2-.5)*2.08,(variant//2-.5)*2.08,0))
    base=C+Vector((rand.uniform(-.11,.13),-.91,0))
    elbow=C+Vector((rand.uniform(-.09,.15),-.47,.04))
    beam(base,elbow,.023,"473b2f",7,.016)
    count=[11,9,13,8][variant]
    for i in range(count):
        a=pi/2+(2*((i+.5)/count)-1)*1.95+rand.uniform(-.27,.27)
        rise=rand.uniform(.45,.73)
        tip=C+Vector((cos(a)*rise, sin(a)*rise*.95-.03,rand.uniform(-.27,.28)))
        mid=elbow.lerp(tip,.53)+Vector((rand.uniform(-.15,.15),-.05,rand.uniform(-.1,.1)))
        beam(elbow,mid,.012,"67503d",5,.007)
        beam(mid,tip,.007,"665337",4,.003)
        for j in range(7):
            t=rand.uniform(.05,1)
            start=mid.lerp(tip,t)
            rot=a+rand.choice([1,-1])*rand.uniform(.11,1.44)
            to=start+vector(rot,rand.uniform(-.7,.7))*rand.uniform(.21,.41)
            if max(abs((to-C).x),abs((to-C).y))>.812: to=start.lerp(to,.38)
            shoot(start,to,rot,1+.27*(to.y-C.y)+.23*to.z,variant)
    for j in range(9):
        p=elbow.lerp(C,rand.random())
        a=rand.random()*2*pi
        shoot(p,p+vector(a)*.26,a,.79,variant)
flush()
sc.render.filepath=ROOT+"/model/foliage/sprays.png"
sc.render.resolution_x=sc.render.resolution_y=int(os.getenv('DIMS','2048'))
bpy.ops.render.render(write_still=True)
