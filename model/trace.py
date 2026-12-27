"""Blender camera passes following the web path. Run from the project root."""
import os, sys, json, time, bpy
from math import cos, sin, pi
from mathutils import Vector
from pathlib import Path

paths=json.loads(Path('build/paths.json').read_text())
s=bpy.context.scene
c=s.camera
s.render.engine='CYCLES'
pano=os.getenv('PANORAMA')=='1'
if pano:
    # Longitude zero faces north (+Y), with Blender Z as the up vector.
    # Keep equirectangular renders separate from the perspective sequence.
    c.data.type='PANO'
    c.data.panorama_type='EQUIRECTANGULAR'
s.cycles.samples=int(os.getenv('SAMPLES','56' if pano else '40'))
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.019 if pano else .024
bpy.context.preferences.edit.use_global_undo=False
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=40
s.cycles.use_denoising=True
s.cycles.denoiser="OPENIMAGEDENOISE"
s.cycles.denoising_use_gpu=True
s.cycles.use_animated_seed=False
s.cycles.use_auto_tile=pano
if pano: s.cycles.tile_size=1536
s.render.use_persistent_data=True
s.render.resolution_x=int(os.getenv('WIDTH','6144' if pano else '1440'))
s.render.resolution_y=int(os.getenv('HEIGHT','3072' if pano else '1080'))
s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_depth='8'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=7
c.data.lens=float(os.getenv('LENS','18.9'))
c.data.clip_start=.09
c.data.clip_end=14500
prefs=bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type="CUDA"
prefs.refresh_devices()
if any(dev.type=='CUDA' for dev in prefs.devices):
    for dev in prefs.devices:dev.use=dev.type=="CUDA"
    s.cycles.device='GPU'
else:s.cycles.device='CPU'
print('Device',s.cycles.device,'configuration',list((dev.name,dev.use) for dev in prefs.devices),flush=True)

def pose(camera,frame):
    x,y,z,yaw,pitch=frame
    camera.location=Vector((x,y,z))
    if pano:
        camera.rotation_euler=(pi/2,0.,0.)
        return
    camera.rotation_euler=Vector((-sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch))).to_track_quat('-Z','Y').to_euler()

dest=Path(os.getenv('DEST','build/panorama' if pano else 'build/runs')).resolve()
if pano:
    assert s.render.resolution_y*2==s.render.resolution_x
    assert dest!=Path('build/runs').resolve()
dest.mkdir(parents=True,exist_ok=True)
start=time.time()
for name in sys.argv[sys.argv.index('--')+1:] or paths:
    path=paths[name]
    frames=path['frames']
    idx=os.getenv('CHECKS','chapters' if pano else '')
    if idx=='chapters':
        ids=[p['index'] for p in path['chapters']]
    elif idx:
        ids=[int(round(float(t)*(len(frames)-1))) for t in idx.split(',')]
    else:
        ids=range(len(frames))
    for i in ids:
        output=dest/('%s-%04d.png'%(name,i))
        if output.exists() and output.stat().st_size>5000 and (not idx or (pano and idx=='chapters')): continue
        pose(c,frames[i])
        t=time.time()
        staging=output.with_name('.'+output.name)
        s.render.filepath=str(staging)
        result=bpy.ops.render.render(write_still=True)
        if 'FINISHED' not in result or not staging.is_file():
            raise SystemExit(130)
        staging.replace(output)
        print('RENDER',output.name,'%.3fs / %.1fs'%(time.time()-t,time.time()-start),flush=True)
