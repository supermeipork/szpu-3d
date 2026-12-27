"""Memory-bounded Cycles render for 360 degree stations, with a 44 pixel guard
band on internal edges for the denoiser. Use tools/regions.sh to assemble."""
from pathlib import Path
import bpy, os, sys, time, json, math, struct
from mathutils import Vector

def gpu(s):
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type='CUDA'
    prefs.refresh_devices()
    if any(v.type=='CUDA' for v in prefs.devices):
        for d in prefs.devices: d.use=d.type=='CUDA'
        s.cycles.device='GPU'
    else:
        s.cycles.device='CPU'
    print("Cycles",s.cycles.device,flush=True)

s=bpy.context.scene
W,H=6144,3072
step=1536
margin=44
out=Path('build/panorama')
out.mkdir(exist_ok=True,parents=True)
root=out/'regions'
root.mkdir(exist_ok=True)
s.render.engine='CYCLES'
gpu(s)
s.cycles.samples=int(os.getenv("PANO_SAMPLES",56))
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.019
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=40
s.cycles.use_denoising=True
s.cycles.denoiser="OPENIMAGEDENOISE"
s.cycles.denoising_use_gpu=True
s.cycles.use_animated_seed=False
s.cycles.use_auto_tile=False
s.render.use_persistent_data=True
rd=s.render
rd.resolution_x,rd.resolution_y=W,H
rd.resolution_percentage=100
rd.use_border=True
rd.use_crop_to_border=True
rd.image_settings.file_format='PNG'
rd.image_settings.color_depth='8'
rd.image_settings.color_mode='RGB'
rd.image_settings.compression=10
cam=s.camera
cam.data.type='PANO'
cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.clip_start=.09
cam.data.clip_end=14500
cam.rotation_euler=(math.pi/2,0.,0.)
samples=json.loads(Path('build/paths.json').read_text())
def size(p):
    with p.open('rb') as f:
        head=f.read(24)
    return struct.unpack('>II',head[16:24])
def fraction(i,n):
    # Slightly inside the same pixel after multiplication in single precision.
    return min(1.,(i+.08)/n) if i>0 else 0.
regions=[]
for y in range(0,H,step):
    for x in range(0,W,step):
        ox=max(x-margin,0)
        oy=max(y-margin,0)
        w=min(x+step+margin,W)-ox
        h=min(y+step+margin,H)-oy
        regions.append(dict(x=x,y=y,ox=ox,oy=oy,w=w,h=h,step=step))
(root/'tiles.json').write_text(json.dumps(regions))
start=time.monotonic()
for key in sys.argv[sys.argv.index('--')+1:] or samples:
    path=samples[key]
    for item in path['chapters']:
        i=item['index']
        tag=f'{key}-{i:04d}'
        if (out/(tag+'.png')).exists(): continue
        cam.location=Vector(path['frames'][i][:3])
        for j,r in enumerate(regions):
            saved=root/(tag+f'-{j}.png')
            x,y,w,h=(r[k] for k in ['ox','oy','w','h'])
            if saved.exists() and size(saved)==(w,h):continue
            # Set maximum first when moving to the right. Reset the minimum
            # for leftward jumps between rows as Blender clamps crossed borders.
            rd.border_min_x=rd.border_min_y=0.
            rd.border_max_x=fraction(x+w,W)
            rd.border_max_y=fraction(H-y,H)
            rd.border_min_x=fraction(x,W)
            rd.border_min_y=fraction(H-y-h,H)
            tmp=saved.with_name('.'+saved.name)
            rd.filepath=str(tmp.resolve())
            stamp=time.monotonic()
            state=bpy.ops.render.render(write_still=True)
            if 'FINISHED' not in state or not tmp.exists():raise SystemExit(130)
            assert size(tmp)==(w,h),(tmp,size(tmp),w,h)
            tmp.replace(saved)
            print('REGION',tag,j+1,'of',len(regions),round(time.monotonic()-stamp,2),'s',round(time.monotonic()-start,2),'total',flush=True)

