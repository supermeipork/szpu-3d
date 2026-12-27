"""Secondary Xili campus overviews, with their own local origins."""

from campus import *


def pitched(x, y, w, d, z, h=3.9, a=0, col="a0474a"):
    f = frame(x, y, a)
    if d > w:
        return pitched(x, y, d, w, z, h, a + pi / 2, col)
    pts = [f(u, v, z) for u, v in [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]]
    add = min(0.39 * d, 0.32 * w)
    pts.extend([f(add - w / 2, 0, z + h), f(w / 2 - add, 0, z + h)])
    emit(pts, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], col)
    for i, j in [(0, 4), (1, 5), (2, 5), (3, 4), (4, 5)]:
        beam(pts[i], pts[j], 0.136, "c57a68")
    box(x, y, z - 0.28, w, d, 0.29, "e4d6bc", a)


def brick(g, n=5, dorm=False):
    wall = "c68063" if not dorm else "bc806d"
    building(g, n, 3.88, "hostel" if dorm else "simple", wall, detail=1, tone="4f6977")
    for p, q, d, a, f in edges(g):
        if d < 7:
            continue
        for j in [1, n - 1, n]:
            line(p, q, j * 3.88 - 0.22, 0.66, 0.47 if j == n else 0.29, "f9ebcc")
        for u in np.linspace(0.35, d - 0.35, max(2, round(d / 8.2) + 1)):
            box(*f(u, -0.22), 0.13, 0.39, 0.62, n * 3.88, "f3e2cd", a)


