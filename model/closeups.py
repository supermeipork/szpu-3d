"""Landmarks seen at walking height. Dimensions estimated in metres from the public gallery."""

from sport import *


def gate_fittings():
    # Canopies, folded parasol, barrier islands and the rising armatures.
    import entrygate
    entrygate.fittings()
    group("01 正门 · 不锈钢板与灯具")
    for s in (-1,1):
        # Along the outside edges the carriageway narrows to the two drive-through lanes.
        for u in range(10):
            x = 365.35 + u
            v = s * (10.22 + 0.39 * u)
            line((x, 5.5 + v), (x + 1, 5.5 + v + 0.39 * s), 0.196, 0.167, 0.019, L + "@paint")
    # Yellow keep-clear grid and broken white perimeter.
    zone = rect(367, -0.44, 380, 11.44)
    for t in range(-14, 16, 3):
        for sign in (-1, 1):
            seg = LineString([(365, 5.5 + t - 8 * sign), (382, 5.5 + t + 9 * sign)]).intersection(zone)
            if seg.length > 0.11:
                layer = 1 if sign < 0 else 2
                line(seg.coords[0], seg.coords[-1], 0.16, 0.147, 0.022, f"edc875@paint{layer}")
    for i, (p, q, d, a, f) in enumerate(edges(zone)):
        line(p, q, 0.174, 0.213, 0.017, f"ebc986@paint{3 + i % 2}")
    for i in range(36):
        v = 0.876 + i * 0.2735
        sphere(356.17, v, 1.13 + 0.046 * cos(i), 0.215, ["356526", "33612c", "488738"][i % 3], 1.24, 0.85, 7)
        if i % 3 != 2:
            sphere(356.14, v, 1.32, 0.097, "a5446b", 1.5, 0.58, 6)
    for s in [-1, 1]:
        v = 5.5 + s * 4.72
        for j in range(15):
            x = 315 + 0.43 * j
            sphere(x, v - s * 1.97, 0.99, 0.34, "669032", 1, 0.84, 6)
        # The paired armature of Zhengde Road's ceremonial lights.
        for i in range(5):
            x = 236 + i * 21.0
            for yy in [-1, 1]:
                beam((x, v, 5.5), (x, v + yy * 0.96, 6.96), 0.093, L)
                beam((x, v + yy * 0.96, 6.96), (x, v + yy * 1.55, 6.96), 0.071, L)
                box(x, v + yy * 0.68, 3.19, 0.055, 0.93, 1.89, "6d458e")
                for j in range(3):
                    for normal in [-1, 1]:
                        box(x + 0.035 * normal, v + yy * 0.68, 4.19 + j * 0.16, 0.023, 0.54, 0.046, "cbc1df")
                for j in range(2):
                    box(x, v + yy * 0.68, 3.15 + j * 1.91, 0.09, 1.34, 0.05, L)
                for j in range(2):
                    box(x, v + yy * 0.68, 3.51 + j * 1.13, 0.061, 0.11, 0.13, "c4a2de")
    for j in range(11):
        x = 235 + j * 7.04
        for v in [-1, 1]:
            line((x + 2.79, 5.5), (x + 5.07, 5.5 + v * 1.92), 0.45, 0.61, 0.73, "40712a")


