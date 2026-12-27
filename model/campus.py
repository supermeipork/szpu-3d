from sport import *
from terrain import earth, far_woods
import json


def area_map(id, origin=(0, 0), angle=0):
    def local(g):
        return rotate(translate(g, xoff=-origin[0], yoff=-origin[1]), -angle, origin=(0, 0))

    region = geo.campuses[id][1]
    ag = {k: local(g) for k, (g, t) in geo.areas.items() if not g.is_empty and g.centroid.within(region)}
    return local(region), ag, local


def lines(g):
    if g.geom_type == "LineString" and not g.is_empty:
        yield g
    elif hasattr(g, "geoms"):
        for s in g.geoms:
            yield from lines(s)


def roads(area, local, east=False):
    group("道路 · 人行步道")
    limit = area.buffer(570)
    objs = []
    side = []
    walk = []
    markings = []
    center = []
    for k, (g, t) in geo.ways.items():
        hw = t.get("highway", "")
        if (
            hw
            not in [
                "service",
                "residential",
                "unclassified",
                "pedestrian",
                "footway",
                "steps",
                "secondary",
                "primary",
                "primary_link",
                "tertiary",
                "path",
                "trunk",
                "cycleway",
                "living_street",
            ]
            or g.is_ring
        ):
            continue
        if t.get("tunnel") == "yes" or t.get("layer", "0").startswith("-"):
            continue
        path = local(g)
        if not path.intersects(limit):
            continue
        iswalk = hw in ["footway", "steps", "pedestrian", "path", "cycleway"]
        if iswalk and not path.intersects(area):
            continue
        if east and k in [
            "535403494",
            "1118551551",
            "682194885",
            "535403503",
            "682194884",
            "1120956891",
            "1120956870",
            "1120956872",
            "1118393200",
            "1118393202",
            "1118393203",
        ]:
            if k == "535403494":
                path = path.difference(rect(-1000, -500, -220, 474))
            elif k == "1118551551":
                path = path.difference(rect(-1000, -500, -220, 529))
            else:
                continue
        for a in lines(path.intersection(limit)):
            if iswalk:
                walk.append(a.buffer(1.17))
                continue
            w = {
                "primary": 14,
                "secondary": 11,
                "unclassified": 6,
                "service": 5.6,
                "residential": 6,
                "tertiary": 9,
                "trunk": 15,
            }.get(hw, 5)
            if t.get("name") in ["正业路", "正德路", "正行路"]:
                w = 7.86
            if east and k == "682194887":
                w = 6.47
            if east and k in ("682194888","535403494"):
                import residential_streets
                residential_streets.centre_lines[k]=(a,w)
            objs.append(a.buffer(w / 2, quad_segs=4))
            side.append(a.buffer(w / 2 + 1.89, quad_segs=4))
            if w >= 7.6 or (w >= 5.6 and a.length > 74):
                center.append(a)
                for o in [1, -1]:
                    offset = a.offset_curve(o * (w * 0.5 - 0.35))
                    if not offset.is_empty:
                        markings.append(offset.buffer(0.058, cap_style=2))
    if east:
        for y in [-3.48, 14.43]:
            a = LineString([(214, y), (355, y)])
            objs.append(a.buffer(3.96))
            side.append(a.buffer(5.71))
        objs.extend(
            [
                rect(175, -11.77, 228, 20.29),
                rect(315, -7.37, 345, 18.38),
                rect(328, -10, 385, 21),
                Point(208.8, 5.4).buffer(16.2),
            ]
        )
        side.append(rect(173, -13.73, 228, 22.9))
        walk.append(LineString([(16, -68), (16, 50)]).buffer(2.3))
        for y in [-7.2, 0.1, 10.8, 18.1]:
            markings.append(LineString([(226, y), (326, y)]).buffer(0.11))
        # Parking and paths are separate from tree areas.
        parking = rect(87.4, -205, 92.31, -130.76)
        side.extend(
            [
                parking,
                rect(93.7, -204, 97.1, -142.5),
                rect(164, -6.67, 181, 15.56),
                rect(123, -170, 190, -147),
                rect(137, 14, 152, 17.6),
                rect(184, 15.06, 206.85, 20.68),
            ]
        )
        for i in range(15):
            markings.append(
                LineString([(87.72, -204.7 + i * 5.34), (92.15, -204.7 + i * 5.34)]).buffer(0.063)
            )
        # Roadside lane markings and a few vehicles along Shahe West Road.
        group("沙河西路 · 道路标线")
        state = rand.getstate()
        rand.seed(586)
        for k, (g, t) in geo.ways.items():
            if t.get("name") != "沙河西路":
                continue
            path = local(g).intersection(area.buffer(384))
            for l in lines(path):
                if l.length < 44:
                    continue
                for o in [-1, 1]:
                    b = l.offset_curve(1.94 * o)
                    for u in range(3, int(b.length) - 5, 12):
                        line(
                            b.interpolate(u).coords[0], b.interpolate(u + 5).coords[0], 0.156, 0.127, 0.02, L
                        )
                for u in range(13, int(l.length) - 2, 32):
                    v = rand.uniform(-9, 16) + u
                    p = l.interpolate(v)
                    if not (-325 < p.y < 441) or abs(p.y - 5.5) < 26:
                        continue
                    q = l.interpolate(v + 1)
                    a = atan2(q.y - p.y, q.x - p.x)
                    f = frame(p.x, p.y, a)
                    car(*f(0, rand.choice([-3.58, 0, 3.58])), a, bus=rand.random() < 0.074)
        rand.setstate(state)
        group("道路 · 人行步道")
        # Main artery reaches the south gate.
        objs.append(LineString([(105, -244), (106.7, -321)]).buffer(3.85))
    road = unary_union(objs).simplify(0.07)
    sidewalk = unary_union(side + walk).difference(road.buffer(-0.12)).simplify(0.11)
    slab(road, 0.118, 0, "535a60:asphalt")
    slab(sidewalk, 0.16, 0, "bdbab0:paving")
    if markings:
        paint = unary_union(markings)
        if east:
            paint = paint.difference(rect(349, -13, 409, 23))
            # Break the border line where the side road opens into the main road.
            living=rect(-246,136,80,389)
            outside=paint.difference(living)
            inside=paint.intersection(living).difference(road.buffer(-.55))
            # Follow the inside radius at junctions. The offset stripes
            # otherwise cross in an X where the two roads meet at right angles.
            turn=rect(-218,209,-191,229)
            local_paint=road.buffer(-.35,quad_segs=4).boundary.buffer(.058,quad_segs=3)
            inside=inside.difference(turn).union(local_paint.intersection(turn).intersection(inside.buffer(.32)))
            slab(inside,.1205,0,"e2dfd2@edgeline")
            paint=outside
        slab(paint, 0.168, 0, "dedecf")
    for a in center:
        if east and (a.centroid.x > 300 or (a.centroid.y > 325 and a.length > 585)):
            continue
        for u in range(3, int(a.length) - 3, 8):
            p, q = a.interpolate(u), a.interpolate(u + 3.88)
            if east and (348 < p.x < 410 and -14 < p.y < 24):
                continue
            if east and -246<p.x<80 and 136<p.y<389:
                slab(LineString([p,q]).buffer(.066,cap_style=2),.1205,0,'e3ca87@edgeline')
            else: line(p.coords[0], q.coords[0], 0.139, 0.135, 0.014, "e6ce99")
    if east:
        import streetsurface
        streetsurface.fittings(road,sidewalk)
    return road, sidewalk


