"""Blender geometry tools. Coordinates in metres. +Z up. Boxes specified by base."""

import bpy, os, math, sys, random
from math import pi, sin, cos, sqrt, atan2, hypot, radians, ceil
from mathutils import Vector, Matrix
from functools import lru_cache
from collections import defaultdict
from contextlib import contextmanager
import numpy as np
import shapely as shp
from shapely.geometry import Point, LineString, Polygon, box as rect
from shapely.ops import unary_union
from shapely.affinity import rotate, translate
from shapely.geometry.polygon import orient
import mapbox_earcut as earcut
import geo, grades

ROOT = os.path.abspath(os.getcwd())
rand = random.Random(1993)
W = "f2f2eb"
L = "dce2e1"
C = "b1bebd"
D = "647179"
K = "25333b"
B = "3184ad"
T = "4897aa"
A = "63686f"
P = "dccdb9"
R = "af2632"
mats = {}
texts = []
studio_finishes = []


class Bundle:
    def __init__(self):
        self.v = []
        self.f = []
        self.c = []
        self.uv = []
        self.finishes = []

    def add(self, vs, fs, c, uv=None):
        n = len(self.v)
        self.v.extend(vs)
        self.f.extend(tuple(i + n for i in f) for f in fs)
        self.c.extend([c] * len(vs))
        if uv is not None:
            self.uv.extend(uv)


bins = defaultdict(Bundle)
cur = "Scene"


def group(name):
    global cur
    cur = name


def matkey(c):
    return c[7:] if len(c) > 6 else "stone"


@lru_cache(None)
def rgb(c):
    return tuple(int(c[i : i + 2], 16) / 255 for i in [0, 2, 4]) + (1.0,)


def tinted(c, f):
    return "".join("%02x" % max(0, min(255, round(n * f * 255))) for n in rgb(c)[:3]) + c[6:]


