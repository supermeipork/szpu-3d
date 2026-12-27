from landmarks import *


def court(x, y, ang, mode="tennis", z=0.26):
    tennis = mode == "tennis"
    f = frame(x, y, ang)
    a, b = (5.46, 11.89) if tennis else (7.12, 13.91)
    box(x, y, z, 2 * a + 2, 2 * b + 2, 0.045, "3a91be" if tennis else "b54440", ang)
    h = z + 0.05

    def draw(x, y, u, v, w=0.093):
        line(f(x, y), f(u, v), h, w, 0.036, "fdf2d6")

    draw(-a, 0, a, 0)
    for s in [-1, 1]:
        draw(a * s, -b, a * s, b)
        draw(-a, b * s, a, b * s)
        if tennis:
            draw(4.12 * s, -b, 4.12 * s, b)
            draw(-4.12, 6.4 * s, 4.12, 6.4 * s)
            cylinder(*f(6 * s, 0), z, 0.058, 1.12, D, 6)
        else:
            box(*f(0, 11.14 * s), z + 0.052, 4.8, 5.41, 0.022, "4483ae", ang)
            draw(-2.45, 8.38 * s, 2.45, 8.38 * s)
            for b1 in [-2.45, 2.45]:
                draw(b1, 8.38 * s, b1, b * s)
            rail(
                [f(6.22 * cos(t), s * (12.22 - 6.22 * sin(t)), h + 0.044) for t in np.linspace(0, pi, 22)],
                0.061,
                W,
                4,
            )
            cylinder(*f(0, s * 14.5), z, 0.13, 3.41, "285b69", 7)
            beam(f(0, s * 14.5, 3.6), f(0, s * 12.57, 3.6), 0.08, K)
            box(*f(0, s * 12.59), 3, 1.94, 0.18, 1.12, C, ang)
            ring(*f(0, s * 12.18), 0.34, 0.06, 3.3, "be3927", 0.069)
    if tennis:
        draw(0, -6.4, 0, 6.4)
        box(x, y, z + 0.92, 12, 0.09, 0.085, W, ang)
        for i in range(5):
            box(x, y, z + 0.26 + i * 0.12, 12, 0.04, 0.035, D, ang)
    else:
        ring(x, y, 1.79, 0.108, h + 0.02, W)