def east_grounds(ag):
    group("东湖 · 湖心岛与栈道")
    lake = ag["r14579386"]
    slab(lake.buffer(1.1) - lake, 0.105, 0.045, "889485")
    slab(lake, 0.21, 0, "35897b:water")
    slab(lake.buffer(0.72).difference(lake.buffer(0.12)), 0.16, 0.32, "988d7b")
    for i in [(0.8, 112), (10, 121), (9, 129), (4.2, 110.3), (13, 120.3)]:
        tree(*i, 4.01, 0.27, 8.6)
    palm(4, 117, 8.63)

    def bridge(path, w, z=0.76, rise=0, rails=True, col="a4775b"):
        ll = LineString(path)
        count = math.ceil(ll.length / 1.02)
        p0 = None
        for i in range(count):
            a, b = i / count, (i + 1) / count
            p, q = [ll.interpolate(t, normalized=True).coords[0] for t in (a, b)]
            mid = sin((a + b) * pi * 0.5) * rise + z
            ang = atan2(q[1] - p[1], q[0] - p[0])
            line(p, q, mid - 0.27, w, 0.27, tinted(col, rand.uniform(0.9, 1.08)))
            fr = frame(*p, ang)
            for s in [-1, 1]:
                if not i % 3:
                    cylinder(
                        *fr(0, w * s * 0.45), 0.09, 0.109, mid + 0.85, "704d36" if col != "ffffff" else W, 6
                    )
                if rails:
                    beam(
                        fr(0, w * s * 0.45, mid + 0.86),
                        fr(math.dist(p, q), w * s * 0.45, mid + 0.86),
                        0.057,
                        col,
                    )
                    beam(
                        fr(0, w * s * 0.45, mid + 0.43),
                        fr(math.dist(p, q), w * s * 0.45, mid + 0.43),
                        0.043,
                        col,
                    )

    bridge(
        [
            (-5.3, 165),
            (-0.5, 159.1),
            (4.7, 166.4),
            (10.8, 167.1),
            (20.4, 157.32),
            (27.6, 157.81),
            (36.5, 163),
        ],
        2.04,
        0.54,
        0,
        True,
    )
    bridge([(-11.05, 108.1), (0.45, 110.71)], 2.51, 0.46, 1.18, True, "ffffff")
    bridge([(-9.2, 222.4), (17.6, 231.4)], 2.09, 0.46, 0.44, True)
    for y in [110, 115, 123]:
        bench(10 + (y - 110) * 0.39, y, -1.1)
    for x, y in [(26, 99), (27, 136), (14, 182), (-9, 249)]:
        cylinder(x, y, 0.176, 1.69, 0.215, "66843c", 14)
        for i in range(6):
            sphere(x + cos(i), y + sin(i), 0.47, 0.45, "79a54b", 1, 0.66, 6)
    # A short boardwalk and lakeside lamps.
    for i in range(11):
        lamp(60.48 - i * 3.68, 110.5 + i * 9.99, 3.33)
    group("大运广场 · 草坪步道")
    p = rect(109.8, -142.5, 198.2, -55.9)
    slab(p.buffer(5.1) - p, 0.17, 0, "ded6ca:paving")
    slab(p, 0.192, 0, "86ab51:grass")
    lawn = ag["1081126204"]
    slab(lawn.buffer(1.7) - lawn, 0.182, 0, "dedad1")
    slab(lawn, 0.193, 0, "87ad55:grass")
    for x in [27, 81]:
        for y in [-5, 22]:
            box(x, y, 0.17, 0.1, 4, 0.094, W)
            beam((x, y, 0.22), (x, y, 2.39), 0.05, W)
        for y in [1, 12]:
            palm(x, y, 10.11)
    for y in [3, 23]:
        for x in [31.2, 74.7]:
            for d in [-2.5, 2.5]:
                cylinder(x, y + d, 0.16, 0.069, 2.23, L)
            box(x, y, 2.39, 0.12, 5.21, 0.11, L)
    grass = ag["1425173593"]
    slab(grass.buffer(6.45) - grass, 0.228, 0, "e2dbd0:paving")
    slab(grass, 0.241, 0, "83a750:grass")
    for j in range(8):
        u = 87.8 + j * 2.79
        box(u, -81, 0.17, 1.09, 5.81, 0.038, W)
    for j in range(8):
        box(98.61, -44 - j * 1.04, 0.183, 7.89, 0.53, 0.031, L)
    for j in range(4):
        lamp(82, -121 + j * 9.61, 3.7)
        bench(105, -121 + j * 12, pi / 2)
    group("南门 · 正业路")
    for x in [96.1, 117]:
        box(x, -305.1, 0.13, 5.64, 4.71, 3.71, L)
        box(x, -307.5, 1.43, 4.86, 0.12, 1.6, "32586b:glass")
        box(x, -305.1, 3.82, 6.21, 5.29, 0.46, D)
    box(106.5, -305.1, 4.26, 28.54, 4.86, 0.71, C)
    for i in range(9):
        box(100.5 + i * 1.44, -310, 0.19, 0.72, 4.4, 0.035, W)
    return [p.buffer(4.9), lawn.buffer(1), grass.buffer(7), lake.buffer(2)]


