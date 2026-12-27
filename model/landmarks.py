"""Xili Lake landmarks. Local U axis runs out from Houde along Zhengde Road."""

from buildings import *
from garden import *
from sculpture import flame, tower, globe


def entrance():
    group("01 正门 · 校名墙与拱门")
    x = 354
    y = 5.5
    import entrygate
    entrygate.arch()
    plaque=5.661
    box(x + 1, plaque, 0.32, 1.29, 9.82, 3.247, "fffdf5")
    box(x + 1.65, plaque, 0.184, 1.57, 10.09, 0.518, L)
    hedge((x + 2, plaque - 4.998), (x + 2, plaque + 4.998), 0.64, 0.93, 0.45, "315b32")
    glyph("深圳职业技术大学", (x + 1.687, plaque, 2.691), 7.213, 0.807, pi / 2, "222a36")
    glyph("SHENZHEN POLYTECHNIC UNIVERSITY", (x + 1.676, plaque, 1.871), 7.259, 0.286, pi / 2, "192432", "sans", 0.023)
    for s in (-1, 1):
        for i in range(8):
            box(343.5 + i * 0.69, y + s * 8.5, 0.202, 0.34, 6.22, 0.035, L + "@paint")
    group("02 正德路 · 校训石")
    # Formal palm allée
    mid = rect(231, 1.5, 322, 9.5).buffer(1.6)
    slab(mid, 0.12, 0.23, L)
    slab(mid.buffer(-0.33), 0.35, 0.08, "789547:grass")
    for i in range(13):
        for s in [1, -1]:
            palm(234 + i * 7.04, y + s * 3.65, rand.uniform(10.39, 11.89), 0.36)
            if i % 3 == 0:
                lamp(236 + i * 7, y + s * 5.0, 6.9, 0.3, True)
        if i < 12:
            v = 234 + i * 7.04
            hedge((v, y - 2.1), (v + 2.55, y), 0.43, 0.59, 0.68)
            hedge((v, y + 2.1), (v + 2.55, y), 0.43, 0.59, 0.68)
            sphere(v + 2.56, y, 1.53, 0.73, "407634", 1, 1.34, 8)
    for s in [1, -1]:
        for i in range(15):
            u = 232 + 7 * i
            tree(u, y + s * 14.15, rand.uniform(4.48, 5.93), 0.24, rand.uniform(11.6, 13.37))
        for i in range(11):
            box(235 + i * 9, y + s * 9.09, 0.201, 3.9, 0.126, 0.02, W)
        hedge((318, y + s * 1.35), (321, y + s * 1.35), 0.46, 1, 0.77)
    # Irregular weathered slab. A plane is polished flat at the two engraved columns.
    border = [
        (-1.13, 0.36),
        (-1.05, 1.44),
        (-0.91, 2.39),
        (-0.86, 2.73),
        (-0.61, 2.96),
        (-0.21, 3.07),
        (0.17, 3.32),
        (0.47, 3.41),
        (0.71, 3.21),
        (0.86, 2.96),
        (0.99, 2.25),
        (0.94, 1.28),
        (1.035, 0.35),
    ]
    outline = [(320.74, y + v, h) for v, h in border]
    rng = random.Random(681)
    n = len(outline)
    for u in [0.48, -0.23, -0.74]:
        ring1 = [
            (
                320 + u + rng.uniform(-0.09, 0.09),
                y + v * (1.09 if u > 0 else 0.95),
                max(0.28, h + rng.uniform(-0.18, 0.11)),
            )
            for v, h in border
        ]
        outline.extend(ring1)
    fs = []
    for i in range(3):
        for k in range(n):
            b = i * n + k
            m = i * n + (k + 1) % n
            fs.extend([(b, m, m + n), (b, m + n, b + n)])
    emit(outline, fs, "be9457:granite")
    emit(outline[:n], [tuple(range(n - 1, -1, -1))], "e2bd82:granite")
    emit(outline[-n:], [tuple(range(n))], "a68654:granite")
    for i, t in enumerate("德業並進自強不息"):
        glyph(
            t,
            (320.752, 5.82 - (i // 4) * 0.64, 2.58 - 0.48 * (i % 4)),
            0.32,
            0.35,
            pi / 2,
            "a02d1b",
            "stone",
            0.015,
        )
    pool(208.7, 5.45, 6.12)
    state = rand.getstate()
    globe()
    rand.setstate(state)
    group("02 正德路 · 厚德楼前")
    for j in range(4):
        car(188 + j * 5.3, 17, pi / 2)
    for i in range(6):
        box(185.35 + i * 5.3, 17, 0.24, 0.12, 6.11, 0.017, "f8eee0")
    for i in range(13):
        box(211, 25.5 + i * 2.4, 0.184, 3.99, 0.085, 0.036, W)
    for i in range(2):
        y = -8 + i * 25.7
        hedge((184.43, y), (197.1, y), 0.18, 1.12, 0.78, "55783a")
    for y in [-8.36, 14.5]:
        for u in [176.7, 179.62, 182.65]:
            tree(u, y, 1.1, 0.23, 1.8, "shrub")
    for i in range(5):
        tree(127 + i * 5.7, -34, 2.02, 0.2, 4.91)
    for j in range(7):
        x = 111 + j * 12
        for y in [-50.7, -144.8]:
            tree(x, y, 2.83, 0.24, 6.2) if j in [0, 1, 5, 6] else lamp(x, y, 3.79)
    for y in [-58.2, -134.45]:
        for i in range(13):
            u = 112.3 + i * 6.9
            sphere(u, y, 0.73, 0.74, "548439", 1, 0.81, 8)
    for j in range(6):
        y = 32 + j * 4.21
        box(167, y, 0.27, 2.28, 3.96, 0.09, P)

    car(198, -10, -0.17, "eceeea", True)
    car(266, -3.4, 0, "3d5669")


def houde():
    group("03 厚德楼 · 南北翼与内庭")
    # Central passage, open court and slanted outer wing
    south = Polygon(
        [(118.3, -23.8), (188.3, -24), (179.6, -18.6), (164.4, -13.7), (131, -10.7), (118.3, -10.6)]
    )
    north = rect(118.4, 18.2, 175.1, 31.1)
    building(south, 6, 3.98, "band", detail=2, tone="387277")
    building(north, 6, 3.98, "band", detail=2, tone="397374")
    building(rect(125.6, -10.6, 130, 18.2), 6, 3.98, "class", L, detail=1)
    building(rect(118.1, 1, 126, 8.3), 7, 3.86, "class", W, detail=1)
    box(158.3, 3.0, 0.15, 12.3, 32.9, 15.59, "205058:glass")
    for i in range(16):
        box(164.51, -12 + i * 2, 0.2, 0.11, 0.075, 15.63, "748e91")
    for i in range(1, 5):
        box(164.51, 3.0, i * 3.81, 0.12, 32.7, 0.085, "a2babb")
    for s in [-1, 1]:
        building(
            rect(152, -13.8 if s == -1 else 9, 164.4, -2.8 if s == -1 else 19),
            4,
            3.9,
            "band",
            detail=1,
            tone="2e686a",
        )
    building(rect(151.8, -13.9, 164.5, 19.55), 2, 4, "band", base=15.74, detail=2, tone="2b6e65")
    building(rect(152, -0.2, 159, 7.9), 1, 4.3, "blank", base=23.73)
    for j in range(10):
        cylinder(164.98, -10.43 + 3.22 * j, 20.9, 0.35, 6.72, W, 10)
    for j in range(10):
        cylinder(151.64, -10.43 + 3.22 * j, 23.7, 0.31, 3.86, W, 10)
    box(158.52, 3.54, 27.54, 18.6, 36.47, 0.62, "d5d9d8:metal")
    for j in range(24):
        box(157.5, -12.7 + 1.39 * j, 28.17, 12, 0.08, 0.04, C)
    for j in range(7):
        box(142 + j * 5.42, -24.7, 20.02, 0.34, 2.4, 4.61, L)
        box(142 + j * 5.42, -24, 24.63, 0.34, 3.79, 0.35, L)
    # Southern rotunda
    cylinder(163.4, -31, 0.18, 10.8, 0.25, "ab6954", 32)
    cylinder(163.4, -30.62, 4.5, 9.37, 11.55, W, 48)
    for j in range(3):
        cylinder(163.4, -30.62, 5.48 + 3.76 * j, 9.45, 2.21, "477c87:glass", 48)
        cylinder(163.4, -30.62, 5.17 + 3.76 * j, 9.61, 0.18, T, 48)
    for j in range(12):
        a = pi * j / 11
        cylinder(163.4 + cos(a) * 9.06, -30.62 - sin(a) * 9.06, 0.36, 0.28, 4.25, W, 10)
    for j in [-1, 1]:
        box(163.4 + j * 5.7, -30.62, 16, 1, 11.7, 0.57, W)
    # Link the south wing to the circular hall and support its rooftop screen.
    box(146.73, -26.52, 4.48, 21.52, 5.45, 11.57, W)
    for j in range(3):
        box(146.73, -29.32, 5.49 + 3.76 * j, 21.1, 0.21, 2.21, "477c87:glass")
        for i in range(10):
            box(136.66 + i * 2.2, -29.51, 5.42 + 3.76 * j, 0.061, 0.14, 2.32, C)
    for i in range(34):
        a = i * pi / 33
        x = 163.4 + cos(a) * 9.46
        y = -30.62 - sin(a) * 9.46
        cylinder(x, y, 4.54, 0.047, 11.27, "a9c0c3", 6)
    for j in range(7):
        x = 163.4 - 6 + 2 * j
        length = 2 * sqrt(7.9**2 - (x - 163.4) ** 2)
        box(x, -30.62, 16.41, 0.28, length, 0.37, W)
    ring(163.4, -30.62, 8.35, 0.42, 16.03, W, 0.46)
    for j in range(4):
        cylinder(139.2 + j * 4.32, -28.8, 0.24, 0.31, 4.29, W, 10)
    # Curved entrance portal
    for j in range(24):
        a, b = j / 24, (j + 1) / 24
        p, q = [(172.7 + 2.2 * sin(t * pi), -6.26 + 21.7 * t) for t in (a, b)]
        line(p, q, 8.48, 0.7, 3.83, W)
        line(p, q, 8.16, 0.73, 0.31, B)
        if j < 7 or j >= 17:
            line(p, q, 0.38, 0.69, 7.8, W)
        if j in (2, 5, 8, 11, 14, 17, 20):
            line(p, q, 9.55, 0.745, 0.93, K)
    glyph("厚德楼", (175.44, 4.57, 11.67), 3.26, 0.79, pi / 2, K)
    cantilever(169.8, 4.4, 10, 6.92, 5.61)
    for i in range(7):
        box(176.3 + i * 0.46, 4.8, 0.18, 0.53, 19, 0.85 - 0.11 * i, "d7cfc4")
    group("04 厚德楼 · 钟塔")
    x, y = 175.1, 23.2
    box(x, y, 0.15, 8.1, 8.32, 42.7, W)
    for j in range(16):
        box(x + 4.15, y + 1.05, 0.23 + j * 2.29, 0.19, 6.3, 2.26, "206370:glass")
        box(x + 4.38, y + 1.09, 0.17 + j * 2.29, 0.91, 6.81, 0.19, W)
        if j % 2 == 0:
            box(x, y, j * 2.29 + 0.18, 8.16, 8.38, 0.16, T)
    for j in range(4):
        box(x + 4.27, y - 1.51 + 1.66 * j, 0, 0.06, 0.046, 36.7, "7f9296")
    for j in range(4):
        a = j * pi / 2
        f = frame(x, y, a)
        box(*f(0, -4.21), 38.26, 3.76, 0.22, 3.83, "faf6ed", a)
        for i in range(12):
            t = i * pi / 6
            beam(
                f(sin(t) * 1.19, -4.39, 40.21 + cos(t) * 1.19),
                f(sin(t) * 1.64, -4.39, 40.21 + cos(t) * 1.64),
                0.102 if i % 3 == 0 else 0.068,
                K,
                6,
            )
        for i, ll in [(10, 0.95), (2, 1.32)]:
            beam(
                f(0, -4.44, 40.21),
                f(sin(i * pi / 6) * ll, -4.44, 40.21 + cos(i * pi / 6) * ll),
                0.074,
                "1b2730",
            )
    cylinder(x - 1, y + 1, 42.82, 0.062, 5.7, "808889:metal", 6, 0.02)
    for j in range(6):
        u = 19.45 + j * 1.12
        cylinder(181.7, u, 0.27, 0.061, 12.7, "b4c3c7:metal", 8)
        box(
            181.7,
            u + 0.19,
            9.65,
            0.07,
            0.43,
            2.92,
            ["366abb", "51a288", "75b43f", "f4d15b", "e79349", "b22b31"][j],
        )
    tower()


def rixin():
    group("05 日新楼 · 蓝白教学楼")
    # Wings aligned to mapped returns; the main facade faces Dayun Square
    hull = unary_union(
        [rect(24, -139, 36, -36), rect(35, -55, 86, -36), rect(-29, -140, 34, -122), rect(-16, -100, 29, -79)]
    )
    building(hull, 8, 3.67, "class", detail=2, tone="465c69")
    for x, y, w, d in [(29, -131.1, 16, 18.75), (83, -46.1, 7.75, 18.7), (30, -43.9, 13, 16)]:
        building(rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2), 8, 3.82, "blue", "298bb7", detail=1)
        for s in [-1, 1]:
            box(x + w / 2, y + s * (d * 0.5 - 0.19), 30.59, 0.44, 0.4, 2.47, B)
            box(x, y + s * (d * 0.5 - 0.19), 32.84, w, 0.42, 0.34, B)
        box(x + w / 2, y, 32.84, 0.42, d, 0.34, B)
    building(rect(33, -101, 38.4, -80), 8, 3.81, "band", detail=2, tone="4d6574")
    glyph("日新楼", (38.87, -90.6, 29.69), 4.27, 1.01, pi / 2)
    for j in range(4):
        box(31, -100.8 + 6.82 * j, 30.53, 14.8, 0.39, 1.79, C)
    for j in range(3):
        box(24.4 + j * 6.95, -90.48, 32.27, 0.45, 21, 0.39, L)
    for j in range(10):
        box(43.6 + j * 3.44, -45, 29.95, 3.36, 10.8, 0.13, "29445c:glass")
        for k in range(4):
            box(43.6 + j * 3.44, -48.8 + k * 2.55, 30.09, 3.29, 0.06, 0.04, C)
    # Arc with undercroft, loggia and the two rows of the school motto
    chain = [(49, -116), (49, -102), (49, -91)]
    chain.extend([(73 - 24 * cos(v), -91 + 24 * sin(v)) for v in np.linspace(0.035, pi / 2, 36)])
    chain.extend([(79, -67), (84, -67)])
    path = LineString(chain)
    roof = Polygon([(36.16, -116), *chain, (84, -55.15), (36.16, -55.15)])
    slab(roof, 11.85, 0.27, "728c98:glass")
    for j in range(24):
        seg = roof.intersection(LineString([(36, -114 + j * 2.45), (84, -114 + j * 2.45)]))
        if seg.geom_type == "LineString" and seg.length > 0.01:
            line(seg.coords[0], seg.coords[-1], 12.15, 0.06, 0.07, L)
    for j in range(20):
        seg = roof.intersection(LineString([(37 + j * 2.42, -116), (37 + j * 2.42, -55)]))
        if seg.geom_type == "LineString" and seg.length > 0.01:
            line(seg.coords[0], seg.coords[-1], 12.14, 0.07, 0.09, L)
    for dist in np.linspace(0, path.length, 15):
        p = path.interpolate(dist)
        cylinder(p.x, p.y, 0.19, 0.36, 4.39, W, 10)
    for j in range(24):
        p, q = [path.interpolate((j + v) / 24, normalized=True).coords[0] for v in [0, 1]]
        x, y = (p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5
        a = atan2(q[1] - p[1], q[0] - p[0])
        f = frame(x, y, a)
        line(p, q, 4.35, 0.61, 8, W)
        if j % 2 == 0:
            for h in [5.37, 9.07]:
                line(f(-1, -0.34), f(1, -0.34), h, 0.12, 1.63, "263841:glass")
        else:
            for h, t in [(6.33, " 明日深职大以我为荣 "), (10, " 今日我以深职大为荣 ")]:
                if j // 2 < len(t) and t[j // 2].strip():
                    glyph(t[j // 2], f(0, -0.376, h), 2.08, 2.06, a, "cd2232", depth=0.019)
    flame()
    for i in range(5):
        ring(84, -90 - i * 8, 2.1, 0.27, 0.22, W)
        palm(84, -90 - i * 8, 9.72)


def square():
    group("07 大运广场 · 舞台")
    box(224, -97, 0.1, 34, 81, 1.12, "cfcac1")
    for i in range(6):
        box(203 + i * 0.79, -97, 0.14, 0.82, 62, 0.18 + i * 0.18, "d7d4ce")
    box(237, -97, 1.21, 1.1, 39, 5.48, "b8ab9b")

    # Four arched trusses spanning the lawn, fabric canopy
    def arch(t, v, s=0):
        return 206 + v, -97 + 42.45 * t, 1.1 + ((21.53 - s) * (1 - t * t)) * (1 - 0.00023 * v * v)

    for i in range(36):
        a, b = i / 18 - 1, (i + 1) / 18 - 1
        for v in [0, 10.3, 20.6, 30.9]:
            for s in [0, 2.68]:
                beam(arch(a, v, s), arch(b, v, s), 0.206, W, 8)
            beam(arch(a, v, 2.68 * (i % 2)), arch(b, v, 2.68 * ((i + 1) % 2)), 0.095, L, 6)
            if i % 2 == 0:
                beam(arch(a, v), arch(a, v, 2.68), 0.117, W)
        if i % 2 == 0:
            beam(arch(a, 0), arch(a, 30.9), 0.12, L)
        for v in [0, 10.3, 20.6]:
            quad(arch(a, v), arch(a, v + 10.3), arch(b, v + 10.3), arch(b, v), "f5f3e8")
    for s in (-1, 1):
        x = 205
        y = -97 + s * 34
        cylinder(x, y, 0.24, 4.7, 0.67, W, 20)
        cylinder(x, y, 0.89, 4.4, 0.3, "648a42", 20)
        hedge((118, -97 + s * 45), (164, -97 + s * 45), 0.19, 0.95)
        for j in range(7):
            bench(114 + j * 11.21, -97 + s * 44.15, pi if s < 0 else 0)
    for x in [116, 195]:
        for y in [-147, -48]:
            floodlight(x, y, 18)
    group("08 西丽湖园区图书馆")
    building(rect(115, -195.7, 199, -176), 6, 3.87, "band", detail=2, tone="326f75")
    building(rect(136, -177, 177, -166), 5, 4.21, "blank")
    building(rect(143, -167, 170, -163.8), 5, 4.34, "turquoise", detail=2)
    for x in [139.5, 173.5]:
        box(x, -165, 0.12, 7.01, 7, 23.55, W)
        for j in range(1, 6):
            box(x, -165, 3.9 * j, 7.16, 7.23, 0.17, T)
    for s in [-1, 1]:
        x = 156.5 + s * 19
        box(x, -160, 0.23, 24, 16, 4.38, W)
        box(x, -151.94, 0.7, 21.2, 0.19, 3.92, "345c68:glass")
        for j in range(7):
            box(x - 10.5 + j * 3.48, -151.4, 0.65, 0.51, 1.38, 4.47, L)
        box(x, -159.1, 4.57, 24, 16.93, 0.78, W)
    box(156.5, -158, 4.26, 14.2, 17.83, 1.12, L)
    glyph("图书馆", (156.5, -148.98, 4.91), 3.52, 0.66, pi)
    for j in range(6):
        box(156.5, -145.87 - j * 0.62, 0.17, 13.52, 0.7, 0.13 + 0.16 * j, "ae715d")


def floodlight(x, y, h=22):
    cylinder(x, y, 0.18, 0.37, h, "bec3c2:metal", 9, 0.16)
    for i in range(4):
        for j in range(3):
            box(x, y + i * 0.66 - 0.99, h + j * 0.54, 0.37, 0.59, 0.48, "c1ccd4:light")