def athletics(x, y, ang, main=True):
    f = frame(x, y, ang)
    runway = LineString([f(0, -41.6), f(0, 41.6)])

    def oval(r):
        return runway.buffer(r, quad_segs=36)

    slab(oval(47.6) - oval(36.5), 0.08, 0.14, "bc4934")
    for r in [36.52 + 1.22 * i for i in range(9)]:
        slab(oval(r).difference(oval(r - 0.15)), 0.264, 0, "f1d4ba")
    for s in [-1, 1]:
        for i in range(6):
            line(f(36.55 * s, -41 + i * 2.8), f(46.31 * s, -41 + i * 2.8), 0.246, 0.096, 0.017, "ebdfcd")
    turf = oval(36.41)
    slab(
        turf.difference(Polygon([f(u, v) for u, v in [(-33.9, -53), (33.9, -53), (33.9, 53), (-33.9, 53)]])),
        0.22,
        0.03,
        "4a8d52",
    )
    for i in range(16):
        line(
            f(-33.97, -49.69 + i * 6.625),
            f(33.97, -49.69 + i * 6.625),
            0.25,
            6.625,
            0.03,
            "8eb35c" if i % 2 else "619350",
        )

    def mark(x, y, u, v):
        line(f(x, y), f(u, v), 0.318, 0.23, 0.019, "f4f1dc")

    mark(-33.4, 0, 33.4, 0)
    for s in (-1, 1):
        mark(-33.5, 52.32 * s, 33.5, 52.32 * s)
        mark(33.5 * s, -52.32, 33.5 * s, 52.32)
        for a, b in [(20.16, 16.5), (9.2, 5.5)]:
            mark(-a, s * (52.32 - b), a, s * (52.32 - b))
            for t in [-1, 1]:
                mark(a * t, s * 52.32, a * t, s * (52.32 - b))
        cylinder(*f(0, 41.32 * s), 0.291, 0.286, 0.04, W)
        rail(
            [f(9.15 * cos(t), s * (41.32 - 9.15 * sin(t)), 0.317) for t in np.linspace(0.66, pi - 0.66, 18)],
            0.092,
            W,
            5,
        )
        for t in [-1, 1]:
            beam(f(t * 3.66, s * 52.32, 0.31), f(t * 3.66, s * 52.32, 2.75), 0.09, W)
            beam(f(t * 3.66, s * 52.32, 2.75), f(t * 3.66, s * 54, 0.35), 0.063, W)
            floodlight(*f(t * 49, s * 50), 24.16)
        line(f(-3.73, s * 52.32), f(3.73, s * 52.32), 2.73, 0.16, 0.16, W)
    ring(x, y, 9.15, 0.178, 0.291, W)
    cylinder(x, y, 0.29, 0.26, 0.04, W)
    if not main:
        return
    group("11 田径场 · 观礼台")
    box(*f(-68.15, 0), 0.19, 13.11, 65, 3.54, "adaba7", ang)
    for i in range(14):
        dx = -49.36 - i * 1.09
        box(*f(dx, 0), 0.18, 1.12, 67, 0.56 + i * 0.47, "b6b8b5", ang)
        for j in range(6):
            col = ["527fab", "618db3", "bc5758", "bd5252", "6693b7", "5085ae"][j]
            if i >= 10 and j in (0, 5):
                continue
            for k in range(17):
                v = -32.46 + j * 11.16 + k * 0.558
                base = 0.768 + i * 0.47
                color = tinted(col, 1 + 0.076 * sin(2.085 * k + 3.17 * i))
                box(*f(dx, v), base, 0.48, 0.522, 0.174, color, ang)
                box(*f(dx - 0.217, v), base + 0.169, 0.071, 0.519, 0.271, color, ang)
            if j != 5:
                box(*f(dx + 0.27, -22.32 + j * 11.16), 0.727 + i * 0.47, 0.58, 1.67, 0.235, "d5cbc3", ang)
    for j in range(7):
        yy = -33.47 + j * 11.16
        rail([f(-49.61 - i * 1.09, yy, 1.55 + i * 0.47) for i in range(14)], 0.043, "c4c8ca:metal", 5)
        for i in range(0, 14, 2):
            cylinder(*f(-49.61 - i * 1.09, yy), 0.68 + i * 0.47, 0.046, 0.89, "969e9e:metal", 6)
    # Central tunnel and officials' platform.
    box(*f(-49.26, 0), 0.21, 4.52, 9.42, 3.14, "b9b5ab", ang)
    box(*f(-46.96, 0), 0.21, 0.11, 7.93, 2.83, "202b32", ang)
    box(*f(-49.28, 0), 3.26, 5.03, 10.04, 0.27, "eeeadd", ang)
    for j in range(9):
        cylinder(*f(-46.87, 1.19 * j - 4.76), 3.44, 0.04, 0.84, C, 6)
    line(f(-46.87, -4.78), f(-46.87, 4.78), 4.28, 0.074, 0.078, L)
    for v in (-3.61, 3.61):
        cylinder(*f(-46.89, v), 0.24, 0.177, 3.01, W, 8)
    for sign in (-1, 1):
        for v in range(17):
            u = (v - 8) * 0.457
            beam(f(u, sign * 52.32, 2.75), f(u, sign * 54, 0.35), 0.013, W, 4)
        for v in range(1, 9):
            t = v / 9
            beam(
                f(-3.66, sign * (52.32 + 1.68 * t), 2.75 - 2.4 * t),
                f(3.66, sign * (52.32 + 1.68 * t), 2.75 - 2.4 * t),
                0.014,
                W,
                4,
            )
        for j in range(3):
            xx = -68 + 3.49 * j
            beam(f(xx, sign * 18, 3.39), f(xx, sign * 18, 9.48), 0.119, L, 8)
    for s in [-1, 1]:
        box(*f(-66, 24 * s), 3.7, 8.53, 16.52, 5.61, W, ang)
        box(*f(-61.6, 24 * s), 6.1, 0.22, 15.99, 2.29, "395a73:glass", ang)

    def arcpt(t, u, k):
        return f(-46 - u * 33, t * 54, 1.8 + (24.61 - 9.2 * u - k) * (1 - t * t))

    # The trusses sit below the membrane, with both the top and bottom chords visible.
    for i in range(34):
        t = i / 17 - 1
        b = t + 1 / 17
        for u in [0, 0.8]:
            for k in [0, 2.11]:
                beam(arcpt(t, u, k), arcpt(b, u, k), 0.34 if k == 0 else 0.18, W, 8)
            beam(arcpt(t, u, 2.11 * (i % 2)), arcpt(b, u, 2.11 * ((i + 1) % 2)), 0.14, L)
        if not i % 2:
            beam(arcpt(t, 0, 2.11), arcpt(t, 0.8, 1.1), 0.14, L)
            for r in range(7):
                a = r * 0.11429
                b1 = (r + 1) * 0.11429
                beam(arcpt(t, a, 2.71 - 1.4 * a), arcpt(t, b1, 2.71 - 1.4 * b1), 0.093, D, 6)
                beam(arcpt(t, a, 2.71 - 1.4 * a), arcpt(t, b1, 1.91 - 1.4 * b1), 0.071, "87949b", 5)
        quad(arcpt(t, 0, 2.3), arcpt(b, 0, 2.3), arcpt(b, 0.8, 1.14), arcpt(t, 0.8, 1.14), "dfdfd6")
        for u in [0.12, 0.46, 0.77]:
            h = 2.5 - 1.38 * u
            for lift in [0, 1.05]:
                beam(arcpt(t, u, h + lift), arcpt(b, u, h + lift), 0.124, "627072", 6)
            beam(arcpt(t, u, h + 1.05 * (i % 2)), arcpt(b, u, h + 1.05 * ((i + 1) % 2)), 0.072, "7b8b8b", 5)
        if i % 4 == 0 and abs(t) < 0.72:
            beam(f(-72, t * 54, 0.14), arcpt(t, 0.8, 1.14), 0.31, W)