def east_misc(ag):
    for k, g in ag.items():
        t = geo.areas[k][1]
        name = t.get("name", "")
        if not t.get("building") or k in [
            "r14994486",
            "1118551543",
            "1118551545",
            "1120956888",
            "1171659307",
            "1181112190",
            "1094480245",
            "1094480248",
            "1094480235",
            "1094480236",
            "1118551549",
            "1123286424",
        ]:
            continue
        if g.area < 75:
            continue
        if k.startswith("112328"):
            group("北侧建筑与温室")
            building(g, 1 if g.area < 351 else 2, 3.85, "simple", "c6cfcb", detail=0, roof=False)
            continue
        group("建筑 · " + (name or "南侧建筑"))
        if t.get("building") == "dormitory":
            if grades.enabled and name in ("柳园F栋","柳园G栋","均园D栋","均园E栋"):
                import halls
                if name.startswith("均园"): halls.junyuan(g,name)
                elif name=="柳园F栋": halls.willow()
                continue
            building(g, 8 if "柳园" in name else 7, 3.43, "rose" if "柳园" in name else "dorm", W, detail=2)
            if "柳园" in name:
                x, y = g.representative_point().coords[0]
                box(x, y, 27.48, 5.39, 4, 2.41, L)
                if k in ["r14579387", "r14579388", "r14579389"]:
                    for p, q, d, a, f in edges(g):
                        if not -0.21 < a < -0.11:
                            continue
                        import gables
                        if 3.04 < d < 3.69:
                            gables.return_bay(f,a,d)
                        if not 6 < d < 7.1:
                            continue
                        gables.arch(f,a,d)
                        for j in range(8):
                            box(*f(d / 2, -0.31), j * 3.43 + 0.18, d - 0.04, 1.34, 0.21, L, a)
                            box(*f(d / 2, -0.9), j * 3.43 + 0.31, d - 0.14, 0.18, 0.91, "c26c4d", a)
                            box(*f(d / 2, -0.98), j * 3.43 + 1.31, d, 0.11, 0.068, W, a)
                            if j>0:
                                from halls import wash
                                for u in [1.78,4.77]:
                                    wash(f,a,u,-.712,j*3.43+.336,2.537)
                                for u in [1.431,d-1.45]:
                                    box(*f(u,-1.032),j*3.43+.326,1.64,.098,.87,"d47a51",a)
                                    for i in range(4):
                                        box(*f(u,-1.089),j*3.43+.408+i*.173,1.62,.017,.029,"cd6e47",a)
                            for m in range(5):
                                box(*f(0.82 + m * 1.19, -0.98), j * 3.43 + 1.2, 0.04, 0.042, 0.35, L, a)
                        for u in [0, d]:
                            box(*f(u, -0.41), 0.19, 0.69, 1.52, 27.68, W, a)
                        box(*f(d / 2, 1.04), 27.52, d + 0.65, 4.86, 0.33, C, a)
        elif k == "1120956901":
            building(g, 6, 3.75, "class", detail=1)
        elif k == "1120956902":
            building(g, 6, 3.6, "band", detail=1)
        elif name == "均园餐厅":
            building(g, 4, 3.81, "turquoise", detail=1)
            for x, y in [(-11, 18), (-10, 1)]:
                cylinder(x, y, 0.15, 3.4, 16.5, L, 14)
        elif name == "南体育馆":
            building(g, 3, 4.24, "hall", detail=1)
            barrel(280, -214, 32, 68, 12.88, 5.3, radians(2))
        elif k == "1425173596":
            building(g, 20, 3.24, "tower", L, detail=1)
        elif "格物园" in name:
            n = {"A": 5, "B": 7, "C": 5, "D": 5}.get(name[3], 4)
            building(g, n, 3.84, "lab" if n != 4 else "canteen", detail=1)
        else:
            building(g, 5, 3.79, "band", detail=1)
    group("通勤 · 车辆与街灯")
    for i in range(14):
        car(89.6 - i * 0.03, -201.95 + i * 5.33, pi / 2)
    for x, y, a in [
        (104, -168, -1.55),
        (94, -125, 1.55),
        (104, -55, -1.57),
        (98, 3, -1.55),
        (58, 152, 1.91),
        (22, 235, -1.27),
        (153, 59, 0),
        (-42, 69, 0.54),
        (-157, 430, 1.45),
        (209, -212, -pi / 2),
        (343, -128, pi / 2),
    ]:
        car(x, y, a)
    for u in range(11):
        lamp(104.7, -228 + u * 23)
    for u in range(6):
        lamp(25 + u * 28, 58)


