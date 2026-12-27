from geo import *
import json, zipfile

features = []
for typ, coll in [("way", ways), ("relation", rels)]:
    for k, (g, t) in coll.items():
        if not any(x in t for x in ["highway", "building", "leisure", "natural", "amenity", "water"]):
            continue
        if not any(a.distance(g) < 600 for _, a in campuses.values()):
            continue
        features.append(
            dict(
                type="Feature",
                geometry=g.__geo_interface__,
                properties=dict(
                    osm=typ + "/" + k.strip("r"),
                    **{
                        key: t[key]
                        for key in [
                            "highway",
                            "building",
                            "building:levels",
                            "leisure",
                            "natural",
                            "amenity",
                            "water",
                            "name",
                            "sport",
                            "layer",
                            "tunnel",
                        ]
                        if key in t
                    },
                ),
            )
        )
Path("public/data").mkdir(exist_ok=True)
with zipfile.ZipFile("public/data/footprints.zip", "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr(
        "NOTICE.txt",
        "© OpenStreetMap contributors. Data licensed under Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright . This extract contains the map geometry in local metres before each park transformation. Coordinates are not longitude and latitude. x=(lon-113.946)*102790, y=(lat-22.59)*110749. East park rotates this frame clockwise 12 degrees. West and north centre at (-1390,-390) and (-720,539).",
    )
    z.writestr(
        "geometry.json", json.dumps(dict(type="FeatureCollection", features=features), ensure_ascii=False)
    )
