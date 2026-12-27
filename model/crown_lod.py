"""Bake the near-field tree geometry at four view elevations in Blender.
The lower-detail WebGL pass only draws these beyond individual leaf resolution."""
import os,sys,bpy
sys.path[:0]=[os.path.abspath(x) for x in [".bdeps","tools","model"]]
from kit import *
from avenue import prototypes
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.cycles.samples=int(os.getenv("RAYS","16"))
sc.cycles.use_denoising=False
sc.cycles.max_bounces=1
sc.cycles.transparent_max_bounces=48
sc.cycles.use_adaptive_sampling=True
sc.view_settings.view_transform="Standard"
sc.world=bpy.data.worlds.new("Sky")
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.76,.87,1,1)
bg.inputs[1].default_value=1.41
prefs=bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type="CUDA"
    prefs.refresh_devices()
    for d in prefs.devices: d.use=d.type=="CUDA"
    if any(d.use for d in prefs.devices): sc.cycles.device="GPU"
except Exception as e: print(e)
cam=bpy.data.cameras.new("Tree angles")
cam.type="ORTHO"
width=17.
cam.ortho_scale=4*width
sc.camera=bpy.data.objects.new("Trees",cam)
sc.collection.objects.link(sc.camera)
sc.camera.location=(0,0,40)
bpy.ops.object.light_add(type='SUN',location=(.7,1.3,2.8))
ob=bpy.context.object
ob.data.energy=3.6
ob.data.angle=.34
ob.data.color=(1,.94,.8)
ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
ps=prototypes()
for i in range(4):
    for j in range(4):
        center=Vector(((i-1.5)*width,(j-1.5)*width,0))
        angle=radians(30*j)
        R=Matrix.Rotation(angle-pi/2,4,'X') @ Matrix.Rotation((i*.44+1.16),4,'Z')
        for mesh in ps[i]:
            ob=bpy.data.objects.new("angle",mesh)
            sc.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(center) @ R @ Matrix.Translation((0,0,-5.7))
sc.render.filepath=ROOT+"/model/foliage/canopy.png"
sc.render.resolution_x=sc.render.resolution_y=int(os.getenv("DIMS","1536"))
bpy.ops.render.render(write_still=True)
