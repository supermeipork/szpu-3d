"""Native Cycles reference plates, uphill route stations and campus views.

Uses the packed east model without changing its contents. A plate shares the
camera *estimate* and field of view of a catalog record. There are no source
photos, projected meshes or screen overlays in this scene.
"""
from pathlib import Path
import bpy, json, math, os, struct, sys, time
from mathutils import Vector

sys.path.insert(0,str(Path("model").resolve()))
import plate_light
root = Path(os.getenv("PLATE_OUT","delivery"))
fraction = float(os.getenv("PLATE_SIZE","1"))
if root.resolve()==Path("delivery").resolve():
    assert fraction == 1, "small trials must stay out of delivery"
root.mkdir(exist_ok=True)
scene = bpy.context.scene
import courtyard
courtyard.prepare(scene)
rd = scene.render
rd.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = os.getenv("COMPUTE", "CUDA")
    prefs.refresh_devices()
    accelerated = any(d.type == prefs.compute_device_type for d in prefs.devices)
    if accelerated:
        for d in prefs.devices:
            d.use = d.type == prefs.compute_device_type
    scene.cycles.device = "GPU" if accelerated else "CPU"
except (TypeError, ValueError, RuntimeError, AttributeError):
    scene.cycles.device = "CPU"
print("Cycles", scene.cycles.device, flush=True)
cycles = scene.cycles
cycles.samples = int(os.getenv("SAMPLES", 96))
cycles.use_adaptive_sampling = True
cycles.adaptive_threshold = .015
cycles.max_bounces = 5
cycles.diffuse_bounces = 3
cycles.glossy_bounces = 3
cycles.transparent_max_bounces = 52
cycles.use_denoising = True
cycles.denoiser = "OPENIMAGEDENOISE"
cycles.denoising_use_gpu = scene.cycles.device=="GPU"
cycles.use_animated_seed = False
cycles.use_auto_tile = False
rd.use_persistent_data = True
rd.resolution_percentage = 100
rd.use_border = False
rd.pixel_aspect_x = rd.pixel_aspect_y = 1
rd.image_settings.file_format = "PNG"
rd.image_settings.color_depth = '8'
rd.image_settings.color_mode = 'RGB'
rd.image_settings.compression = 24
cam = scene.camera
stock = (cam.location.copy(), cam.rotation_euler.copy(), cam.data.lens)
cam.data.type = "PERSP"
cam.data.clip_start = .09
cam.data.clip_end = 14500.
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 36.
cam.data.shift_x = cam.data.shift_y = 0.
camera_catalog = json.loads(Path("src/catalog.json").read_text())
poses = json.loads(Path("src/angles.json").read_text())
plates = json.loads(Path("src/plates.json").read_text())
selected = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
start = time.monotonic()

def camera(eye, aim, lens):
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(aim)-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens

def render(key, caption, width, height):
    saved = root / ("西丽湖-"+caption+".png")
    dim = (round(width*fraction),round(height*fraction))
    def size(p):
        with p.open('rb') as f:
            return struct.unpack('>II', f.read(24)[16:24])
    if saved.exists() and size(saved) == dim and os.getenv("RENDER_AGAIN") != "1":
        return
    rd.resolution_x,rd.resolution_y=dim
    tmp = saved.with_name("."+saved.name)
    rd.filepath = str(tmp.resolve())
    stamp = time.monotonic()
    state = bpy.ops.render.render(write_still=True)
    if 'FINISHED' not in state or not tmp.exists():
        raise SystemExit(130)
    assert size(tmp) == dim, (tmp,size(tmp),dim)
    tmp.replace(saved)
    print("PLATE",key,caption,dim,round(time.monotonic()-stamp,2),"s total",round(time.monotonic()-start,2),flush=True)

if not selected or 'pairs' in selected or set(selected) & set(plates):
    for key,spec in plates.items():
        if selected and "pairs" not in selected and key not in selected:
            continue
        entry = next(p for p in camera_catalog if p["slug"] == key)
        camera(entry["eye"],entry["aim"],entry["lens"])
        restore=plate_light.setup(scene,key)
        try:
            render(key,spec["caption"],entry["width"],entry["height"])
        finally:
            restore()

if not selected or "paths" in selected or set(selected) & set(poses):
    labels = ["柳园上坡","柳园单车","柳园岗亭","崇理书院入口","均园上坡","均园单车","均园岗亭","均园宿舍"]
    assert len(poses) == len(labels)
    for (key,p), label in zip(poses.items(),labels):
        if selected and "paths" not in selected and key not in selected:
            continue
        x,y,z,yaw,pitch = (p[k] for k in ("x","y","z","yaw","pitch"))
        a = math.cos(pitch)
        aim = (x-a*math.sin(yaw),y+a*math.cos(yaw),z+math.sin(pitch))
        camera((x,y,z),aim,18.9)
        render(key,label,2560,1920)

if not selected or "general" in selected:
    cam.location,cam.rotation_euler,cam.data.lens = stock
    render("overview","航拍",2560,1600)
    camera([401,5.4,8.9],[351,5.5,4.48],30.91)
    render("entrance","正门",2560,1600)
    camera([38,70,1.88],[9,208,13],24.2)
    render("bridge","东湖",2560,1600)