def facades():
    group("日新楼 · 中央拱窗")
    for j in (0, 1):
        x = 38.95 + j * 0.06
        for i in range(15):
            t = i * pi / 15
            t2 = (i + 1) * pi / 15
            p = (x, -90.6 + 4.9 * cos(t), 25.41 + 2.6 * sin(t))
            q = (x, -90.6 + 4.9 * cos(t2), 25.41 + 2.6 * sin(t2))
            beam(p, q, 0.235, "32687a", 7)
            if not j:
                quad(p, q, (x, q[1], 24.6), (x, p[1], 24.6), "396176:glass")
    for i in [-1, 1]:
        box(38.93, -90.6 + 4.84 * i, 12.3, 0.47, 0.61, 13.14, W)
    for j in range(4):
        box(39, -90.6, 12.61 + 3.67 * j, 0.33, 10.21, 0.32, W)
    for j in range(5):
        box(39.12, -90.6 - 4.15 + 2.08 * j, 12.69, 0.17, 0.105, 13.1, "afbdbe")
    # Strong blue returns and thin white string courses frame the two ends.
    for x, y, w, d in [(29, -131.1, 16, 18.75), (83, -46.1, 7.75, 18.7), (30, -43.9, 13, 16)]:
        for i in range(1, 9):
            box(x + w * 0.5 + 0.31, y, i * 3.82 - 0.54, 0.15, d + 0.17, 0.17, "f4f4f0")
            box(x, y - d * 0.5 - 0.31, i * 3.82 - 0.54, w + 0.15, 0.14, 0.17, "f4f4f0")
        for i in range(4):
            u = x + 1 + 1.04 * i
            cylinder(u, y, 30.86, 0.046, 2.71 + 1.77 * sin(i), C, 6)
            box(u, y, 32.65, 0.157, 0.17, 0.92, D)
    group("厚德楼 · 内院与钟塔窗格")
    # Broad white band of square openings over the covered entry.
    box(165.01, 3.26, 15.92, 0.65, 28.74, 4.77, W)
    for j in range(6):
        y = -8.62 + j * 4.7
        box(165.36, y, 17.06, 0.1, 2.14, 2.35, "246c68:glass")
        box(165.45, y, 17.05, 0.16, 0.067, 2.37, "9fb3b1")
        box(165.45, y, 18.31, 0.12, 2.19, 0.076, L)
    for j in range(2):
        box(165.4, 3.25, 20.05 + j * 0.41, 0.14, 28.7, 0.22, "5a9faf")
    for i in range(6):
        u = 160 + i
        for y in [-11.43, 18.42]:
            box(u, y, 23.75, 0.13, 1.28, 1.1, "4b6353")
    for y in [-4.37, 13.8]:
        box(174.52, y, 0.36, 0.64, 2.57, 8.1, "eeeee7")
        for j in range(3):
            box(174.87, y, 2.3 + j * 2.24, 0.068, 2.46, 0.132, "5f9fae")
    for i in range(6):
        box(179.26, 23.19, 37.2 + 0.71 * i, 0.027, 8.16, 0.039, "9ca8a6")
    # Paving, grey kerbs and slim flagpole stands at the bottom of the clock tower.
    for j in range(5):
        box(181.53 + j * 0.37, 22.3, 0.175, 0.48, 9.1, 0.56 - 0.108 * j, L)
    for s in [-1, 1]:
        for j in range(22):
            box(179.2 + j * 1.12, 4.91 + s * 10.6, 0.17, 1.11, 0.33, 0.25, "e7b74e" if j % 2 else "3d4543")
    # Low sandstone flower beds in front of the old tree line along Zhengye Road.
    for i in range(8):
        x = 93.42 + i * 0.07
        y = -121 - i * 11.79
        tree_pit(x, y, 1.27)
        tree(x, y, 3.32, 0.3, 9.22)
        if i % 2:
            bench(x, y + 2, pi / 2)
    group("格物园 B 座 · 正门")
    f = frame(24, -265.15, radians(1.0))
    for j in (-1, 1):
        cylinder(*f(7.24 * j, 3.45), 0.16, 0.67, 4.51, W, 12)
        box(*f(7.24 * j, 3.45), 4.68, 2, 2, 0.42, W, radians(1))
    box(*f(0, 1.75), 5.05, 17.22, 6.12, 0.76, L, radians(1))
    glyph("格物园", f(0, 4.89, 5.46), 3.53, 0.6, radians(181), K)
    cylinder(*f(0, 15.12), 0.18, 5.2, 0.32, C, 28)
    cylinder(*f(0, 15.12), 0.51, 4.95, 0.67, "517532", 28)
    sphere(*f(0, 15.12), 1.12, 2.34, "496833", 1, 0.52, 12)
    for j in range(14):
        t = j * pi / 7
        sphere(*f(3.63 * cos(t), 15.12 + 3.63 * sin(t)), 1.2, 0.79, "7e4553", 1, 0.5, 7)


