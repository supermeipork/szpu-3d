"""Bake ground contact and sidewalk masks from model footprints in local coordinates."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import json, numpy as np, sys

k = sys.argv[1] if len(sys.argv) > 1 else "east"
info = json.load(open("build/" + k + "-land.json"))
if k=="east":
    sys.path.insert(0,"model")
    import grades
    # Absolute terrain field shared by the walk controller, the orbit-camera
    # floor limit and material shading. Each sample is 5 cm in elevation.
    x=np.arange(-704,704,dtype=np.float32)
    terrain=grades.value(x[None,:],-x[:,None])
    assert 0 <= terrain.min() and terrain.max() < 12.7
    Image.fromarray(np.rint(terrain*20).astype('uint8')).save('public/models/east-grade.png',optimize=True)
N = 2048
w = 1408 if k == "east" else 1664


def xy(x, y):
    return ((x / w + 0.5) * N, (0.5 - y / w) * N)


def polygon(d, poly, color):
    if poly["type"] == "MultiPolygon":
        for g in poly["coordinates"]:
            polygon(d, dict(type="Polygon", coordinates=g), color)
    else:
        for i, r in enumerate(poly["coordinates"]):
            d.polygon([xy(*p) for p in r], fill=color if i == 0 else 255)


a = Image.new("L", (N, N), 255)
b = a.copy()
dr = ImageDraw.Draw(a)
for p in info["foot"]:
    polygon(dr, p, 0)
blur = lambda g, r: np.asarray(g.filter(ImageFilter.GaussianBlur(r)), float)
f = blur(a, 14) * 0.21 + blur(a, 4) * 0.23 + blur(a, 1.6) * 0.41 + 0.15 * 255
dr = ImageDraw.Draw(b)
for x, y, r, h, z in sorted(info["trees"], key=lambda t: t[2]):
    X, Y = xy(x, y)
    rr = r * N / w
    dr.ellipse((X - rr, Y - rr, X + rr, Y + rr), fill=120)
    dr.ellipse((X - 0.55 * rr, Y - 0.55 * rr, X + 0.55 * rr, Y + 0.55 * rr), fill=66)
occ = (blur(b, 3) * 0.7 + blur(b, 8) * 0.3) / 255
if k=="east":
    # Wide contact patches under stationary objects. Sharp contact is supplied
    # in the browser from camera depth and in the stills through path tracing.
    lots=Image.new("L",(N,N),255)
    ld=ImageDraw.Draw(lots)
    for row in info.get("barriers",[]):
        ld.polygon([xy(*p) for p in row],fill=96)
    for x,y,z,r,h,angle,variant in info.get("avenue",[]):
        u,v=xy(x,y)
        radius=max(.7,r*.135)*N/w
        ld.ellipse((u-radius,v-radius,u+radius,v+radius),fill=17)
    occ*=.24+.45*blur(lots,.78)/255+.31*blur(lots,2.14)/255
img = Image.fromarray((f * occ).astype(np.uint8))
img.save("public/models/" + k + "-occlusion.jpg", quality=90, optimize=True)
# Warm pools of lamplight, derived from road centrelines and public plazas.
from shapely.geometry import shape

lum = Image.new("L", (N, N), 0)
ld = ImageDraw.Draw(lum)


def spot(x, y, r, value):
    u, v = xy(x, y)
    s = N * r / w
    ld.ellipse((u - s, v - s, u + s, v + s), fill=value)


border = shape(info["roads"]).boundary
for line in border.geoms if hasattr(border, "geoms") else [border]:
    if line.length < 26:
        continue
    for t in np.arange(0, line.length, 25.8):
        p = line.interpolate(t)
        spot(p.x, p.y, 3.5, 176)
if k == "east":
    for x in range(225, 358, 11):
        for y in [-1.6, 12.4]:
            spot(x, y, 3.7, 235)
    for r in np.linspace(0, 6.28, 13):
        spot(208.7 + 7.2 * np.cos(r), 5.4 + 7.2 * np.sin(r), 2.1, 210)
    for x, y, r in [
        (355, 5.5, 10),
        (176, 4, 9),
        (35, -91, 5),
        (202, -96, 10),
        (154, -158, 8),
        (-234, 395, 46),
        (-130, 358, 15),
    ]:
        spot(x, y, r, 254)
    for i in range(10):
        spot(60 - i * 3.68, 110 + i * 10, 2.5, 189)
bake = (blur(lum, 4.2) * 0.53 + blur(lum, 13.4) * 0.87 + blur(lum, 22) * 0.65).clip(0, 255)
Image.fromarray(bake.astype(np.uint8)).resize((1024, 1024)).save(
    "public/models/" + k + "-light.jpg", quality=87, optimize=True
)