def sports(ag):
    group("10 田径场 · 跑道与球场")
    athletics(-234.8, 394.1, radians(-9.4))
    group("12 体育馆 · 体育公园")
    f = frame(-118, 452, radians(-10))
    building(ag["1094480245"], 4, 4.46, "band", detail=1)
    barrel(-118, 452, 53.15, 81, 17.99, 8.98, radians(-10), "d5d8dc:metal")
    for i in range(2):
        box(*f(0, -42 - i * 0.92), 5.3 + i * 5.18, 49.7, 1.76, 4.58, "446276:glass", radians(-10))
        box(*f(0, -44.4), 5.01 + i * 5.18, 50.2, 4.62, 0.32, L, radians(-10))
    for j in range(12):
        box(*f(j * 3.81 - 21, -45.57), 4.98, 0.18, 0.21, 10.83, L, radians(-10))
    box(*f(0, -67), 0.13, 74.7, 42.6, 0.12, "d4cfbf", radians(-10))
    for i in [-1, 1]:
        court(*f(i * 25, -68), radians(-10), "basketball")
        for j in range(7):
            palm(*f(14 * i, -50 - j * 5.44), 7.7)
    cylinder(*f(0, -69), 0.27, 9, 0.05, "ca8748", 24)
    ring(*f(0, -69), 6.1, 0.21, 0.33, W)
    for k, (g, t) in geo.areas.items():
        if k not in ag:
            continue
        p = ag[k]
        x = p.centroid.x
        y = p.centroid.y
        if t.get("leisure") == "pitch" and t.get("sport") in ["basketball", "tennis"]:
            court(x, y, radians(2 if x > 100 else 1), t.get("sport"))
        if t.get("leisure") == "sports_centre":
            slab(p, 0.142, 0.094, "497490")
            for a, b, d, ang, fr in edges(p):
                line(a, b, 3.32, 0.089, 0.08, "37545e")
                for i in range(max(1, round(d / 4))):
                    cylinder(*fr(i * 4, 0), 0.23, 0.055, 3.1, "3c5d68", 6)
    group("12 游泳馆 · 顶棚与泳道")
    g = ag["203275465"]
    c = g.centroid
    f = frame(c.x, c.y, radians(-54))
    slab(g.buffer(2), 0.14, 0.3, L)
    slab(g, 0.44, 0.06, "318fb3:water")
    for j in range(9):
        line(f(j * 2.7 - 10.8, -24.77), f(j * 2.7 - 10.8, 24.77), 0.523, 0.13, 0.063, W)
    for s in [-1, 1]:
        for i in range(10):
            cylinder(*f(14.45 * s, -25 + i * 5.52), 0.3, 0.12, 5.6, "619baa", 7)
    barrel(c.x, c.y, 29.65, 51, 5.77, 3.05, radians(-54), "85c6dc:glass")


