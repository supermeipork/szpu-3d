"""Recessed balconies and staggered shading decks facing Donghu, from SZPU's Liu Garden panorama."""

from buildings import *


def residence(g, levels):
    from halls import wash
    floor = 3.42
    # A straight block and an angled return. The eastern end of B is stepped down.
    sections = [(g, levels)]
    if levels == 26:
        low = Polygon([(61, 284), (98, 284), (98, 306), (66, 312)])
        sections = [(g.difference(low), levels), (g.intersection(low), levels - 3)]
    for section, n in sections:
        h = floor * n
        slab(section, 0.11, h, "dbdfdd", "909ba2")
        slab(section.buffer(0.1, join_style=2) - section.buffer(-0.34, join_style=2), h + 0.12, 0.69, W)
        inner = section.buffer(-3.6)
        if inner.area > 4:
            p = inner.representative_point()
            slab(section.intersection(rect(p.x - 3, p.y - 4, p.x + 3, p.y + 4)), h + 0.13, 2.87, W, C)
            for i in range(4):
                x = p.x - 1.44 + i
                box(x, p.y, h + 3, 0.89, 1.46, 1.13, D)
                cylinder(x, p.y, h + 4.1, 0.39, 0.18, K, 10)
        for p, q, d, a, f in edges(section):
            if d < 5:
                continue
            if d < 17 or (n == 26 and a > 2.1):
                # Lift lobby and stair windows at the ends.
                if d > 7:
                    facade(p, q, n, floor, "hostel", 0.1, tone="29475b")
                continue
            width = d - 2.25
            cols = max(4, round(width / 3.52))
            span = width / cols

            def pane(x, w, t, bottom, high, c):
                u = x - w * 0.5
                v = x + w * 0.5
                quad(f(u, -t, bottom), f(v, -t, bottom), f(v, -t, bottom + high), f(u, -t, bottom + high), c)

            def bar(x, t, z, w, d, h, c):
                box(*f(x, -t), z, w, d, h, c, a)

            # The room walls sit well behind the outer rail and the vertical dividers.
            for i in range(cols + 1):
                x = 1.08 + span * i
                bar(x, 0.68, 0.17, 0.19, 1.49, h + 0.74, W)
                if not i or i == cols:
                    bar(x, 0.55, 0.16, 0.73, 1.48, h + 1.1, "f9f7ed")
            for j in range(n):
                z = 0.13 + floor * j
                communal = j % 5 in [0, 4] and j > 0
                pane(d * 0.5, width, 0.09, z, floor, "1a3546")
                bar(d / 2, 0.75, z, d + 0.17, 1.67, 0.245, W)
                bar(d / 2, 1.42, z + 1.24, width, 0.16, 0.088, "c7d0d0")
                if communal:
                    pane(d / 2, width, 1.41, z + 0.26, 1.02, "b8c6c7")
                else:
                    pane(d / 2, width, 1.39, z + 0.27, 0.46, "6f8085:glass")
                    for r in range(2):
                        pane(d / 2, width, 1.417, z + 0.8 + 0.24 * r, 0.038, C)
                for i in range(cols):
                    x = 1.08 + span * (i + 0.5)
                    c = tinted(
                        rand.choice(["286599", "347c9c", "355870", "47728f", "43758f", "35678b"]),
                        rand.uniform(0.67, 1.11),
                    )
                    pane(x + 0.31, span * 0.59, 0.16, z + 0.31, 2.64, c + ":glass")
                    pane(x + span * 0.29, span * 0.09, 0.2, z + 0.3, 2.64, "1e3137")
                    pane(x + 0.27, 0.044, 0.23, z + 0.31, 2.6, "94b0b2")
                    pane(x + 0.27, span * 0.62, 0.23, z + 2.45, 0.055, "a6b5b5")
                    if not communal:
                        shade = rand.choice(["c5c0af", "c1bfd0", "e3e7df", "9aa5a6"])
                        bar(x - span * 0.30, 1.04, z + 0.34, 0.74, 0.51, 0.89, shade)
                        pane(x - span * 0.3, 0.56, 1.314, z + 0.47, 0.61, "616d70")
                        for k in range(4):
                            pane(x - span * 0.26, 0.43, 1.324, z + 0.56 + 0.118 * k, 0.026, "aab2b3")
                    if j>=1 and n==26 and abs(a+.739)<.18:
                        # The upper dormitories have working laundry rails
                        # too. Isolate new garments from the courtyard seed.
                        if j>=19:
                            import halls
                            state=halls.rng.getstate()
                            halls.rng.seed(288651+544*j+17*i)
                        wash(f,a,x+.31,-1.11,z+.131,span*.673)
                        if j>=19:
                            halls.rng.setstate(state)
                        count=20 if not communal else 11
                        for k in range(count):
                            pane(x-span*.46+span*.92*k/(count-1),
                                 .028 if not communal else .021,1.465,z+.3,.986,
                                 '303b46' if not communal else '818a8b')
                    if j >= 2 and rand.random() < 0.64:
                        # Small accents inside the recess give each occupied balcony a distinct silhouette.
                        for k in range(rand.randrange(2, 5)):
                            u = x + rand.uniform(-0.61, 0.95)
                            pane(
                                u,
                                rand.uniform(0.19, 0.46),
                                rand.uniform(0.55, 1.16),
                                z + rand.uniform(1.16, 1.87),
                                rand.uniform(0.39, 0.91),
                                rand.choice(
                                    [
                                        "9bc3d1",
                                        "2e435f",
                                        "b5b8af",
                                        "adc5de",
                                        "774449",
                                        "3c4d56",
                                        "36597b",
                                        "e2e6db",
                                        "60707f",
                                    ]
                                ),
                            )
                    if j == 0:
                        bar(x, 0.7, z + 0.06, 0.46, 1.98, floor, W)
            # Rooftop shade screens carried by slim tracks, visible against the skyline.
            bar(d / 2, 0.93, h + 0.14, d + 0.3, 2.77, 0.41, W)
            if d > 24:
                if -.29<a<-.094 and n==24:
                    # Lift overrun and the small dark ventilator at the left
                    # edge of the tall wing in the Donghu photograph.
                    bar(1.83,-1.61,h+.13,4.05,4.77,4.44,'e1e6e2')
                    bar(1.83,-1.61,h+4.529,4.27,4.886,.239,'c5cecf')
                    bar(1.92,.806,h+2.626,1.368,.075,1.218,'29414e')
                    for v in range(6):
                        bar(1.92,.856,h+2.71+v*.18,1.351,.031,.039,'919997')
                for k in range(cols + 1):
                    bar(1.08 + span * k, -0.08, h + 0.23, 0.11, 0.12, 2.93, D)
                for k in range(5):
                    bar(d * 0.5, 1.14 - 1.11 * k, h + 2.92, width, 0.12, 0.115, "a2b3b6")
                for k in range(cols):
                    bar(1.08 + span * (k + 0.5), -1.12, h + 2.83, span - 0.14, 4.5, 0.086, "628598:glass")
            else:
                for k in (1, d - 1):
                    bar(k, 1.08, h + 0.4, 0.39, 0.4, 1.79, W)
                bar(d * 0.5, 1.11, h + 2.08, d, 0.46, 0.31, W)
