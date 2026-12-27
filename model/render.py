import os, bpy, sys, json
from mathutils import Vector

s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = int(os.getenv("SAMPLES", "6"))
s.cycles.max_bounces = 2
# Low, near-horizontal views look through several layers of leaf cutouts.
s.cycles.transparent_max_bounces = int(os.getenv("FOLIAGE_LAYERS", "64"))
s.cycles.use_denoising = True
# Prefer CUDA on the build workstation, with a CPU fallback on other hosts.
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    if any(dev.type == "CUDA" for dev in prefs.devices):
        for dev in prefs.devices:
            dev.use = dev.type == "CUDA"
        s.cycles.device = "GPU"
except (AttributeError, KeyError, TypeError, RuntimeError):
    s.cycles.device = "CPU"
s.render.resolution_x = int(os.getenv("WIDTH", "1280"))
s.render.resolution_y = int(os.getenv("HEIGHT", "780"))
if "EYE" in os.environ:
    c = s.camera
    c.location = Vector(json.loads(os.environ["EYE"]))
    c.rotation_euler = (
        (Vector(json.loads(os.environ["AIM"])) - c.location).to_track_quat("-Z", "Y").to_euler()
    )
    c.data.lens = float(os.getenv("LENS", "38"))
s.render.filepath = os.path.abspath(os.getenv("OUT", "qa/blender.png"))
bpy.ops.render.render(write_still=True)