def west(ag):
    group("留仙洞 · 溪湖与主入口")
    lake = ag["203275467"]
    slab(lake, 0.225, 0, "408375:water")
    slab(lake.buffer(1.12).difference(lake), 0.19, 0.53, "c7c4b7")
    slab(rect(-13.4, -306, 36.3, -88), 0.32, 0, "ddd1bc:paving")
    for i in range(8):
        u = -7.8 + i * 5.1
        box(u, -257, 0.25, 0.097, 54, 0.15, "ab907d")
    for s in [-1, 1]:
        u = 11.1 + s * 21.7
        box(u, -264, 0.35, 0.59, 60, 0.61, "f4ebd8")
        for i in range(9):
            cylinder(u, -289 + i * 6.5, 0.38, 0.32, 1.28, "f7eedc", 8)
            sphere(u, -289 + i * 6.5, 1.76, 0.33, "e9e5cc:light")
        for j in range(10):
            palm(11 + s * 16, -225 + j * 10, 9.59, 0.31)
            if j < 9:
                hedge((11 + s * 12, -224 + j * 10), (11 + s * 12, -217 + j * 10), 0.33, 1.09, 0.68)
    box(11, -271.4, 0.32, 7.61, 36.51, 0.44, "345d66:water")
    box(11, -248.2, 0.36, 26.2, 3.18, 3.43, "f8f4ed")
    glyph("深圳职业技术大学", (11, -249.86, 2.61), 21, 1.57, 0, "182439")
    glyph("SHENZHEN POLYTECHNIC UNIVERSITY", (11, -249.86, 1.28), 19, 0.49, 0, K, "sans")
    for j in range(10):
        box(11, -234 + j * 0.72, 0.29, 28, 0.73, 0.26 + j * 0.13, P)
    for x, y in [(-24, -229), (48, -231), (107, -223), (164, -223)]:
        for j in range(3):
            palm(x + 6 * j, y, 8.6)
    group("留仙洞 · 德业楼与学思楼")
    for k, cx, s in [("309548190", -64, -1), ("1123091649", 81, 1)]:
        g = ag[k]
        brick(g)
        for y in [-207 if s < 0 else -204, -152 if s < 0 else -149]:
            x = -92 if s < 0 else 110
            pitched(x, y, 110, 21.6, 19.98, 4.58, 0.021)
            for delta in [-40, 40]:
                pitched(x + delta, y, 16.67, 22.16, 20.08, 4.89, 0.02, "b35c5a")
                box(x + delta, y, 18, 15.45, 22.1, 2.33, "dfaa91")
                for t in [-1, 1]:
                    box(x + delta, y + 10.78 * t, 18.2, 15.8, 0.63, 0.49, W)
        pitched(cx, -179, 19, 71, 20.02, 3.2, 0.014)
        for j in range(4):
            y = -188 + j * 5.69
            cylinder(cx - s * 11.41, y, 0.22, 0.59, 19.8, "ffebcf", 10)
        box(cx - s * 11, -179, 19.42, 4.54, 20.6, 0.7, "eddec6")
    group("留仙洞 · 图书馆")
    lib = ag["r15018581"]
    brick(lib, 6)
    slab(lib.buffer(0.8), 23.68, 0.36, "e9d1b7", "914448")
    slab(lib.buffer(0.62).difference(lib.buffer(-3)), 24.11, 0.38, "b75f50")
    box(6, -82, 3.98, 23.51, 10.97, 19.8, "bc8062")
    for i in range(3):
        x = -0.43 + i * 6.39
        box(x, -87.59, 5.94, 5.8, 0.3, 16.47, "254e72:glass")
        for j in range(13):
            box(x, -87.89, 6.31 + j * 1.25, 5.85, 0.14, 0.053, "95abb6")
    for x in [-3.6, 2.8, 9.2, 15.6]:
        box(x, -87.94, 0, 1.22, 1.49, 23.63, "f4e8d3")
    for j in range(3):
        box(6, -87.21, 23.46 + j * 0.36, 26.84 + j * 0.52, 3.02, 0.38, "f3e6d5")
    box(6, -87.4, 4.36, 24.45, 3.52, 1.41, "f3e9d6")
    glyph("图书馆", (6, -89.26, 5.19), 3.82, 0.79, 0, K)
    pitched(6, -82, 26, 17, 24.53, 5.53)
    box(6, -12.7, 2.92, 13.77, 5.16, 20.52, "245477:glass")
    for j in range(16):
        box(6, -9.99, 3.33 + j * 1.27, 13.91, 0.15, 0.081, "b7c4cb")
    for i in range(9):
        box(6, -89.7 - i * 0.52, 0.19, 23.01, 0.56, 1.47 - 0.15 * i, P)
    group("留仙洞 · 运动场")
    athletics(4.5, 101, 0.02, False)
    for j in range(11):
        box(-44 - j * 1.05, 101, 0.15, 1.08, 98, 0.43 + j * 0.39, "ba6f56")
    box(-56, 101, 5.71, 24.88, 101, 0.66, L)
    for y in range(54, 151, 14):
        cylinder(-65, y, 0, 0.47, 5.81, W)
    for k, g in ag.items():
        t = geo.areas[k][1]
        name = t.get("name", "")
        if t.get("leisure") == "pitch" and t.get("sport") in ["basketball", "tennis"] and g.area < 640:
            court(g.centroid.x, g.centroid.y, 0, t["sport"])
        if "building" not in t or k in ["309548190", "1123091649", "r15018581", "1434803119"]:
            continue
        x, y = g.centroid.coords[0]
        if "锦园" in name:
            group("留仙洞 · 锦园")
            h = 18 if name[-3:-2] == "G" else (3 if "餐厅" in name else 7)
            brick(g, h, True)
            if h < 10:
                pitched(
                    x,
                    y,
                    g.bounds[2] - g.bounds[0] + 0.91,
                    g.bounds[3] - g.bounds[1] + 0.6,
                    h * 3.88 + 0.62,
                    3.6,
                )
        elif name == "音乐厅":
            group("留仙洞 · 音乐厅")
            cylinder(x, y, 0.2, 27.6, 20.6, "b5745b", 48)
            for i in range(32):
                a = i * pi / 16
                f = frame(x, y, a)
                box(*f(0, -27.62), 4, 3.12, 0.53, 14.65, "355670:glass", a)
                box(*f(2.15, -27.69), 1.41, 0.42, 0.71, 18.83, "f7e2c5", a)
            for h in [4, 18.65, 20.7]:
                cylinder(x, y, h, 28.13, 0.57, "efdebf", 48)
            cylinder(x, y, 21.29, 27.82, 4.21, "994745", 48, 16.06)
            cylinder(x, y, 25.5, 16.3, 0.4, L, 32)
        elif "知行园" in name or "德楼" in name or "体育馆" in name:
            group("留仙洞 · " + name)
            brick(g, 5)
            slab((g.buffer(0.46) - g.buffer(-4)), 19.86, 0.69, "a6524d")
            if k == "309548194":
                for yy in [-190, -149]:
                    pitched(-224, yy, 73, 20, 20.47)
            if name == "体育馆":
                barrel(x, y, 47.3, 63, 20.2, 7.31, pi / 2)
        else:
            building(g, 2, 3.81, "simple", L, detail=0)
    return [rect(-28, -306, 48, -85), rect(-88, 3, 63, 202), lake]


