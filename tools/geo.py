from lxml import etree as et
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
import numpy as np
from pathlib import Path
import math


def tags(o):
    return {c.get("k"): c.get("v") for c in o.iter("tag")}


def xy(lon, lat):
    return ((float(lon) - 113.946) * 102790, (float(lat) - 22.59) * 110749)


def load():
    nodes = {}
    ways = {}
    rels = {}
    for fn in sorted(Path("references").glob("*.osm")):
        e = et.parse(fn.as_posix())
        for n in e.iter("node"):
            nodes[n.get("id")] = xy(n.get("lon"), n.get("lat"))
        for w in e.iter("way"):
            pts = [nodes[n.get("ref")] for n in w.iter("nd")]
            if len(pts) < 2:
                continue
            ways[w.get("id")] = (LineString(pts), tags(w))
        for r in e.iter("relation"):
            t = tags(r)
            if t.get("type") != "multipolygon":
                continue
            rings = [
                [
                    ways[m.get("ref")][0]
                    for m in r.iter("member")
                    if m.get("type") == "way" and m.get("role") == role and m.get("ref") in ways
                ]
                for role in ["outer", "inner"]
            ]
            geo = [unary_union(list(polygonize(ls))) for ls in rings]
            if not geo[0].is_empty:
                rels["r" + r.get("id")] = (geo[0] - geo[1], t)
    return nodes, ways, rels


nodes, ways, rels = load()
areas = {k: (Polygon(g).buffer(0), t) for k, (g, t) in ways.items() if g.is_ring and t}
areas.update(rels)
campuses = {
    t["name"][-6:-3]: (k, g)
    for k, (g, t) in areas.items()
    if "深圳职业技术大学" in t.get("name", "") and t.get("amenity") in ("university", "college")
}
if __name__ == "__main__":
    for k, (g, t) in areas.items():
        if any(x in t.get("name", "") for x in ["职业技术", "东湖", "格物园", "德楼", "西丽湖园区", "溪湖"]):
            print(
                k,
                t.get("name"),
                t.get("amenity"),
                t.get("building"),
                *[round(x) for x in g.bounds],
                round(g.area),
            )
    print(campuses.keys())
