"""Render original alpha foliage textures from botanical cluster geometry."""

import bpy, sys, os

sys.path[:0] = [os.path.abspath(x) for x in [".bdeps", "tools", "model"]]
from kit import *

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 7
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_percentage = 100
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "CUDA"
    if any(d.use for d in prefs.devices):
        sc.cycles.device = "GPU"
except:
    pass
cam = bpy.data.cameras.new("Tree portrait")
cam.type = "ORTHO"
cam.ortho_scale = 2.08
sc.camera = bpy.data.objects.new("Camera", cam)
sc.collection.objects.link(sc.camera)
sc.camera.location = (0, 0, 4)


def render(name, sz):
    flush()
    for m in mats.values():
        p = m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Emission Strength"].default_value = 1.0
    sc.render.filepath = ROOT + "/build/" + name + ".png"
    sc.render.resolution_x = sz
    sc.render.resolution_y = sz
    bpy.ops.render.render(write_still=True)
    for ob in list(sc.objects):
        if ob.type == "MESH":
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(me)


def leaf(x, y, z, a, r, w, c):
    u = r * cos(a)
    v = r * sin(a)
    dx = -sin(a) * w
    dy = cos(a) * w
    quad((x - u, y - v, z), (x - dx, y - dy, z), (x + u, y + v, z), (x + dx, y + dy, z), c + ":leaf")


def offset(s):
    t = rand.uniform(-pi, pi)
    r = rand.random() ** 0.5 * s
    return r * cos(t), r * sin(t)


def crown(variant):
    # A crown is built as branches, secondary clusters, shoots and individual leaves.
    rand.seed(764 + variant)
    top = variant == 3
    pal = [
        ("386d39", "62914c", "7f9f48", "6c9c49"),
        ("508634", "75963a", "84a73f", "a6b93c"),
        ("2e6a47", "396e3c", "59864a", "56843b"),
        ("50803f", "62923e", "789d38", "86aa48"),
    ][variant]
    for j in range(31):
        a = (j + rand.uniform(-0.4, 0.4)) * 2.39996
        rad = 0.67 * ((j + 0.5) / 31) ** 0.52
        cx = rad * cos(a)
        cy = rad * sin(a)
        for i in range(6):
            dx, dy = offset(0.169)
            bx = cx + dx
            by = cy + dy
            br = rand.uniform(0.081, 0.168)
            front = rand.random() * 0.4
            cz = front + 0.39 - 0.5 * hypot(bx, by) + 0.2 * by
            base = (1.0 if top else 0.88 + 0.39 * by) + 0.16 * front + rand.uniform(-0.12, 0.1)
            color = rand.choice(pal)
            for k in range(37):
                u, v = offset(br)
                x = bx + u
                y = by + v
                z = cz + 0.05 * (v / br) + rand.uniform(-0.045, 0.045)
                if hypot(x, y) > 0.945:
                    continue
                fac = base * (0.84 + 0.27 * v / br + rand.uniform(-0.19, 0.18))
                for l in range(17):
                    o, p = offset(0.041)
                    ll = rand.uniform(0.0065, 0.025)
                    leaf(
                        x + o,
                        y + p,
                        z + rand.random() * 0.02,
                        rand.uniform(-pi, pi),
                        ll,
                        ll * rand.uniform(0.28, 0.65),
                        tinted(color, fac * rand.uniform(0.81, 1.29)),
                    )
    render("crown" + str(variant), 768)


def palm():
    for s in [-1, 1]:
        for b in range(102):
            t = b / 102.0
            y = -0.97 + 1.92 * t
            w = sin((t**0.8) * pi) ** 0.65 * rand.uniform(0.77, 0.97)
            skew = (0.02 + 0.18 * t) * rand.uniform(0.7, 1.6)
            color = tinted(
                rand.choice(["386226", "48762b", "678933", "95a843", "648c44"]), rand.uniform(0.8, 1.2)
            )
            quad(
                (0, y - 0.015, 0.01),
                (s * w * 0.47, y - 0.012 + skew * 0.33, 0.02),
                (s * w, y + skew, 0.015),
                (s * w * 0.5, y + 0.022 + skew * 0.33, 0.01),
                color + ":leaf",
            )
    quad((-0.028, -1, 0.04), (0.028, -1, 0.04), (0.005, 1, 0.04), (-0.005, 1, 0.04), "a3a456:leaf")
    render("palm", 768)


palm()
for i in range(4):
    crown(i)
