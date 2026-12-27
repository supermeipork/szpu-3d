"""Terrain beyond the campus edge, based on a ~35 m grid of Mapzen Terrarium heights.
Buildings near the school remain aligned to their common model datum."""

from kit import *
from dem import heights

origins = {"east": (0, 0), "west": (-1390, -390), "north": (-720, 539)}


class Landscape:
    def __init__(self, area, key):
        origin = origins[key]
        self.key = key
        self.lake = rotate(
            translate(geo.areas["r3290940"][0], xoff=-origin[0], yoff=-origin[1]),
            -12 if key == "east" else 0,
            origin=(0, 0),
        )
        # Finer samples near the model, lower density at the horizon.
        step = np.r_[
            np.arange(0, 841, 21),
            np.arange(882, 2100, 42),
            np.arange(2110, 4050, 81),
            np.arange(4070, 7480, 146),
        ]
        xy = self.xy = np.r_[-step[:0:-1], step]
        x, y = np.meshgrid(xy, xy)
        samples = heights(x, y, key)
        pts = shp.points(x, y)
        shore = shp.distance(self.lake.simplify(3), pts)
        edge = shp.distance(area.simplify(3.8), pts)
        blend = np.clip((edge - 92) / 315, 0, 1)
        # Preserve the rise behind the halls north of the field; keep the roads clear.
        if key == "east":
            north = (y + 0.83 * x > 566) & (x > -100)
            blend = np.where(north, np.clip((y + 0.83 * x - 563) / 129, 0, 1), blend)
        blend *= np.clip((shore - 26) / 61, 0, 1)
        high = np.maximum(0, samples - 22) * blend
        # Remove sharp, isolated voids in the source DEM and ease the shore down to a shared waterline.
        fit = np.mean(
            [np.roll(high, (a, b), axis=(0, 1)) for a, b in [(0, 1), (0, -1), (1, 0), (-1, 0)]], axis=0
        )
        self.z = np.where(shore > 24, high * 0.69 + fit * 0.31, -0.63) - 0.28
        self.z = np.where(edge < 18, -0.57, self.z)
        if key == "east":
            roads = [
                rotate(g, -12, origin=(0, 0)).simplify(1.6)
                for _, (g, t) in geo.ways.items()
                if t.get("name") == "沙河西路" and g.distance(area) < 1090
            ]
            loc = shp.distance(unary_union(roads), pts)
            self.z = np.where(loc < 44, -0.52, self.z * np.clip((loc - 44) / 53, 0, 1))
        n = len(xy)
        group("校外地形 · 深圳北部山脊")
        verts = list(zip(x.ravel(), y.ravel(), self.z.ravel()))
        faces = []
        for j in range(n - 1):
            for i in range(n - 1):
                a = j * n + i
                faces.append((a, a + 1, a + n + 1, a + n))
        emit(verts, faces, "416944:hills")
        group("西丽湖水库 · 岸线")
        slab(self.lake.simplify(2.1), 0.69, 0, "33756c:reservoir")

    def surface(self, x, y):
        u, v = [np.searchsorted(self.xy, c) - 1 for c in (x, y)]
        a, b = [(c - self.xy[i]) / (self.xy[i + 1] - self.xy[i]) for c, i in [(x, u), (y, v)]]
        return (1 - b) * ((1 - a) * self.z[v, u] + a * self.z[v, u + 1]) + b * (
            (1 - a) * self.z[v + 1, u] + a * self.z[v + 1, u + 1]
        )

    def woods(self, road):
        group("西丽湖水库 · 岸边山林")
        band = Polygon(
            [
                (-245, 836),
                (60, 527),
                (326, 302),
                (461, 195),
                (670, 279),
                (683, 866),
                (112, 1171),
                (-223, 1198),
            ]
        )
        if self.key != "east":
            return
        g = band.difference(self.lake.buffer(9)).difference(road.buffer(7))
        from garden import scatter

        scatter(g, 18.8, "forest", lambda x, y: max(0, self.surface(x, y)) - 0.82, 1.07)


def earth(area, key):
    group("地形基底")
    slab(area.buffer(15).simplify(0.95), -3.93, 4.01, "789451:grass")
    slab(area.buffer(725).simplify(2.16), -4.95, 4.96, "638147:grass")
    return Landscape(area, key)


def far_woods(terrain, area, contextgeo, road):
    """Curved tree canopies following the sampled ridges."""
    group("校外地形 · 郊野林线")
    if terrain.key != "east":
        return
    forest = (
        area.buffer(1270)
        .difference(area.buffer(206))
        .difference(terrain.lake.buffer(18))
        .difference(unary_union([road.buffer(7), *contextgeo]))
    )
    # The tree geometry already drawn around the reservoir covers this band.
    forest = forest.difference(
        Polygon(
            [
                (-245, 836),
                (60, 527),
                (326, 302),
                (461, 195),
                (670, 279),
                (683, 866),
                (112, 1171),
                (-223, 1198),
            ]
        )
    )
    shp.prepare(forest)
    rng = random.Random(202108)
    for x in np.arange(-1660, 1690, 34):
        for y in np.arange(-1610, 1850, 34):
            i = x + rng.uniform(-14, 14)
            j = y + rng.uniform(-14, 14)
            if not shp.contains_xy(forest, i, j):
                continue
            z = terrain.surface(i, j)
            if z < 8 and rng.random() < 0.42:
                continue
            r = rng.uniform(14, 28)
            from woodland import seed
            seed(i,j,z,r,1.29*r,far=True)
            rng.random()
            rng.random()
            rng.randrange(3)
