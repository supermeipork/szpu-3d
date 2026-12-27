"""Smaller details from the public SZPU photographs, kept in named editable collections."""

from sport import *
from sculpture import donghu_stone


def foliage(x, y, z, r, col, num=8):
    for i in range(num):
        t = rand.uniform(0, pi * 2)
        u = r * rand.uniform(0.18, 0.64)
        sphere(
            x + cos(t) * u,
            y + sin(t) * u,
            z + r * rand.uniform(0.19, 0.56),
            r * rand.uniform(0.36, 0.56),
            tinted(col, rand.uniform(0.86, 1.21)),
            1,
            0.81,
            6,
        )


def lake_detail(lake):
    group("东湖 · 岸线与植物")
    # Lake edge coping, quay walls and a stone monolith.
    for points in [list(lake.exterior.coords), list(lake.interiors[0].coords)]:
        for p, q in zip(points, points[1:]):
            line(p, q, 0.47, 0.67, 0.062, "d2c8b1")
    for p in [
        (-14.6, 95),
        (-13.2, 109),
        (-12, 128),
        (-9.19, 139),
        (-4.7, 152),
        (-13, 221),
        (15.5, 225),
        (21, 212),
        (33.2, 173.6),
        (39.6, 153.24),
        (46, 136.1),
        (54.2, 113.4),
        (61.9, 97.72),
        (60.18, 70.7),
        (30.25, 70.78),
    ]:
        tree(*p, rand.uniform(2.72, 4.18), 0.15, rand.uniform(6.6, 10.3))
    for x, y, a in [(65, 84, 0.43), (61.5, 92, 0.33), (37, 167, 0.15), (56, 109, 0.54), (-9, 87, 2.88)]:
        hedge((x, y), (x - 5.1 * sin(a), y + 5.1 * cos(a)), 0.22, 1.28, 0.62)
        for j in range(8):
            sphere(
                x - j * 0.65 * sin(a),
                y + j * 0.65 * cos(a),
                1.03,
                rand.uniform(0.22, 0.51),
                "ba4765",
                1,
                0.52,
                6,
            )
    for i in range(32):
        x = rand.uniform(-8.1, 50.6)
        y = rand.uniform(77.3, 102.81)
        if not lake.buffer(-1.6).contains(Point(x, y)) or x > -1 and y > 79:
            continue
        cylinder(x, y, 0.221, rand.uniform(0.16, 0.51), 0.025, "709454", 7)
    donghu_stone()
    group("东湖 · 岸线与植物")
    for p in [(3.7, 109), (11.2, 115), (5.28, 128), (-0.12, 117)]:
        foliage(*p, 0.15, 0.98, "619337")
    # Arched island bridge has a lattice and upright posts.
    for s in [-1, 1]:
        for j in range(21):
            x = -11.05 + j * 0.575
            y = 108.1 + j * 0.131 + s * 1.13
            z = 0.47 + 1.18 * sin(j * pi / 20)
            cylinder(x, y, z, 0.043, 0.81, W, 5)


def gate_detail():
    group("正德路 · 校门设施与花池")
    for s in [-1, 1]:
        # The railings and turnstiles are authored in entrygate.py.
        for x in (360.965,371.52):
            box(x, 5.5 + s * 7.954, 0.192, 3.41, 0.29, 0.026, L + "@paint")
            for j in [-1, 1]:
                line(
                    (x - s * 1.72, 5.5 + s * 7.954),
                    (x - s * 0.54, 5.5 + s * 7.954 + j * 0.64),
                    0.191,
                    0.28,
                    0.028,
                    L + ("@paint1" if j < 0 else "@paint2"),
                )
        for k in range(6):
            u = 357 + 2 * k
            foliage(u, 5.5 + s * 19, 0.29, 1.55, "446d2b")
        for j in range(9):
            v = rand.uniform(18, 25)
            u = rand.uniform(332, 353)
            foliage(u, 5.5 + s * v, 0.23, 1.8, "629135")
    for u in range(338, 321, -2):
        for y in [-5, 16]:
            cylinder(u, y, 0.13, 0.083, 0.18, L, 6)
    group("厚德楼 · 玻璃连廊及台阶")
    for u in [3.89, 7.65, 11.46, 15.3]:
        box(164.81, 3.2, u, 0.33, 32.17, 0.29, "a8c1c3")
    for j in range(4):
        u = -7.6 + j * 8.05
        box(164.86, u, 12.48, 0.52, 2.24, 3.86, W)
    for s in [-1, 1]:
        hedge((179, 4.74 + s * 9.4), (193, 4.74 + s * 9.4), 0.25, 1.01, 0.52)
        for j in range(3):
            foliage(182.8 + 4.3 * j, 4.74 + s * 9.4, 0.62, 0.88, "4e833d")
    for j in range(10):
        x = 128 + j * 5.2
        box(x, -24.2, 2.41, 0.16, 0.24, 20, "dce5de")
    for j in range(8):
        box(163.6 + j * 1.33, 4.33, 5.86, 0.11, 7.12, 0.12, L)
    # Entrance lanes taper into the roundabout.
    for j in range(4):
        box(185.4 + j * 3.12, 3, 0.188, 2.48, 0.112, 0.02, "efddc2")


