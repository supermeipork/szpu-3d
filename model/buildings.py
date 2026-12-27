from kit import *


def edges(poly):
    for g in pieces(poly):
        for r in [g.exterior, *g.interiors]:
            for p, q in zip(r.coords, r.coords[1:]):
                dx = q[0] - p[0]
                dy = q[1] - p[1]
                a = atan2(dy, dx)
                yield p, q, hypot(dx, dy), a, frame(*p, a)


def facade(p, q, floors, floor=3.7, style="class", base=0, tone=None, detail=1):
    length = math.dist(p, q)
    if length < 1:
        return
    angle = atan2(q[1] - p[1], q[0] - p[0])
    f = frame(*p, angle)
    dorm = style in ["dorm", "tower", "hostel", "rose"]
    tower = style == "tower"
    curtain = style in ["glazed", "turquoise", "tower", "slit", "bluewall"]
    hall = style in ["canteen", "band", "blue", "hall", "library", "librarywest"]
    if style in ["blank", "simple"] and length < 3:
        return
    if length < 2.3:
        return
    wide = 3.7 if dorm else 4.1 if style == "class" else 3.25
    bays = max(1, round((length - 1.4) / wide))
    unit = (length - 1.2) / bays

    def panel(x, y, z, w, h, c):
        quad(
            f(x - w * 0.5, -y, z),
            f(x + w * 0.5, -y, z),
            f(x + w * 0.5, -y, z + h),
            f(x - w * 0.5, -y, z + h),
            c,
        )

    def trim(x, y, z, w, d, h, c):
        box(*f(x, -y), z, w, d, h, c, angle)

    if style == "blank":
        return
    if curtain and length > 4 or style == "slit":
        for j in range(floors):
            z = base + j * floor
            panel(length * 0.5, 0.05, z + 0.04, length - 0.55, floor - 0.08, "1d3952:glass")
            for i in range(bays):
                tint = tone or (
                    "28618c"
                    if style in ["glazed", "bluewall"]
                    else "20717c"
                    if style == "turquoise"
                    else "375366"
                )
                c = tinted(tint, rand.uniform(0.76, 1.38)) + ":glass"
                panel(0.6 + unit * (i + 0.5), 0.105, z + 0.25, unit - 0.055, floor - 0.55, c)
                if detail:
                    panel(0.6 + unit * (i + 0.5), 0.14, z + 0.3, 0.045, floor - 0.4, "849ea8")
            if tower or style == "glazed":
                trim(length * 0.5, 0.22, z + floor - 0.32, length, 0.58, 0.35, W)
                if tower:
                    panel(length * 0.5, 0.28, z + 0.06, length - 0.4, 1.09, "687578:glass")
                    trim(length * 0.5, 0.32, z + 1.08, length - 0.4, 0.17, 0.09, "c9d1d0")
            else:
                panel(length * 0.5, 0.15, z + floor - 0.06, length - 0.36, 0.12, "8497a2")
        if tower or style == "slit":
            for b in range(bays + 1):
                trim(0.6 + unit * b, 0.25, base, 0.21 if tower else 0.42, 0.66, floors * floor, W)
            for b in [0, length]:
                trim(b, 0.21, base, 0.84, 0.58, floors * floor + 0.55, W)
        return
    for j in range(floors):
        z = base + j * floor
        if tower:
            continue
        if style in ("class", "band", "blue", "hall", "library", "lab"):
            panel(length * 0.5, 0.042, z + floor - 0.36, length, 0.21, B if style != "blue" else W)
            if detail > 1:
                panel(length * 0.5, 0.046, z + floor - 0.49, length, 0.06, T)
        if dorm and style != "hostel" and length > 12:
            trim(length * 0.5, 0.24, z + 0.03, length - 0.6, 0.58, 0.15, L)
        for i in range(bays):
            u = 0.6 + unit * (i + 0.5)
            ground = j == 0 and abs(i - bays // 2) < 1 and length >= 12 and style != "simple"
            win = unit * (0.95 if hall else 0.73 if dorm else 0.56 if style != "simple" else 0.64)
            wy = z + (0.22 if ground else 0.68 if dorm else 1.06)
            wh = floor - (0.55 if ground else 1.32 if dorm or hall else 1.64)
            c = glass(0.88 if dorm else 1.0)
            if tone:
                c = tinted(tone, rand.uniform(0.76, 1.21)) + ":glass"
            if detail:
                panel(u, 0.075, wy - 0.085, win + 0.19, wh + 0.19, "7b898c" if not hall else "ced7d7")
            panel(u, 0.113, wy, win, wh, c)
            if detail and (win > 1.5 or ground):
                panel(u, 0.138, wy, 0.065, wh, "b5c3c7")
                if detail > 1:
                    panel(u, 0.146, wy + wh * 0.7, win, 0.07, "d2dbd9")
                    if j > 0 and i % 3 == 1 and not hall and not dorm:
                        trim(u + win / 2 + 0.48, 0.23, wy - 0.03, 0.8, 0.39, 0.56, "c1c5c1")
                        panel(u + win / 2 + 0.43, 0.45, wy + 0.04, 0.49, 0.39, "929b9a")
            if style in ["hostel","rose","dorm"] and detail>1:
                # Varied partial curtains behind the cross bars on the small
                # wings. Keep the central light well and the top lights clear.
                xx,yy=f(u,0)
                if length<12 and ((-211<xx<-145 and 173<yy<260) or (0<xx<68 and 242<yy<341)):
                    cloth=random.Random(round(xx*919+yy*1317+wy*831))
                    for sign in (-1,1):
                        if cloth.random()<.29: continue
                        tone0=cloth.choice(['637679','49606a','697a83','8a9191','576577','657073'])
                        width0=win*cloth.uniform(.096,.43)
                        height0=wh*cloth.uniform(.61,.687)
                        for fold in range(8):
                            at=u+sign*(win*.487-(fold+.5)*width0/8)
                            tint=tinted(tone0,cloth.uniform(.9,1.08) if fold%2 else cloth.uniform(.68,.86))
                            panel(at,.119,wy+.685*wh-height0,width0*.126,height0,tint+':glass')
                    for side in (-1,1):
                        trim(u+side*(win*.5+.023),.122,wy-.012,.061,.146,wh+.013,'a5b4b9')
                    trim(u,.175,wy+wh*.701,win,.088,.038,'b4bfc1')
                # Older residence wings: sill return, tinted top light, and
                # the transom above a double sash on the short flanking walls.
                trim(u,.187,wy-.109,win+.212,.354,.098,"c0c7c6")
                trim(u,.116,wy+wh+.044,win+.216,.237,.082,"d2d6d5")
                for side in [-1,1]:
                    panel(u+side*win*.471,.156,wy,.044,wh,"b6bdbd")
                    panel(u+side*win*.301,.158,wy,.035,wh,"bec8c8")
                panel(u,.161,wy+wh*.78,win,.05,"c9ccca")
                panel(u,.134,wy+wh*.81,win-.057,wh*.184,"4d686f:glass")
                if not ground:panel(u,.112,wy+wh+.096,win+.22,.12,"b8bdbe")
            if dorm and length > 12 and style != "hostel":
                panel(u, 0.59, z + 0.21, unit - 0.24, 0.62, "8e9a9c")
                panel(u, 0.61, z + 0.83, unit - 0.22, 0.12, L)
        if hall and length > 10 and style != "librarywest":
            trim(length * 0.5, 0.12, z + floor - 0.66, length, 0.33, 0.10, L)
    if style in ["dorm", "rose"] and length > 12:
        for i in range(bays + 1):
            trim(
                0.6 + i * unit,
                0.36,
                base,
                0.26 if i % 3 else 0.74,
                0.84,
                floors * floor + 0.55,
                W if i % 3 or style != "rose" else "d59078",
            )
    if detail and length > 17 and style not in ["hostel", "simple", "blue"] and not dorm:
        mid = length * 0.5 if bays % 2 else length * 0.5 + unit * 0.5
        trim(mid, 0.88, base + floor - 0.39, 5.25, 2.0, 0.24, "aab8bb")
        for s in [-1, 1]:
            cylinder(*f(mid + s * 2.26, -1.6), base, 0.15, floor - 0.36, L, 8)


def building(g, n, floor=3.65, style="class", wall=W, base=0.05, detail=1, tone=None, roof=True):
    g = g.simplify(0.24, preserve_topology=True)
    h = n * floor
    slab(g, base, h, wall, "8c9394")
    if roof:
        slab(
            g.buffer(0.17, join_style=2).difference(g.buffer(-0.23, join_style=2)),
            base + h - 0.12,
            0.67,
            L,
            W,
        )
        slab(g.buffer(-0.22).difference(g.buffer(-0.74)), base + h + 0.012, 0, "70787a")
        if g.area > 300:
            inset = g.buffer(-3)
            mid = inset.representative_point() if not inset.is_empty else g.representative_point()
            x, y = mid.x, mid.y
            slab(g.intersection(rect(x - 3.5, y - 2.7, x + 3.5, y + 2.7)), base + h, 2.45, L, C)
            if detail:
                for j in range(min(14, int(g.area / 135))):
                    x, y = rand.uniform(g.bounds[0], g.bounds[2]), rand.uniform(g.bounds[1], g.bounds[3])
                    if not inset.contains(Point(x, y)):
                        continue
                    box(x, y, base + h, 1.85, 1.28, 1.15, L)
                    cylinder(x, y, base + h + 1.14, 0.47, 0.05, D, 10)
    for p, q, d, a, f in edges(g):
        sty = style
        if style in ("dorm", "rose", "tower") and d < 9:
            sty = "hostel" if d > 4.5 else "blank"
        if style == "tower" and d < 12:
            sty = "blank"
        if style == "glazed" and d < 14:
            sty = "slit"
        if style == "dorm" and d > 14 and abs(sin(a)) > 0.78:
            sty = "hostel"
        facade(p, q, n, floor, sty, base, tone, detail)


def flats(x, y, z, w, d, h, c, ang=0):
    b = rect(-w / 2, -d / 2, w / 2, d / 2)
    slab(translate(rotate(b, ang, origin=(0, 0), use_radians=True), x, y), z, h, c, D)


def barrel(x, y, width, length, eave, rise, angle=0, col="e4e9e5"):
    f = frame(x, y, angle)

    def p(i, v):
        return f(width * 0.5 * sin(i * pi / 2), v, eave + rise * cos(i * pi / 2))

    for i in range(-14, 14):
        a, b = i / 14, (i + 1) / 14
        quad(p(a, -length * 0.5), p(b, -length * 0.5), p(b, length * 0.5), p(a, length * 0.5), col)
        if i % 2 == 0:
            beam(p(a, -length * 0.5), p(a, length * 0.5), 0.074, C)
        for s in [-1, 1]:
            v = s * length * 0.5
            beam(p(a, v), p(b, v), 0.21, W)
            quad(p(a, v), p(b, v), (*p(b, v)[:2], eave - 0.03), (*p(a, v)[:2], eave - 0.03), "b8c6ca")


def cantilever(x, y, w, d, h, ang=0):
    f = frame(x, y, ang)
    for t in np.linspace(-w / 2, w / 2, max(3, int(w / 3))):
        beam(f(t, -d / 2, h), f(t, d / 2, h), 0.09, W)
    box(x, y, h, w, d, 0.2, "93a8b1:glass", ang)