def greenzones(ag, area):
    fixed = [
        rect(169, -14, 400, 23),
        rect(81, -81, 268, -8),
        rect(45, -145, 89, -58),
        rect(82, -157, 215, -33),
        rect(214, -284, 309, -126),
        rect(170, -96, 204, 34),
        rect(117, -40, 189, 29),
        rect(-20, -139, 35, -79),
        rect(91, -320, 121, -217),
        rect(85, -213, 97, -131),
        rect(-176, 356, -66, 492),
        rect(-390, 451, -289, 530),
        rect(-18, 44, 55, 68),
        rect(-152, 390, -76, 480),
    ]
    fixed.append(LineString([(-242, 353), (-228, 435)]).buffer(55))
    fixed.append(rect(-170, 356, -63, 396))
    fixed.append(rect(206, -142, 251, -52))
    fixed.append(
        Polygon(
            [
                frame(-234.8, 394.1, radians(-9.4))(u, v)
                for u, v in [(-76, -55), (-43, -55), (-43, 55), (-76, 55)]
            ]
        )
    )
    fixed.append(rect(119, -177, 194, -144))
    fixed.append(rect(136, -251, 193, -204))
    return fixed


def context(area, local, east=False):
    group("周边 · 城市体量")
    contextgeo = []
    occupied = area.buffer(8)
    threshold = area.buffer(368)
    for k, (g, t) in geo.areas.items():
        if not t.get("building") or g.area < 80:
            continue
        geom = local(g)
        if not threshold.intersects(geom) or occupied.intersects(geom):
            continue
        n = (
            min(34, int(float(t["building:levels"])))
            if t.get("building:levels", "").isdigit()
            else rand.randint(5, 12)
        )
        contextgeo.append(geom)
        core = geom.simplify(0.52)
        color = rand.choice(["cbc2b3", "dcdedb", "b7c5cf", "d7c7b2", "b8af9d", "cbc8bd", "a0b3b8"])
        if n > 28:
            color = "b09987"
        slab(core, -0.35, n * 3.1, color + ":city", "949791:cityroof")
        if east and geom.distance(area) < 200:
            h = n * 3.1 - 0.35
            slab(
                core.buffer(0.1, join_style=2) - core.buffer(-0.28, join_style=2), h, 0.69, "c5c4ba:cityroof"
            )
            p = core.representative_point()
            slab(core.intersection(rect(p.x - 3.6, p.y - 3, p.x + 3.6, p.y + 3)), h, 2.95, "c5bfb8:cityroof")
            # Vertical ribs catch different amounts of light across the nearby apartment blocks.
            for p, q, d, a, f in edges(core):
                if d < 14:
                    continue
                if n > 18:
                    for j in range(1, round(d / 4)):
                        box(*f(4 * j, -0.4), 0.1, 0.73, 1.24, h + 0.47, "dad0be:cityroof", a)
                    for j in range(0, n, 2):
                        box(*f(d / 2, -0.17), 2.81 + 3.1 * j, d, 0.78, 0.27, "e2d9c6:cityroof", a)
    # Only the outlying, unmapped skyline uses estimated envelopes.
    if east:
        for j in range(112):
            a = rand.uniform(2.52, 5.74)
            r = rand.uniform(637, 930)
            x, y = r * cos(a), r * sin(a)
            if any(g.distance(Point(x, y)) < 26 for g in contextgeo) or x < 0 and y > 215:
                continue
            box(
                x,
                y,
                -1,
                rand.uniform(21, 49),
                rand.uniform(20, 49),
                rand.uniform(28, 166),
                rand.choice(["869ba7", "8699ae", "979eaf", "c6cbc8"]) + ":city",
                rand.uniform(-0.18, 0.21),
            )
    return contextgeo