def mat(kind):
    if kind in mats:
        return mats[kind]
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    ns = m.node_tree.nodes
    links = m.node_tree.links
    p = ns.get("Principled BSDF")
    v = ns.new("ShaderNodeVertexColor")
    v.layer_name = "Color"
    v.location = (-600, 210)
    links.new(v.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = {
        "enamel": 0.22,
        "glass": 0.19,
        "metal": 0.26,
        "water": 0.2,
        "light": 0.3,
    }.get(kind, 0.75)
    p.inputs["Metallic"].default_value = {"enamel": 0.18, "glass": 0.45, "metal": 0.65, "water": 0.18}.get(
        kind, 0.0
    )
    if kind in ["light", "leaf"]:
        links.new(v.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 0.5 if kind == "light" else 0.11
    if kind.startswith("crown") or kind in ("palm","bark","spray","lime","groundflora","stem"):
        tex = ns.new("ShaderNodeTexImage")
        file={"bark":"references/poly/bark_brown_02_Diffuse_1k.jpg",
              "stem":"references/poly/bark_brown_02_Diffuse_1k.jpg",
              "lime":"references/poly/bark_brown_02_Diffuse_1k.jpg",
              "groundflora":"model/foliage/sprays.png","spray":"model/foliage/sprays.png"}.get(kind,"build/"+kind+".png")
        tex.image = bpy.data.images.load(ROOT+"/"+file, check_existing=True)
        tex.location = (-720, -220)
        mix = ns.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.location = (-300, 0)
        links.new(tex.outputs["Color"], mix.inputs[1])
        links.new(v.outputs["Color"], mix.inputs[2])
        links.new(mix.outputs[0], p.inputs["Base Color"])
        links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
        links.new(mix.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = {"spray":.15,"bark":.02,"stem":.025,"lime":.02}.get(kind,.24)
        if kind=="lime":
            mix.inputs[0].default_value=.36
        m.surface_render_method = "DITHERED"
    mats[kind] = m
    return m


def emit(vs, fs, c, uv=None):
    if not fs:
        return
    # Keep real-time draw calls batched. The offline renderer also remembers
    # which connected components need a different finish after glTF export.
    color, _, treatment = c.partition("@")
    bundle = bins[(cur, matkey(color))]
    if treatment:
        bundle.finishes.append(
            (
                treatment,
                range(len(bundle.v), len(bundle.v) + len(vs)),
                range(len(bundle.f), len(bundle.f) + len(fs)),
            )
        )
    bundle.add(vs, fs, color, uv)


def quad(a, b, c, d, color, uv=None):
    emit([a, b, c, d], [(0, 1, 2, 3)], color, uv)


def flush():
    for (name, kind), b in list(bins.items()):
        if not b.f:
            continue
        m = bpy.data.meshes.new(name + " · " + kind)
        m.from_pydata(b.v, [], b.f)
        if grades.enabled:
            grades.displace(name, m)
        if name=='均园 · 坡顶阔叶树' and kind in ('stem','lime'):
            for poly in m.polygons:
                poly.use_smooth=True
        m.update()
        if b.finishes:
            studio_finishes.append((m, b.finishes))
        color = m.color_attributes.new(name="Color", type="BYTE_COLOR", domain="POINT")
        cols = np.asarray([rgb(c) for c in b.c], np.float32)
        color.data.foreach_set("color_srgb", cols.ravel())
        m.color_attributes.active_color = color
        if b.uv:
            u = m.uv_layers.new(name="UVMap")
            ids = np.empty(len(m.loops), dtype="i")
            m.loops.foreach_get("vertex_index", ids)
            u.data.foreach_set("uv", np.array(b.uv, dtype=np.float32)[ids].ravel())
        if name.endswith(' · 保安亭') and kind=='leaf':
            # Weld after assigning the colours. Smooth the curved blades
            # individually, retaining a separate material from the canopy.
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(m)
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00013)
            bm.to_mesh(m)
            bm.free()
            for poly in m.polygons:poly.use_smooth=True
            m.update()
        m.materials.append(mat(kind))
        ob = bpy.data.objects.new(m.name, m)
        collection(name).objects.link(ob)
        del bins[(name, kind)]


def collection(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def box(x, y, z, w, d, h, c=W, a=0):
    u, v = cos(a) * w * 0.5, sin(a) * w * 0.5
    s, t = -sin(a) * d * 0.5, cos(a) * d * 0.5
    vs = [
        (x + i * u + j * s, y + i * v + j * t, k)
        for k in (z, z + h)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    emit(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)


def cylinder(x, y, z, r, h, c=W, n=12, rt=None):
    rt = r if rt == None else rt
    vs = [
        (x + rad * cos(i * 2 * pi / n), y + rad * sin(i * 2 * pi / n), k)
        for rad, k in [(r, z), (rt, z + h)]
        for i in range(n)
    ]
    fs = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [
        tuple(reversed(range(n))),
        tuple(range(n, n * 2)),
    ]
    emit(vs, fs, c)


def beam(p, q, r, c=W, n=6, r2=None):
    f = Vector(q) - Vector(p)
    if f.length < 0.0001:
        return
    f.normalize()
    u = f.orthogonal().normalized()
    v = f.cross(u)
    vs = [
        tuple(Vector(o) + rad * (u * cos(i * 2 * pi / n) + v * sin(i * 2 * pi / n)))
        for o, rad in [(p, r), (q, r if r2 == None else r2)]
        for i in range(n)
    ]
    fs = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [
        tuple(reversed(range(n))),
        tuple(range(n, n * 2)),
    ]
    emit(vs, fs, c)


def rail(pts, r, c=W, n=6):
    for p, q in zip(pts, pts[1:]):
        beam(p, q, r, c, n)


def sphere(x, y, z, r, c, ys=1, zs=1, n=12):
    m = n // 2
    vs = [
        (
            x + r * cos(a * 2 * pi / n) * cos(b * pi / m - pi / 2),
            y + r * ys * sin(a * 2 * pi / n) * cos(b * pi / m - pi / 2),
            z + r * zs * sin(b * pi / m - pi / 2),
        )
        for b in range(1, m)
        for a in range(n)
    ]
    end = len(vs)
    vs.extend([(x, y, z - r * zs), (x, y, z + r * zs)])
    fs = [
        (j * n + i, j * n + (i + 1) % n, j * n + (i + 1) % n + n, j * n + i + n)
        for j in range(m - 2)
        for i in range(n)
    ]
    for i in range(n):
        fs.extend([(end, (i + 1) % n, i), (end + 1, end - n + i, end - n + (i + 1) % n)])
    emit(vs, fs, c)


def pieces(g):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        if g.area > 0.0001:
            yield orient(g, sign=1)
    elif hasattr(g, "geoms"):
        for sub in g.geoms:
            yield from pieces(sub)


def slab(g, z, h, c, top=None):
    if grades.enabled and grades.surface(cur) and z+h >= .065 and g.intersects(grades.region):
        # Clip planar footprints before draping. A triangle never bridges two
        # changes in grade. Keep undersides and the deep perimeter separate.
        for part in grades.split(g):
            plain_slab(part,z+h,0,top or c)
        if h and cur == "地形基底":
            for poly in pieces(g):
                for p,q in zip(poly.exterior.coords, list(poly.exterior.coords)[1:]):
                    quad((*p,z),(*q,z),(*q,z+h),(*p,z+h),c)
        return
    plain_slab(g,z,h,c,top)


def plain_slab(g, z, h, c, top=None):
    for poly in pieces(g):
        rings = [list(r.coords)[:-1] for r in [poly.exterior, *poly.interiors]]
        pts = sum(rings, [])
        ids = earcut.triangulate_float64(
            np.asarray(pts, "d"), np.cumsum(list(map(len, rings)), dtype=np.uint32)
        )
        fs = list(map(tuple, ids.reshape(-1, 3).tolist()))
        vs = [(x, y, z + h) for x, y in pts]
        if h == 0:
            emit(vs, fs, c)
            continue
        if top:
            emit(vs, fs, top)
            fs = []
        N = len(pts)
        b = 0
        for ring in rings:
            m = len(ring)
            for j in range(m):
                i = b + j
                k = b + ((j + 1) % m)
                fs.append((i + N, k + N, k, i))
            b += m
        vs.extend([(x, y, z) for x, y in pts])
        emit(vs, fs, c)


def line(p, q, z, d, h, c):
    x, y = p
    u, v = q
    box((x + u) * 0.5, (y + v) * 0.5, z, hypot(u - x, v - y), d, h, c, atan2(v - y, u - x))


def stripe(path, width, z, c, h=0):
    slab(LineString(path).buffer(width / 2, cap_style=2, join_style=2), z, h, c)


def frame(x, y, a=0):
    co, si = cos(a), sin(a)

    def trans(u, v, *rest):
        return (x + co * u - si * v, y + si * u + co * v, *rest)

    return trans


def glyph(label, xyz, w, h, a=0, c=K, font="brush", depth=0.04):
    # Local X is the baseline, front normal is (sin a, -cos a).
    texts.append((cur, label, xyz, w, h, a, c, font, depth))


def make_text():
    from bpy_extras.object_utils import object_data_add

    fonts = {
        "sign": bpy.data.fonts.load(ROOT + "/model/fonts/SchoolSigns.otf"),
        "stone": bpy.data.fonts.load(ROOT + "/model/fonts/inscriptions.otf"),
        "brush": bpy.data.fonts.load(ROOT + "/model/fonts/MaShanZheng.ttf"),
        "sans": bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    }
    for name, label, xyz, w, h, a, c, f, depth in texts:
        curve = bpy.data.curves.new(label, "FONT")
        curve.body = label
        curve.font = fonts[f]
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.resolution_u = 3
        curve.extrude = 0
        obj = bpy.data.objects.new("Lettering", curve)
        bpy.context.scene.collection.objects.link(obj)
        deps = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(deps)
        tmp = ev.to_mesh()
        co = np.array([v.co[:] for v in tmp.vertices])
        assert co.size, label
        wh = np.ptp(co, axis=0)
        curve.extrude = depth * wh[0] / w
        ev.to_mesh_clear()
        bpy.context.view_layer.update()
        ev = obj.evaluated_get(deps)
        tmp = ev.to_mesh()
        matx = (
            Matrix.Translation(Vector(xyz))
            @ Matrix.Rotation(a, 4, "Z")
            @ Matrix.Rotation(pi / 2, 4, "X")
            @ Matrix.Diagonal(Vector((w / wh[0], h / wh[1], w / wh[0], 1)))
            @ Matrix.Translation(Vector(-0.5 * (co.max(axis=0) + co.min(axis=0))))
        )
        group(name)
        emit([tuple(matx @ v.co) for v in tmp.vertices], [tuple(p.vertices) for p in tmp.polygons], c)
        ev.to_mesh_clear()
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.curves.remove(curve)
    texts.clear()


def ring(x, y, r, w, z, c, h=0):
    disk = Point(x, y)
    slab(disk.buffer(r, 32).difference(disk.buffer(r - w, 32)), z, h, c)


def arc(x, y, r, a, b, n, z):
    return [(x + r * cos(t), y + r * sin(t), z) for t in np.linspace(a, b, n + 1)]


def glass(f=1):
    return (
        tinted(
            rand.choice(
                [
                    "315967",
                    "477784",
                    "385965",
                    "436878",
                    "68909a",
                    "547887",
                    "375a69",
                    "254653",
                    "87a5a5",
                    "34535b",
                ]
            ),
            f,
        )
        + ":glass"
    )


def tree_pit(x, y, r):
    cylinder(x, y, 0.17, r, 0.15, C, 12)
    cylinder(x, y, 0.318, r - 0.12, 0.04, "614c38", 12)
