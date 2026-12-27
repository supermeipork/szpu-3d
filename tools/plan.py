from geo import *
from PIL import Image, ImageDraw, ImageFont
import sys

r = tuple(map(float, sys.argv[1:])) if len(sys.argv) > 1 else (-550, -350, 450, 600, 1.35)
X0, Y0, X1, Y1, S = r
view = box(X0, Y0, X1, Y1)


def coord(x, y):
    return (round((x - X0) * S), round((Y1 - y) * S))


img = Image.new("RGB", coord(X1, Y0), "#f5f8f1")
d = ImageDraw.Draw(img)
for i in range(int(X0) // 50 * 50, int(X1), 50):
    for j in range(int(Y0) // 50 * 50, int(Y1), 50):
        x, y = coord(i, j)
        d.line((x, 0, x, img.height), fill="#c5cacc")
        d.line((0, y, img.width, y), fill="#c5cacc")
for k, (g, t) in areas.items():
    if not g.intersects(view):
        continue
    c = (
        "#e1ab8a"
        if "building" in t
        else "#8ebcda"
        if t.get("natural") == "water" or "water" in t
        else "#c1d399"
        if "leisure" in t
        else "#f3d1a1"
        if "landuse" in t
        else ""
    )
    if c or "深圳职业技术大学" in t.get("name", ""):
        for a in getattr(g, "geoms", [g]):
            d.polygon(
                [coord(*p) for p in a.exterior.coords],
                fill=c or None,
                outline="#876141" if c else "red",
                width=1 if c else 3,
            )
            for ring in a.interiors:
                d.polygon([coord(*p) for p in ring.coords], fill="#fcfcfc", outline="grey")
for k, (a, t) in ways.items():
    if "highway" in t and a.intersects(view):
        d.line(
            [coord(*p) for p in a.coords],
            fill="#b39e83" if t["highway"] in ("footway", "steps", "path", "cycleway") else "#67676c",
            width=2 if t["highway"] in ("footway", "steps", "path", "cycleway") else 5,
        )
for i in range(int(X0) // 50 * 50, int(X1), 50):
    for j in range(int(Y0) // 50 * 50, int(Y1), 50):
        x, y = coord(i, j)
        d.text((x, y), str(i) + "," + str(j), fill="#565793")
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 14)
for k, (g, t) in areas.items():
    if (
        g.intersects(view)
        and (("building" in t and g.area > 45) or "leisure" in t or "landuse" in t)
        and not g.is_empty
    ):
        x, y = g.centroid.coords[0]
        name = t.get("name", "")
        d.text(
            coord(x, y), str(k)[-4:] + "\n" + name[:8], font=font, fill="black", anchor="mm", align="center"
        )
        if -520 < x < 380 and -330 < y < 550:
            print(
                k,
                round(x),
                round(y),
                str(round(g.area)),
                t.get("building:levels", "-"),
                t.get("height", "-"),
                name or t.get("sport", "") or t.get("landuse", ""),
            )
img.save("qa/plan.png")