def rixin_detail():
    group("日新楼 · 遮阳板与设备")
    for j in range(7):
        z = 4.6 + j * 3.67
        for i in range(17):
            y = -120 + i * 4.66
            if -101 < y < -80:
                continue
            box(36.41, y, z, 0.52, 1.12, 0.63, "e2e2d9")
            box(36.68, y, z + 0.068, 0.03, 0.69, 0.51, "8b9590")
            box(36.7, y, z + 0.3, 0.05, 0.68, 0.062, L)
    for x in [52, 57.3, 62.6, 68, 73.3, 78.6]:
        box(x, -55.28, 5.6, 0.16, 0.44, 22.91, L)
    for x, y in [(43.84, -115), (44.82, -119), (77, -61), (72.27, -59.68)]:
        palm(x, y, 9.1)
    for i in range(5):
        foliage(46.5, -120.3 - i * 2, 0.2, 1, "568831")
    for i in range(4):
        hedge((42, -115 - i * 1.44), (46.52, -115 - i * 1.44), 0.25, 0.58, 0.57)
    for i in range(12):
        box(87, -86 - i * 4.22, 0.199, 4.81, 0.13, 0.054, L)
    for i in range(5):
        ring(84, -90 - i * 8, 2.42, 0.17, 0.238, L)
        ring(84, -90 - i * 8, 2.74, 0.14, 0.238, L)
    group("图书馆 · 门廊")
    slab(rect(149.68, -161.51, 163.32, -148.95), 0.22, 1.0, "c9beb1:paving")
    box(156.53, -161.8, 0.32, 13.47, 0.61, 4.18, "2d4656:glass")
    for x in [150.49, 152.53, 154.61, 156.53, 158.51, 160.52, 162.56]:
        box(x, -161.4, 0.49, 0.15, 0.24, 4.06, L)
    for s in [-1, 1]:
        for j in range(4):
            foliage(156.3 + s * (10.85 + 3.5 * j), -148.18, 0.23, 1.52, "a84b68")
        hedge((156.3 + s * 11, -148.22), (156.3 + s * 26, -148.22), 0.15, 1.42, 0.7, "45602f")
    for i in range(12):
        box(144.2 + i * 2.28, -163.36, 4.63, 0.134, 1.07, 17.7, "9cbfc2")
    # A tiled stage and a shallow frieze at Dayun
    for i in range(8):
        box(205.26 + i * 3.5, -97, 1.24, 0.095, 61.22, 0.04, "a0a8a8")
    for j in range(18):
        y = -114.0 + j * 2.06
        h = 1.04 + 0.37 * sin(0.56 * j)
        box(236.37, y, 1.29, 0.3, 2.05, h, "8f887b")
        box(236.32, y, 1.25 + h, 0.41, 2.06, 0.17, "afa18c")
    for y in [-131, -63]:
        for j in range(28):
            sphere(205 + 3.59 * cos(j * 0.225), y + 3.59 * sin(j * 0.225), 1.34, 0.52, "ac364f", 1, 0.65, 6)


def track_detail():
    group("田径场 · 围网与照明")
    f = frame(-234.8, 394.1, radians(-9.4))
    for i in range(2):
        points = [f(48.84, -42 + 84 * j / 16, 1.98 + i * 1.12) for j in range(17)]
        rail(points, 0.061, "548d79", 5)
    for j in range(17):
        cylinder(*f(48.84, -42 + 84 * j / 16), 0.18, 0.071, 3.07, "366858", 6)
    for v in [-54, 54]:
        for u in [-2.87, -1.43, 0, 1.43, 2.87]:
            beam(f(u, v * 0.9678, 2.7), f(u, v, 0.33), 0.032, L)
    for x, y in [(-138, 373), (-116, 371), (-102, 362), (-148, 354)]:
        bench(x, y, -0.186)
    # Blue walking track paved around the sports park
    p = LineString(
        [
            (-170, 346),
            (-159, 332),
            (-153, 312),
            (-148, 305),
            (-138, 308),
            (-133, 315),
            (-115, 315),
            (-109, 302),
        ]
    )
    slab(p.buffer(1.93), 0.229, 0, "559abc")
    slab(p.buffer(2.36) - p.buffer(1.95), 0.231, 0, L)
    for i in range(8):
        x = -152 + 0.7 * i
        tree(x, 300 - i * 0.31, 2.22, 0.24, 4.21)


def additions(ag):
    lake_detail(ag["r14579386"])
    gate_detail()
    rixin_detail()
    track_detail()