def ripples(x, y, r):
    # Two incomplete rings settle into the lake surface.
    for j in range(2):
        for t in (0.3, 3.45):
            pp = arc(x, y, r + j * 0.21, t + 0.24 * j, t + 2.29 - 0.13 * j, 15, 0.223 + j * 0.005)
            rail(pp, 0.012, "92ae99", 4)


def swan(x, y, yaw, size=1):
    f = frame(x, y, yaw)

    def pt(a, b, z):
        return f(a * size, b * size, 0.215 + z * size)

    body = "212629"
    # Loft the torso around the longitudinal axis of the swimming bird.
    sections = [
        (-0.78, 0.018, 0.305, 0.034),
        (-0.51, 0.19, 0.213, 0.16),
        (-0.18, 0.31, 0.118, 0.26),
        (0.23, 0.275, 0.106, 0.225),
        (0.42, 0.16, 0.122, 0.184),
        (0.46, 0.027, 0.163, 0.07),
    ]
    verts = []
    fs = []
    for j, (a, w, h, r) in enumerate(sections):
        for k in range(12):
            t = k * pi / 6
            verts.append(pt(a, w * cos(t), h + r * sin(t)))
            if j:
                p = j * 12 + k
                q = j * 12 + (k + 1) % 12
                fs.append((p - 12, q - 12, q, p))
    emit(verts, fs, body)
    profile = [
        (0.306, 0.13, 0.141),
        (0.411, 0.24, 0.109),
        (0.432, 0.355, 0.097),
        (0.36, 0.476, 0.072),
        (0.28, 0.586, 0.066),
        (0.247, 0.716, 0.066),
        (0.286, 0.814, 0.064),
        (0.341, 0.882, 0.071),
        (0.433, 0.891, 0.081),
    ]
    for a, b in zip(profile, profile[1:]):
        beam(pt(a[0], 0, a[1]), pt(b[0], 0, b[1]), a[2] * size, body, 8, b[2] * size)
    sphere(*pt(0.442, 0, 0.898), 0.095 * size, body, 0.88, 0.93, 9)
    beam(pt(0.482, 0, 0.89), pt(0.653, 0, 0.838), 0.062 * size, "bc302e", 8, 0.027 * size)
    beam(pt(0.605, 0, 0.854), pt(0.62, 0, 0.849), 0.043 * size, "edd4bb", 7)
    for s in [-1, 1]:
        sphere(*pt(0.463, s * 0.079, 0.928), 0.016 * size, "deb995", n=6)
        for j in range(8):
            beam(
                pt(-0.13, s * (0.03 + 0.031 * j), 0.27 - 0.01 * j),
                pt(-0.52 - 0.14 * cos(0.93 * j), s * (0.011 + 0.021 * j), 0.34 + 0.061 * cos(0.81 * j)),
                0.062 * size,
                "323638" if j < 7 else "e4dfd2",
                6,
                0.012 * size,
            )
    ripples(x, y, 0.83 * size)


