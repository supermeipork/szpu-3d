"""Generate ground height and obstacle rasters from Blender-exported world geometry."""

import json, os, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import sys
sys.path.insert(0,"model")
import grades


# Blender glTF meshes are stored in untransformed local coordinates, y up.
def mask(key):
    glb = Path("build/" + key + ".glb").read_bytes()
    n = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20 : 20 + n])
    binary = 28 + n

    def array(id):
        a = doc["accessors"][id]
        v = doc["bufferViews"][a["bufferView"]]
        t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        s = {"VEC3": 3, "SCALAR": 1}[a["type"]]
        return np.frombuffer(
            glb, dtype=t, count=a["count"] * s, offset=binary + v["byteOffset"] + a.get("byteOffset", 0)
        ).reshape((-1, 3))

    land = json.load(open("build/" + key + "-land.json"))
    w = 1408
    ground = Image.new("L", (w * 2, w * 2), 0)
    g = ImageDraw.Draw(ground)
    walls = ground.copy()
    d = ImageDraw.Draw(walls)
    faces = {}
    for m in doc["meshes"]:
        for p in m["primitives"]:
            kind = doc["materials"][p["material"]]["name"]
            if kind.startswith("crown") or kind in [
                "bark","lime","spray","groundflora",
                "cycle",
                "hills",
                "palm",
                "city",
                "cityroof",
                "light",
                "reservoir",
            ]:
                continue
            pts = array(p["attributes"]["POSITION"])
            if key == "east":
                # Test the torso relative to the same terrain that supports this patch.
                pts=pts.copy()
                pts[:,1]-=grades.value(pts[:,0],-pts[:,2])
            tri = pts[array(p["indices"])]
            lo = tri[:, :, 1].min(axis=1)
            hi = tri[:, :, 1].max(axis=1)
            low = tri[(lo < 1.77) & (hi > 0.01)]
            for t in low:
                z = t[:, 1]
                bottom = z.min()
                top = z.max()
                xy = [(round(2 * x + w), round(2 * y + w)) for x, y in t[:, [0, 2]].tolist()]
                if kind == "water":
                    faces.setdefault(242, []).append(xy)
                elif top >= 1.15 and bottom <= 1.7:
                    # Intersect the user's torso with the surface, don't include e.g. far roof overhangs.
                    d.polygon(xy, fill=255)
                elif top < 1.15 and top - bottom < 0.68:
                    faces.setdefault(round(max(0, top) * 100), []).append(xy)
    for z, tris in sorted(faces.items(), key=lambda t: 0.265 * 100 if t[0] == 242 else t[0]):
        for xy in tris:
            g.polygon(xy, fill=z)
    for x,y,z,r,h,a,t in land.get("avenue",[]):
        i,j=round(w+2*x),round(w-2*y)
        d.point((i,j),fill=255)
    wo = walls.filter(ImageFilter.MaxFilter(3))
    ground.paste(255, mask=wo)
    if key == "east":
        # Centimetres above each local surface are independent of its absolute height.
        for i in land.get("barriers",[]):
            g.polygon([(round(w+2*x),round(w-2*y)) for x,y in i],fill=255)
        # Keep the centre of each boardwalk passable between its handrails.
        for path in [
            [
                (-5.3, 165),
                (-0.5, 159.1),
                (4.7, 166.4),
                (10.8, 167.1),
                (20.4, 157.32),
                (27.6, 157.81),
                (36.5, 163),
            ]
        ]:
            g.line([(round(w + x * 2), round(w - y * 2)) for x, y in path], fill=52, width=3, joint="curve")
            # The turn just past each last post is wider than the dilated rail mask.
            for (x, y), (u, v) in [(path[0], (-6.0, 165.9)), (path[-1], (37.5, 163.6))]:
                g.line(
                    [(round(w + 2 * x), round(w - 2 * y)), (round(w + 2 * u), round(w - 2 * v))],
                    fill=34,
                    width=3,
                )
        # Sample each column once. Overdrawing with the *last* sub-pixel sample
        # used to raise the island landing by 9 cm above the allowed step.
        # Taper each end onto the bank and clear the rail dilation at the entries.
        for x, y, u, v, rise in [(-9.2, 222.4, 17.6, 231.4, 44), (-11.05, 108.1, 0.45, 110.71, 118)]:
            start, end = round(2 * x), round(2 * u)
            for column in range(start - 3, end + 4):
                t = (column - start) / (end - start)
                i = w + column
                j = round(w - 2 * (y + (v - y) * t))
                approach = max(start - column, column - end, 0)
                z = 48 - 10 * approach if approach else round(48 + rise * np.sin(np.pi * t))
                g.line([(i, j - 1), (i, j + 1)], fill=z)
    inside = Image.new("L", ground.size, 0)
    i = ImageDraw.Draw(inside)
    from shapely.geometry import shape

    # Ground picking must not place a visitor in a sealed footprint, even if there is
    # no triangle inside it at eye level. Leave inner courtyards and doorways open.
    for foot in land["foot"]:
        interior = shape(foot).buffer(-0.65)
        for part in getattr(interior, "geoms", [interior]):
            if part.is_empty:
                continue
            for shape_part in getattr(part, "geoms", [part]):
                if shape_part.is_empty:
                    continue
                from shapely.ops import triangulate

                if shape_part.interiors:
                    for face in triangulate(shape_part):
                        if shape_part.covers(face):
                            g.polygon(
                                [(round(w + x * 2), round(w - y * 2)) for x, y in face.exterior.coords],
                                fill=255,
                            )
                else:
                    g.polygon(
                        [(round(w + x * 2), round(w - y * 2)) for x, y in shape_part.exterior.coords],
                        fill=255,
                    )
    region = shape(land["area"]).buffer(26)
    for p in getattr(region, "geoms", [region]):
        i.polygon([(round(w + x * 2), round(w - y * 2)) for x, y in p.exterior.coords], fill=255)
    ground = Image.composite(ground, Image.new("L", ground.size, 255), inside)
    ground.save("public/models/" + key + "-walk.png", optimize=True)
    print(key, len(faces))


if __name__ == "__main__":
    import sys

    for k in sys.argv[1:] or ("east", "west", "north"):
        mask(k)
