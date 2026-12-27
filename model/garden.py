from kit import *

trees = []


def palm(x, y, h=12, z=0.15):
    cylinder(x, y, z, 0.42, h * 0.84, "98927e", 9, 0.245)
    cylinder(x, y, z, 0.43, 1.15, "edece0", 9, 0.38)
    cylinder(x, y, z + h * 0.835, 0.275, h * 0.17, "647d42", 8, 0.21)
    for j in range(14):
        t = rand.random() * 0.3 + j * 2.39996
        f = frame(x, y, t)
        l = rand.uniform(0.25, 0.35) * h
        lift = (j / 13 - 0.56) * l * 1.56

        def path(v, b=0):
            return f(
                v * l, 0.61 * b * l * 0.37, z + h + v * lift + sin(pi * v) * l * 0.43 - 0.07 * l * abs(b)
            )

        c = tinted("efffe8", rand.uniform(0.72, 1.05)) + ":palm"
        for s in range(7):
            a = s / 7
            b = (s + 1) / 7
            quad(path(a, -1), path(b, -1), path(b), path(a), c, [(0, a), (0, b), (0.5, b), (0.5, a)])
            quad(path(a), path(b), path(b, 1), path(a, 1), c, [(0.5, a), (0.5, b), (1, b), (1, a)])
        beam(path(0), path(0.38), 0.052, "89903f", 5, 0.026)
    if 224 < x < 343 and -1 < y < 12:
        for j in range(21):
            cylinder(x, y, z + 1.33 + j * 0.45, 0.416 - j * 0.0069, 0.044, "847e65", 9)
        for j in range(7):
            f = frame(x, y, j * 2.39996)
            beam(f(0.03, 0, z + h * 0.85), f(0.29, 0, z + h * 0.91), 0.15, "928452", 6, 0.069)
    trees.append((x, y, h * 0.18, h, z))