def lakeshore(lake):
    from wildlife import birds

    for i, (x, y, yaw, size, radius, period) in enumerate(birds):
        group("Swan%02d · 东湖黑天鹅" % (i + 1))
        swan(x, y, yaw, size)
    group("东湖 · 睡莲")

    def lily(x, y, blossom=False):
        r = rand.uniform(0.139, 0.33)
        n = rand.randrange(3)
        base = 0.231 + n * 0.005
        start = rand.uniform(0, 2 * pi)
        points = arc(x, y, r, start, start + pi * 1.89, 12, base)
        emit(
            [(x, y, base + 0.017), *points],
            [(0, j, j + 1) for j in range(1, len(points))],
            ["738e43", "46834a", "6e9b43"][n],
        )
        if blossom:
            for j in range(9):
                a = j * 2.39996
                beam(
                    (x, y, base + 0.025),
                    (x + 0.13 * cos(a), y + 0.13 * sin(a), base + 0.098 + 0.035 * sin(j)),
                    0.046,
                    "fbacbe" if j < 5 else "ffdfe8",
                    6,
                    0.009,
                )
            sphere(x, y, base + 0.101, 0.059, "e4b737", 1, 0.76, 6)

    for x, y in [
        (27.2, 74.9),
        (30.47, 75.23),
        (45, 76),
        (51.32, 77.3),
        (0.34, 104.29),
        (15.6, 124.88),
        (29, 151.74),
        (22, 169.08),
        (-3.22, 249.18),
    ]:
        for j in range(28):
            p = x + rand.uniform(-2.15, 2.15)
            q = y + rand.uniform(-1.13, 1.13)
            if lake.buffer(-0.49).contains(Point(p, q)):
                lily(p, q, j % 5 == 0)
    for x, y in [(26, 99), (27, 136), (14, 182), (-9, 249)]:
        ring(x, y, 1.85, 0.16, 0.39, "4c6140", 0.15)
        for j in range(37):
            t = j * 2.39996
            r = rand.uniform(0.53, 1.67)
            u = x + r * cos(t)
            v = y + r * sin(t)
            h = rand.uniform(0.73, 1.05)
            beam((u, v, 0.35), (u, v, h), 0.034, "426937", 4)
            for k in range(3):
                beam(
                    (u, v, 0.58),
                    (u + 0.2 * cos(k * 2.094), v + 0.2 * sin(k * 2.094), h - 0.04),
                    0.075,
                    "62953c",
                    5,
                    0.025,
                )
            sphere(u, v, h, 0.084, ["db3327", "f6bf3c", "ed6b3b"][j % 3], 1, 1.28, 6)
    group("东湖 · 湖心岛与步桥")
    # Pier spacing is estimated. The university describes the island crossing as a seven-pier bridge.
    for j in range(7):
        t = (j + 1) / 8
        x = -11.05 + 11.5 * t
        y = 108.1 + 2.61 * t
        h = 0.46 + 1.18 * sin(pi * t)
        box(x, y, 0.06, 0.42, 2.48, h - 0.19, W, 0.224)
        box(x, y, h - 0.22, 0.81, 2.74, 0.22, "d2d1c7", 0.224)
    for j in range(23):
        t = j / 22
        z = 0.49 + 1.18 * sin(pi * t)
        box(-11.05 + 11.5 * t, 108.1 + 2.61 * t, z - 0.18, 0.56, 2.09, 0.19, "d5c7af", 0.224)
    # Low lakeside border and timber seats, matching the island photo.
    for p, q in [
        ((37, 155), (49.36, 122.6)),
        ((50.21, 120.9), (56.26, 103.86)),
        ((55.96, 102.66), (65.68, 81.43)),
    ]:
        length = math.dist(p, q)
        for i in range(round(length / 2.52)):
            t = i * 2.52 / length
            x = p[0] + (q[0] - p[0]) * t + 2
            y = p[1] + (q[1] - p[1]) * t + 0.75
            tree(x, y, 0.98, 0.15, 1.23, "shrub")
    for x, y, a in [(3.93, 105.85, -0.37), (9.51, 124.17, 1.2), (-1.45, 113.48, 0.7), (-15.74, 99.21, 1.36)]:
        bench(x, y, a)
    # Localised overhanging leaves framing the south bank without blocking the view of the towers.
    for x, y in [(18, 69.35), (46.13, 69.67), (-10.62, 69.54), (55.63, 72.04), (24.62, 69.88)]:
        tree(x, y, 4.58, 0.15, 11.24)
    group('柳园餐厅 · 南侧棕榈')
    for x, y in [(61, 163), (67, 165)]:
        palm(x, y, 8.17)


def add_closeups(ag):
    # Fixed local stream ensures that refinements don't move timber or street trees elsewhere.
    state = rand.getstate()
    rand.seed(41089)
    gate_fittings()
    facades()
    lakeshore(ag["r14579386"])
    rand.setstate(state)