def gewu(ag):
    group("13 格物园 E 座 · 折面双翼")
    A = Polygon([(-389.5, 487.4), (-363.5, 452.7), (-347.6, 464.5), (-373.7, 499.2)])
    B1 = Polygon([(-357.1, 523.9), (-301.5, 512.7), (-305.9, 491), (-361.5, 502.2)])
    link = Polygon([(-373.7, 499.2), (-360, 509.3), (-350.3, 499.9), (-365.6, 488.5)])
    for g, n in [(A, 21), (B1, 15), (link, 14)]:
        slab(g, 0.2, 4.6, "324e5d:glass")
        slab(g, 4.8, (n - 1) * 4.17, W, "9ca7ad")
        h = 4.8 + (n - 1) * 4.17
        for p, q, d, a, f in edges(g):
            if g == A and d > 32:
                if sin(a) < 0:
                    for j in range(n):
                        line(f(0, -0.08), f(d, -0.08), j * 4.17 + 3.99, 0.24, 0.19, L)
                    for j in range(10):
                        line(f(5 + j * 3.68, -0.16), f(5.84 + j * 3.68, -0.16), 0.9, 0.26, h - 0.91, C)
                else:
                    for j in range(n):
                        line(f(0.29, -0.11), f(5.74, -0.11), j * 4.17 + 1.29, 0.29, 2.94, "214d62:glass")
                        line(f(6.4, -0.11), f(7.71, -0.11), j * 4.17 + 1.29, 0.29, 2.94, "326478:glass")
                    line(f(8.34, -0.14), f(8.71, -0.14), 4.81, 0.37, h - 4.6, "64899d")
                continue
            if g == B1 and d > 38:
                facade(p, q, n, 4.17, "glazed", 0.66, tone="235879")
                for i in range(30):
                    box(*f(1.86 * i + 1.15, -0.32), 0.71, 0.22, 0.69, h - 0.2, W, a)
                for j in range(n):
                    box(*f(d / 2, -0.22), 0.72 + j * 4.17, d, 0.59, 0.29, W, a)
            else:
                facade(p, q, n, 4.17, "glazed", 0.66, tone="235878")
        if g != link:
            slab(g.difference(g.buffer(-3.19, join_style=2)), h + 1.6, 0.44, W)
            for p, q, d, a, f in edges(g):
                for u in np.arange(0.36, d, 3.6):
                    box(*f(u, 0.15), h, 0.23, 0.27, 1.62, W, a)
    for p, q in [((-363.5, 452.7), (-347.6, 464.5)), ((-389.5, 487.4), (-373.7, 499.2))]:
        beam((*p, 90), (*q, 87.95), 0.32, W)
        beam((*p, 86.9), (*p, 90), 0.28, W)
    front = Polygon(
        [(-366, 490), (-353, 464), (-333, 455), (-307, 464), (-298, 486), (-308, 493), (-357, 507)]
    )
    slab(front, 0.16, 0.115, "d7d4cd:paving")
    for i in range(13):
        box(-351.4 + i * 3.47, 482, 0.283, 0.056, 24, 0.02, "b3b2ad", -0.21)
    for i in range(6):
        box(-331 + i * 0.61, 464 + i * 0.63, 0.171, 33, 0.75, 0.089 + i * 0.1, "c7c5bf", -0.2)
    box(-335, 476, 0.18, 40, 22, 0.12, "ccceca:paving", -0.2)
    for i in range(4):
        hedge((-346, 468 + i * 4), (-323, 464 + i * 4), 0.29, 2.15, 0.78)


def liuyuan(ag,road):
    from residence import residence

    for k, n, name in [("1094480235", 24, "柳园 A 栋"), ("1094480236", 26, "柳园 B 栋")]:
        group("14 " + name)
        # Published ground storeys, SZNews 2021-04-06, re. the reconstruction works.
        residence(ag[k].simplify(0.24), n)
    from dining import build as dining_hall
    dining_hall(ag['1118551549'],road)
    group("柳园 · 林间水塔")
    # Height inferred from the roofline of the residence photograph (top
    # of tank at 322 px on a 1308 by 735 canvas). The site slopes north.
    x,y=124.17,268.2
    cylinder(x,y,.18,1.446,44.518,'e0e4de',32,1.10)
    cylinder(x,y,44.59,1.17,5.48,'6496a2',32,4.76)
    cylinder(x,y,49.97,4.83,.458,'bdd4d8',32,5.01)
    cylinder(x,y,50.416,5.115,.142,'849d9d',32,5.06)
    cylinder(x,y,50.542,1.863,.916,'596260',24,1.764)
    cylinder(x,y,51.378,2.126,.187,'526063',24)
    cylinder(x,y,51.565,.136,.814,'a8a59c:metal',8)
    for dz in [2.26,35.43,44.54]:
        cylinder(x,y,dz,1.54 if dz<3 else 1.247,.172,'b5bdb5',24)
    for i in range(12):
        t = pi * i / 6
        f = frame(x,y,t)
        beam(f(1.11,0,44.64),f(4.85,0,50.12),.197,'e7e8d9',6,.306)
        cylinder(*f(4.87,0),50.547,.026,.791,'43525a:metal',6)
    for z in [50.931,51.34]:
        rail([(x+4.87*cos(t),y+4.87*sin(t),z) for t in np.linspace(0,2*pi,37)],.032,'384450:metal',5)