def tree(x, y, r=5, z=0.14, h=None, mode="tree", variant=None):
    if h == None:
        h = r * rand.uniform(1.65, 2.34)
    if grades.enabled and x>226 and mode=='tree':
        # Keep trunks outside the concrete springings of the two arch feet.
        # Mature crowns flank the right-hand canopy in the high view.
        x,y,r,h={
            (355.07,28.16):(357.21,28.73,r,13.26),
            (354.48,-17.16):(353.75,-19.11,r,12.37),
            (354.48,27.62):(353.77,29.61,r,15.61),
            (358.79,27.01):(x,y,7.15,20.33)
        }.get((round(x,2),round(y,2)),(x,y,r,h))
    if grades.enabled and mode=='tree' and 18<x<51 and 284<y<313:
        # Prune the D-block frontage and transplant the tree on the sloping
        # face of the Chongli wall to the eastern edge of the forecourt.
        x,y,r,h={
            (23.11,304.19):(21.88,302.42,2.82,9.03),
            (48.28,290.63):(54.73,289.69,3.37,8.81),
        }.get((round(x,2),round(y,2)),(x,y,r,h))
    variant = rand.randrange(3) if variant is None else variant
    f = frame(x, y, rand.random() * pi)
    if grades.enabled and mode=="tree" and r>1.5:
        import avenue
        r,h=avenue.plant(x,y,r,h,z)
        trees.append((x,y,r,h,z))
        # Preserve the seeded scatter and species distribution used in the plan.
        rand.choice(range(7))
        for _ in range(4): rand.random()
        return
    height = z + h - r * 0.73
    if mode != "shrub":
        cylinder(x, y, z, r * 0.058, h * 0.59, "625645", 6, r * 0.026)
        if mode == "tree":
            for i in range(3):
                t = i * pi * 2 / 3
                beam(
                    (x, y, z + h * 0.31),
                    f(cos(t) * r * 0.51, sin(t) * r * 0.51, height + 0.1),
                    r * 0.031,
                    "6f6150",
                    5,
                    r * 0.014,
                )
    c = rand.choice(["d7e8e1", "e5f3ef", "aac8ce", "d6d6ca", "d2dcc4", "adccce", "d0ded3"])
    if mode == "shrub":
        c = "d8eebe"
    if mode == "forest":
        c = tinted(c, 0.93)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    radius = r * 1.14
    rz = min(h * 0.51, r * rand.uniform(0.82, 1.17))
    if mode=='forest' and grades.enabled:
        import woodland
        woodland.seed(x,y,z,r,h)
        # Consume the two old lean samples to preserve every later planting.
        rand.random()
        rand.random()
        trees.append((x,y,r,h,z))
        return
    for i in range(3 if mode == "tree" else 2):
        a = i * pi / (3 if mode == "tree" else 2)
        u = radius * cos(a)
        v = radius * sin(a)
        lean = rand.uniform(-0.26, 0.26)
        quad(
            f(-u + v * lean, -v - u * lean, height - rz),
            f(u + v * lean, v - u * lean, height - rz),
            f(u - v * lean, v + u * lean, height + rz),
            f(-u - v * lean, -v + u * lean, height + rz),
            c + ":crown" + str((variant + i) % 3),
            uv,
        )
    peak = height + rz * 0.62
    for l in range(4):
        uv0 = uv[l]
        uv1 = uv[(l + 1) % 4]
        v0, v1 = (f(radius * (u * 2 - 1), radius * (v * 2 - 1), height + rz * 0.09) for u, v in (uv0, uv1))
        emit([(x, y, peak), v0, v1], [(0, 1, 2)], c + ":crown3", [(0.5, 0.5), uv0, uv1])
    # Additional leaf sprays, forked boughs and whitewash along the main walking routes.
    if (
        mode == "tree"
        and r > 2.9
        and (
            (-34 < x < 72 and 64 < y < 280)
            or (88 < x < 114 and -289 < y < 102)
            or (185 < x < 361 and -23 < y < 36)
            or (0 < x < 98 and -140 < y < -34)
        )
    ):
        rr = random.Random(round((x + 871) * 673 + (y + 940) * 419))
        trunk = r * 0.059
        cylinder(x, y, z, trunk + 0.017, 1.06, "d5d3c6", 7, trunk * 0.91)
        for i in range(6):
            t = i * 2.39996 + rr.uniform(-0.35, 0.35)
            start = f(0, 0, z + h * (0.25 + 0.033 * i))
            branch = f(cos(t) * r * 0.32, sin(t) * r * 0.32, z + h * (0.37 + 0.03 * i))
            reach = rr.uniform(0.52, 0.83)
            peak = height + rr.uniform(-0.09, 0.24) * r
            tip = f(cos(t) * r * reach, sin(t) * r * reach, peak)
            beam(start, branch, r * 0.026, "635948", 6, r * 0.019)
            beam(branch, tip, r * 0.019, "736148", 5, r * 0.007)
            fork = f(cos(t + 0.32) * r * 0.57, sin(t + 0.32) * r * 0.57, peak - 0.22 * r)
            beam(branch, fork, r * 0.012, "64553e", 5, r * 0.006)
            u = rr.uniform(0.32, 0.54) * r
            x0 = reach * r * cos(t)
            y0 = reach * r * sin(t)
            l = cos(t) * u
            m = sin(t) * u
            col = rr.choice(["efefec", "f9fff6", "dee5ef", "e0e8de"]) + ":crown" + str((variant + i) % 3)
            quad(
                f(x0 - m + l * 0.24, y0 + l + m * 0.24, peak - u * 0.84),
                f(x0 + m + l * 0.24, y0 - l + m * 0.24, peak - u * 0.84),
                f(x0 + m - l * 0.24, y0 - l - m * 0.24, peak + u * 0.87),
                f(x0 - m - l * 0.24, y0 + l - m * 0.24, peak + u * 0.87),
                col,
                uv,
            )
            quad(
                f(x0 - l - m, y0 - m + l, peak + 0.53 * u),
                f(x0 - l + m, y0 - m - l, peak + 0.14 * u),
                f(x0 + l + m, y0 + m - l, peak - 0.64 * u),
                f(x0 + l - m, y0 + m + l, peak - 0.25 * u),
                col,
                uv,
            )
    trees.append((x, y, r, h, z))


def hedge(p, q, z=0.18, w=0.8, h=0.76, col="467935"):
    line(p, q, z, w, h, col)
    for t in np.linspace(0.06, 0.94, max(3, int(math.dist(p, q) / 0.9))):
        x = p[0] + (q[0] - p[0]) * t
        y = p[1] + (q[1] - p[1]) * t
        sphere(x, y, z + h, w * 0.56, tinted(col, rand.uniform(0.91, 1.16)), 1, 0.52, 6)


def lamp(x, y, h=5.1, z=0.12, banner=False):
    cylinder(x, y, z, 0.173, 0.42, D, 8)
    cylinder(x, y, z, 0.096, h, "bbc4c4:metal", 7, 0.062)
    if banner:
        for s in [1, -1]:
            beam((x, y, z + h - 0.85), (x, y + 0.65 * s, z + h + 0.14), 0.066, L)
            box(x, y + 0.68 * s, z + h + 0.09, 0.38, 1.04, 0.095, "e9efe3:light")
        # See closeups.py for the paired banners placed on each palm avenue post.
    else:
        cylinder(x, y, z + h - 0.1, 0.18, 0.4, "f3eedb:light", 8, 0.25)
        cylinder(x, y, z + h + 0.3, 0.31, 0.13, "475660", 8, 0.07)


