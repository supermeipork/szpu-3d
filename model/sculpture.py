"""Landmark details modelled in metres against SZPU's Xili Lake photo album."""

from garden import *


def flame():
    # The university describes three interlinked parts in painted steel, six metres high.
    group("06 思维火焰 · 三组不锈钢飘带")
    for j in range(3):

        def section(t):
            s = 0.5 - 0.5 * cos(t)
            phi = 2 * pi * j / 3 - 0.47 + 2.51 * s + 0.55 * sin(2 * pi * s)
            r = 0.42 + 0.37 * sin(pi * s) + 0.19 * sin(t)
            wave = sin(t) * (0.56 + 0.21 * sin(s * pi * 2))
            x = 66 + r * cos(phi) - wave * sin(phi)
            y = -108 + r * sin(phi) + wave * cos(phi)
            z = 0.24 + (6 - 0.38 * j) * s
            # The edges taper to a pair of narrow tips. A slight crown gives each face a highlight.
            a = phi + 0.7 + 0.43 * sin(t * 2)
            w = 0.012 + (0.306 + 0.067 * cos(t)) * ((1 - s) ** 0.43)
            return [
                (x + e * w * cos(a) - n * sin(a), y + e * w * sin(a) + n * cos(a), z)
                for e, n in [(-1, 0.006), (0, 0.065), (1, 0.006), (1, -0.026), (-1, -0.026)]
            ]

        parts = [section(t) for t in np.linspace(0, 2 * pi, 97)]
        for a, b in zip(parts, parts[1:]):
            for i, c in enumerate(["ee1224", "dc1225", "b21823", "be1020", "ca0f28"]):
                quad(a[i - 1], a[i], b[i], b[i - 1], c + ":enamel")
    for j in range(3):
        t = j * 2 * pi / 3 - 0.47
        cylinder(66 + 0.42 * cos(t), -108 + 0.42 * sin(t), 0.18, 0.24, 0.13, "803932", 14)


def globe():
    group("02 正德路 · 群英谱")
    # A brushed globe above folded, sky-blue planes at the end of the palm garden.
    x, y = 225, 5.5
    island = rect(224.3, 2.79, 233.26, 8.21).buffer(1.94)
    slab(island, 0.121, 0.205, "dcd9c1")
    slab(island.buffer(-0.22), 0.328, 0.04, "769648:grass")
    center = (x, y, 2.19)
    sphere(*center, 1.04, "d5dfef:metal@polished", n=42)
    for k in range(16):
        a = k * pi / 8
        rail(
            [
                (x + 1.043 * sin(t) * cos(a), y + 1.043 * sin(t) * sin(a), 2.19 + 1.043 * cos(t))
                for t in np.linspace(0.13, pi - 0.13, 18)
            ],
            0.009,
            "879fae:metal",
            4,
        )
    ring(x, y, 1.053, 0.026, 2.15, "bec8ce:metal", 0.054)
    cylinder(x, y, 0.43, 0.52, 0.89, "36698f", 12, 0.294)
    for k in range(4):
        a = k * pi * 0.5 + 0.05
        f = frame(x, y, a)
        # Hollow, curved underside with a folded edge over it.
        for j in range(16):
            u = j / 16
            v = (j + 1) / 16

            def point(t, w):
                return f(
                    0.13 + 2.11 * t, -0.66 + 1.18 * w + 0.64 * t, 0.35 + 0.74 * (1 - t**3.42) + 0.23 * (1 - w)
                )

            p, q, b, c = point(u, 0), point(v, 0), point(v, 1), point(u, 1)
            quad(p, q, b, c, "90cced")
            for i, (d, e) in enumerate([(p, q), (c, b)]):
                z1 = 0.354 + 0.382 * sin(pi * u) ** 0.57
                z2 = 0.354 + 0.382 * sin(pi * v) ** 0.57
                quad(d, e, (*e[:2], z2), (*d[:2], z1), ["549ac9", "4ea1d3"][i])
            if j == 15:
                quad(q, b, (*b[:2], 0.34), (*q[:2], 0.34), "509bd0")
        p, q, r, s = (f(0.01, -0.12, 1.35), f(1.63, -0.64, 1.12), f(1.78, 0.14, 0.89), f(0.12, 0.17, 1.27))
        quad(p, q, r, s, "ace0fa")
    for side in [-1, 1]:
        palm(226.06, 5.5 + 3.6 * side, 12.78, 0.22)
        hedge((225, 5.5 + side * 2.54), (230.21, 5.5 + side * 2.54), 0.21, 0.56, 0.58, "5a822d")