def north(ag):
    group("官龙山 · 崇德楼")
    for k, g in ag.items():
        t = geo.areas[k][1]
        name = t.get("name", "")
        if "building" not in t or g.centroid.x < -225:
            continue
        x, y = g.centroid.coords[0]
        if "崇德" in name:
            building(g, 4, 4.04, "band", detail=1, tone="337082")
            for p, q, d, a, f in edges(g):
                if d < 14:
                    continue
                for i in np.linspace(0, d, round(d / 7) + 1):
                    box(*f(i, -0.17), 0.1, 0.66, 0.94, 19.2, L, a)
                box(*f(d / 2, 0), 18.71, d, 1.76, 0.65, W, a)
                for j in [1.1, 5.17, 9.17, 13.26]:
                    line(p, q, j, 0.51, 0.81, "b77261")
            if name == "崇德楼A座":
                box(27, -88, 0, 7.84, 1.9, 17.9, "b7755f", 0.043)
                glyph("崇德楼", (27, -89.12, 16.79), 5.06, 1.14, 0.043)
        elif name == "报告厅":
            cylinder(x, y, 0.14, 15, 13.32, "b7755e", 48)
            for i in range(32):
                a = pi * i / 16
                box(x + 15 * cos(a), y + 15 * sin(a), 3, 0.25, 1.16, 8.1, W, a)
            cylinder(x, y, 13.4, 15.68, 1.25, L, 48, 14.88)
        elif k == "1123091669":
            slab(g, 0.19, 0, "d4c5b3:paving")
        elif name == "瀚园E栋":
            group("官龙山 · 瀚园 E 栋")
            building(g, 4, 3.81, "band", "af6e5e", detail=1)
            a = rect(-89, -87, -46, -66)
            building(a, 21, 3.42, "band", W, base=15.3, detail=1)
            for z in range(21):
                box(
                    -46.07,
                    -78,
                    15.81 + z * 3.42,
                    0.46,
                    12.02,
                    2.32,
                    "475562:glass" if z < 15 or z > 19 else "bd7760",
                )
            for j in range(9):
                box(-88 + j * 5.14, -87.48, 15.29, 0.49, 0.91, 72.07, L)
        elif "瀚园" in name:
            group("官龙山 · 瀚园")
            h = 4 if "餐厅" in name else 16 if "D" in name or "C" in name else 7
            building(g, h, 3.51, "dorm", W, detail=1)
            for p, q, d, a, f in edges(g):
                if d > 18:
                    box(*f(2.61, -0.44), 0.14, 4.17, 0.92, h * 3.51 + 0.61, "b46e60", a)
        else:
            building(g, 3, 3.8, "simple", W, detail=0)
    group("官龙山 · 入口广场")
    for j in range(4):
        cylinder(92, -143 + j * 6.8, 0.14, 0.64, 6.43, L)
    box(92, -133, 6.51, 6.37, 26, 0.51, C)
    box(95.7, -133, 0.12, 1.1, 11.77, 2.34, W)
    glyph("深圳职业技术大学", (96.34, -133, 1.42), 10, 0.93, pi / 2)
    slab(rect(71, -149, 112, -113), 0.21, 0, "cac1b4:paving")
    for i in range(7):
        palm(84, -108 + i * 6.9, 10.8)
    return [rect(-32, -173, 114, -66)]


def other(key):
    area, ag, local = area_map("留仙洞", (-1390, -390)) if key == "west" else area_map("官龙山", (-720, 539))
    terrain = earth(area, key)
    othergeo = context(area, local)
    road, side = roads(area, local)
    extra = west(ag) if key == "west" else north(ag)
    flush()
    group("校园与山林")
    buildings = [g for k, g in ag.items() if "building" in geo.areas[k][1] or "leisure" in geo.areas[k][1]]
    planting = (
        area.buffer(-2).difference(unary_union([*extra, *buildings, road.buffer(2.4), side])).buffer(-1.35)
    )
    if key == "west":
        thick = unary_union([rect(-670, 14, 595, 540), rect(-606, -196, -349, 145)])
    else:
        thick = rect(-770, -405, -110, 594)
    scatter(planting.intersection(thick), 12.86, "forest", 0.17, 0.95)
    scatter(planting.difference(thick), 9.14, "tree", 0.17, 0.79)
    fringe = (
        area.buffer(203).difference(area.buffer(7)).difference(unary_union(othergeo + [road.buffer(3), side]))
    )
    scatter(fringe, 15.13, "forest", 0.1)
    return area, ag, road, side