def pool(x, y, r):
    cylinder(x, y, 0.14, r + 0.36, 0.28, "949b9d", 48)
    cylinder(x, y, 0.42, r, 0.1, "287ea1:water", 48)
    ring(x, y, r + 0.35, 0.43, 0.41, "c4b5a1", 0.32)
    ring(x, y, r * 0.69, 0.07, 0.526, "a5d7d6")


def scatter(g, step=7, mode="tree", z=0.13, scale=1):
    if g.is_empty:
        return
    shp.prepare(g)
    x0, y0, x1, y1 = g.bounds
    for u in np.arange(x0, x1, step):
        for v in np.arange(y0, y1, step):
            x = u + rand.uniform(-0.47, 0.47) * step
            y = v + rand.uniform(-0.47, 0.47) * step
            if not shp.contains_xy(g, x, y):
                continue
            r = step * rand.uniform(0.54, 0.94) * scale
            tree(x, y, r, z(x, y) if callable(z) else z, mode=mode)


def bench(x, y, a=0):
    f = frame(x, y, a)
    for b in [-0.81, 0.81]:
        box(*f(b, 0), 0.18, 0.09, 0.55, 0.4, D, a)
    for d in [-0.16, 0, 0.16]:
        box(*f(0, d), 0.57, 2, 0.144, 0.09, "a56239", a)
    box(*f(0, 0.21), 0.6, 2, 0.09, 0.41, "995636", a)


def car(x, y, a, col=None, bus=False):
    f = frame(x, y, a)
    col = col or rand.choice(
        ["d6d9d8", "ecebea", "b8c1c6", "47515e", "465d6d", "274463", "a34233", "ebeee9", "383d44", "f2eee1"]
    )
    l, w, h = (9.35, 2.36, 2.63) if bus else (4.49, 1.82, 1.29)

    def panel(points, c):
        emit([f(l * u, w * v, 0.23 + h * t) for u, v, t in points], [tuple(range(len(points)))], c)

    front = 0.48 if bus else 0.331
    back = -0.482 if bus else -0.41
    y1 = 0.465 if bus else 0.412
    windows = "284052:glass"
    box(x, y, 0.32, l, w, h * 0.51, col, a)
    box(*f(-0.02 * l, 0), 0.246, l * 0.93, w * 1.018, 0.149, "384043", a)
    for s in [-1, 1]:
        x0 = back if s < 0 else front
        x1 = 0.472 * s if bus else (0.19 if s > 0 else -0.29)
        panel([(x0, -0.48, 0.56), (x0, 0.48, 0.56), (x1, y1, 0.933), (x1, -y1, 0.933)], windows)
        topback = -0.472 if bus else -0.29
        topfront = 0.472 if bus else 0.19
        panel(
            [
                (back, 0.48 * s, 0.56),
                (front, 0.48 * s, 0.56),
                (topfront, s * y1, 0.933),
                (topback, s * y1, 0.933),
            ],
            windows,
        )
        for u, v in [(back, topback), (front, topfront)]:
            beam(
                f(l * u, s * 0.48 * w, 0.23 + 0.56 * h), f(l * v, s * y1 * w, 0.23 + 0.933 * h), 0.054, col, 5
            )
        for u in [-0.3, -0.11, 0.08, 0.27] if bus else [-0.073]:
            beam(
                f(u * l, s * 0.48 * w, 0.23 + 0.56 * h),
                f(u * l, s * y1 * w, 0.23 + 0.933 * h),
                0.047,
                "1c2527",
                4,
            )
        box(*f(l * 0.494, w * 0.32 * s), 0.653, 0.09, w * 0.254, 0.156, "e9e3cf:light", a)
        box(*f(l * -0.495, w * 0.36 * s), 0.632, 0.084, w * 0.214, 0.18, "a42520", a)
        for u in [-0.31, 0.31]:
            beam(
                f(l * u, w * 0.533 * s, 0.485),
                f(l * u, w * 0.42 * s, 0.485),
                0.38 if bus else 0.322,
                "202529",
                12,
            )
            beam(
                f(l * u, w * 0.537 * s, 0.485),
                f(l * u, w * 0.524 * s, 0.485),
                0.229 if bus else 0.194,
                "9fa5a6:metal",
                10,
            )
            beam(f(l * u, w * 0.539 * s, 0.485), f(l * u, w * 0.537 * s, 0.485), 0.071, D, 8)
        box(*f(l * 0.21, w * 0.541 * s), 0.881, 0.19, 0.215, 0.148, col, a)
    box(
        *f((topfront + topback) * l / 2, 0),
        0.23 + 0.925 * h,
        l * (topfront - topback + 0.016),
        w * y1 * 2,
        0.081,
        col,
        a,
    )
    box(*f(l * 0.502, 0), 0.481, 0.047, 0.77, 0.24, "141e23", a)
    for s in (-1, 1):
        box(*f(s * l * 0.508, 0), 0.508, 0.038, 0.39, 0.135, "477699", a)