def donghu_stone():
    group("东湖 · 湖畔题刻")
    x, y = 49.25, 70.81
    # Vertical letter face and a rounded, ochre left edge.
    outline = [
        (-0.76, 0.13),
        (-0.73, 1.09),
        (-0.69, 1.94),
        (-0.59, 2.41),
        (-0.54, 2.57),
        (-0.34, 2.72),
        (0.26, 3.0),
        (0.6, 3.08),
        (0.77, 3.02),
        (0.805, 2.82),
        (0.74, 2.3),
        (0.74, 1.87),
        (0.79, 1.38),
        (0.86, 0.97),
        (0.87, 0.28),
        (0.84, 0.12),
    ]
    rng = random.Random(1494)
    n = len(outline)
    vs = [(x + u, y, z) for u, z in outline]
    for dist, scale in [(0.087, 1.09), (0.32, 1.18), (0.69, 1.12), (1.12, 0.84)]:
        vs.extend(
            [
                (
                    x + u * scale + rng.uniform(-0.05, 0.05),
                    y + dist + rng.uniform(-0.033, 0.033),
                    max(0.09, z + rng.uniform(-0.12, 0.12)),
                )
                for u, z in outline
            ]
        )
    for k in range(4):
        for j in range(n):
            a = n * k + j
            b = n * k + (j + 1) % n
            c = rng.choice(["ca9c63", "cda66a", "d5a169", "d79f61", "dab580", "c69460"]) + ":granite"
            quad(vs[a], vs[a + n], vs[b + n], vs[b], c)
    emit(vs[:n], [tuple(range(n))], "ebc796:granite")
    emit(vs[-n:], [tuple(range(n - 1, -1, -1))], "c79461:granite")
    for s, z in [("東", 2.24), ("湖", 1.52)]:
        glyph(s, (x + 0.07, y - 0.027, z), 0.48, 0.48, 0, "a32422", "stone", 0.019)
    for i in range(4):
        sphere(x - 0.68 + i * 0.48, y + 0.57, 0.16, 0.31, "73953f", 1.19, 0.47, 8)
    cylinder(47.44, 71.34, 0.18, 0.083, 3.65, L, 9)
    box(47.44, 71.34, 2.66, 0.45, 0.51, 0.51, L)
    cylinder(47.44, 71.34, 3.28, 0.136, 0.21, "bcc7c7", 10)
    cylinder(46.41, 71.06, 0.19, 0.054, 0.91, D, 8)
    cylinder(46.41, 71.06, 0.96, 0.145, 0.25, "abb5aa:light", 10)
    cylinder(46.41, 71.06, 1.21, 0.168, 0.056, K, 10)


def tower():
    group("04 厚德楼 · 四面钟与蓝白瓷砖")
    for i in range(4):
        t = pi * 0.5 * i
        f = frame(175.1, 23.2, t)
        # Shallow tiled border, ceramic square, black cardinal ticks and radial hands.
        for j in [-1, 1]:
            box(*f(1.93 * j, -4.35), 38.235, 0.084, 0.06, 3.97, "7aabba", t)
            box(*f(0, -4.35), 40.21 + 1.93 * j, 3.94, 0.061, 0.062, "8eb8bf", t)
            for k in range(4):
                b = 0.07 + 0.1 * k
                box(*f(j * (1.82 - b * 0.48), -4.36), 38.37 + 0.111 * k, b, 0.046, 0.092, "a1c5ca", t)
                box(*f(j * (1.82 - b * 0.48), -4.36), 41.97 - 0.111 * k, b, 0.046, 0.092, "b3ced1", t)
        beam(f(0, -4.48, 40.21), f(0, -4.63, 40.21), 0.122, K, 18)
        for k in range(4):
            a = k * pi * 0.5
            for s in (-1, 1):

                def mark(r):
                    return f(r * sin(a) + s * 0.092 * cos(a), -4.43, 40.21 + r * cos(a) - s * 0.092 * sin(a))

                beam(mark(1.21), mark(1.66), 0.052, "10191b", 4)
        for k in range(23):
            line(f(-4.06, -4.18), f(4.06, -4.18), 36.89 + 0.258 * k, 0.019, 0.018, "bbc7cb")
        cylinder(*f(3.91, -4.21), 0.19, 0.066, 42.61, "a3b0b4", 7)
        for z in np.arange(1.0, 42.0, 2.37):
            cylinder(*f(3.91, -4.21), z, 0.08, 0.09, L, 7)
        box(*f(0, -4.25), 36.45, 8.62, 0.57, 0.18, L, t)
        cylinder(*f(3.07, -3.33), 42.84, 0.039, 2.68, C, 6, 0.017)
        for k in range(5):
            a = 23.08 + k * 2.29
            if i in (0, 2):
                box(*f(0, -4.18), a, 8.16, 0.086, 0.074, "3d8797", t)
    for i in range(17):
        y = 20.36 + i * 0.388
        box(179.39, y, 11.53, 0.041, 0.026, 24.92, "8bafb0")
    for j in range(14):
        z = 0.2 + j * 2.29
        box(179.69, 24.27, z, 0.11, 6.81, 0.065, "669ca4")