def green(area, ag, road, side, extra, contextgeo):
    group("景观 · 行道树与山林")
    buildings = [g for k, g in ag.items() if "building" in geo.areas[k][1] or "leisure" in geo.areas[k][1]]
    planting = (
        area.buffer(-2)
        .difference(unary_union([*extra, *buildings, road.buffer(2.4), side]))
        .buffer(-1.35)
        .simplify(0.62)
    )
    # Street canopy follows the road geometry
    pts = []
    for a in [
        LineString([(93, -285), (92, -50), (90, 46), (25, 231)]),
        LineString([(107, -258), (107, -98), (105, 29), (99, 59)]),
        LineString([(-8, 58), (179, 58)]),
        LineString([(52, 68), (196, 70)]),
        LineString([(113, -147), (128, -147)]),
    ]:
        for u in np.arange(0, a.length, 8.6):
            p = a.interpolate(u)
            if road.contains(p) or rect(93, -147, 112, -68).contains(p):
                continue
            if any(g.buffer(2).contains(p) for g in buildings):
                continue
            tree(p.x, p.y, rand.uniform(3.3, 5.22), 0.16, rand.uniform(8.25, 11.94))
            pts.append(p.buffer(4))
    dense = unary_union(
        [
            rect(-121, 114, 1, 266),
            rect(103, 66, 365, 352),
            rect(235, -135, 358, -10),
            rect(-382, 500, -63, 610),
            rect(-116, -14, -55, 72),
        ]
    )
    forest = planting.intersection(dense)
    scatter(forest, 7.55, "tree", 0.14, 1.15)
    scatter(planting.difference(dense).difference(unary_union(pts)), 8.75, "tree", 0.14, 0.75)
    fringe = (
        area.buffer(238)
        .difference(area.buffer(6))
        .difference(unary_union(contextgeo + [road.buffer(4), side]))
    )
    scatter(fringe, 14.5, "forest", 0.06, 0.78)


def east():
    area, ag, local = area_map("西丽湖", angle=12)
    import waterfront, dining
    ag['1118551549']=dining.footprint(ag['1118551549'])
    lakeOutline=ag['r14579386']
    ag['r14579386']=waterfront.shore(lakeOutline)
    terrain = earth(area, "east")
    other = context(area, local, True)
    road, side = roads(area, local, True)
    terrain.woods(road)
    far_woods(terrain, area, other, road)
    extra = east_grounds(ag)
    extra[-1] = lakeOutline.buffer(2)  # keep the established grove distribution
    flush()
    entrance()
    houde()
    rixin()
    square()
    flush()
    sports(ag)
    gewu(ag)
    liuyuan(ag,road)
    flush()
    east_misc(ag)
    flush()
    from details import additions

    additions(ag)
    flush()
    from closeups import add_closeups

    add_closeups(ag)
    flush()
    import residential_streets
    extra += residential_streets.build(ag,road)
    extra.extend(dining.clearings())
    green(area, ag, road, side, extra + greenzones(ag, area), other)
    flush()
    from sculpture import verge

    verge()
    from shade_trees import junyuan
    junyuan()
    waterfront.build(road,side,ag)
    return area, ag, road, side