def verge():
    """Small leaves and flowers along the entries. Each cluster uses the project's leaf material."""
    group("02 正德路 · 绿篱和簕杜鹃")
    rng = random.Random(17841)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]

    def mass(x, y, z, size, high, bright=False):
        a = rng.uniform(-pi, pi)
        f = frame(x, y, a)
        c = (
            rng.choice(
                ["c2e6a1", "a5c765", "a7dc91", "b9e883", "ddfd83"]
                if bright
                else ["bcd68b", "e7ffad", "caefaa", "cdf4aa", "b3ce98"]
            )
            + ":crown"
            + str(rng.randrange(3))
        )
        r = size * (0.78 + rng.random() * 0.43)
        h = high * rng.uniform(0.9, 1.13)
        quad(f(-r, 0, z), f(r, 0, z), f(r, 0.14, z + h), f(-r, 0.14, z + h), c, uv)
        quad(f(0, -r, z), f(0, r, z), f(0.14, r, z + h), f(0.14, -r, z + h), c, uv)
        quad(
            f(-r, -r, z + 0.53 * h),
            f(r, -r, z + 0.62 * h),
            f(r, r, z + 0.95 * h),
            f(-r, r, z + 0.86 * h),
            c,
            uv,
        )

    def petals(x, y, z):
        color = rng.choice(["d22568", "ee3777", "fc6092", "c93061", "ed4890", "dc3e87"])
        for k in range(5):
            a = 2 * pi * k / 5
            f = frame(x, y, a)
            u = rng.uniform(0.07, 0.121)
            quad(
                f(0, 0, z),
                f(0.4 * u, -0.42 * u, z + 0.33 * u),
                f(u, 0, z + u * 0.84),
                f(0.4 * u, 0.42 * u, z + u * 0.54),
                color,
            )

    # Pink blossoms overhang the hedge below the school name.
    for j in range(67):
        y = 0.25 + j * 0.16
        mass(356.46, y, 0.61, 0.28, 0.70)
        for k in range(2):
            petals(356.49 + rng.random() * 0.14, y, 1.22 + rng.random() * 0.17)
    for sign in [-1, 1]:
        for j in range(19):
            x = 316.48 + j * 0.286
            y = 5.5 + sign * 1.28
            mass(x, y, 0.349, 0.643, 1.21, True)
            mass(x, y + sign * 0.36, 0.37, 0.43, 1.0, True)
            for k in range(3):
                petals(x, y + sign * rng.uniform(-0.38, 0.36), 1.32 + rng.random() * 0.17)
        for i in range(30):
            x = 310.6 + i * 0.371
            mass(x, 5.5 + sign * 2.75, 0.43, 0.55, 0.94, True)
        for i in range(24):
            mass(224.91 + i * 0.243, 5.5 + sign * 2.54, 0.30, 0.512, 1.01, True)
        for i in range(44):
            x = 351.4 + 0.344 * i
            mass(x, 5.5 + sign * (19.23 + 0.045 * i), 0.17, 0.93, 1.63)
        for i in range(36):
            x = 179.26 + i * 0.399
            mass(x, 4.74 + sign * 9.48, 0.26, 0.55, 0.87)
        for i in range(31):
            mass(155.79 + sign * (10.42 + i * 0.56), -148.62, 0.24, 0.78, 1.34)
        for i in range(12):
            for j in range(10):
                t = j / 9
                u = 234 + i * 7.04 + 5.01 * t
                y = 5.5 + sign * (2.2 * abs(t * 2 - 1))
                mass(u, y, 0.34, 0.532, 1.08, True)
    for i in range(4):
        for j in range(25):
            t = j / 24
            mass(42 + t * 4.4, -115 - i * 1.44, 0.16, 0.42, 0.89)
    group("正门 · 道路两侧乔木")
    for s in [-1, 1]:
        for i in range(10):
            x = 320 + i * 4.31
            y = 5.5 + s * (21 + rng.uniform(-0.58, 2.8))
            tree(x, y, rng.uniform(4.56, 6.78), 0.12, rng.uniform(10.4, 14.23))
    # Alternate dark fillers with small flowers behind the small hedges edging Dayun.
    group("大运广场 · 花池")
    for i in range(13):
        for y in [-58.2, -134.45]:
            x = 112.3 + i * 6.9
            for j in range(7):
                t = j * 2.4
                mass(x + 0.29 * cos(t), y + 0.29 * sin(t), 0.21, 0.52, 1.28)
                if j % 2:
                    petals(x + 0.49 * cos(t), y + 0.49 * sin(t), 1.37)
