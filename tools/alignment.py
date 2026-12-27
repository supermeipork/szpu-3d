"""Compare the actual Blender export with the source polygons. This is NOT a survey."""

import json, struct
from pathlib import Path
import numpy as np
import shapely as shp
from shapely.affinity import rotate
from geo import areas, campuses
import sys
sys.path.insert(0,str(Path("model").resolve()))
from grades import value

# Orthographic projection from triangle surfaces above the main entrances.
data = Path("build/east.glb").read_bytes()
n = struct.unpack_from("<I", data, 12)[0]
doc = json.loads(data[20 : 20 + n])


def array(index):
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    return np.frombuffer(
        data,
        dtype=dtype,
        count=a["count"] * (3 if a["type"] == "VEC3" else 1),
        offset=28 + n + v["byteOffset"] + a.get("byteOffset", 0),
    ).reshape((-1, 3))


custom = {
    "r14994486": ["03 厚德楼", "04 厚德楼", "厚德楼 ·"],
    "1118551543": ["05 日新楼", "日新楼 ·"],
    "1118551545": ["08 西丽湖园区图书馆", "图书馆 ·"],
    "1094480235": ["14 柳园 A"],
    "1094480236": ["14 柳园 B","柳园 · B 栋端墙"],
    "1094480243": ["柳园 · F G 两翼", "柳园 · F 栋阳台与逃生楼梯", "柳园 · G 栋阳台",
                   "柳园 · 六层开敞连廊", "柳园 · 水木书院", "柳园 · 屋面楼梯间"],
    "1094480245": ["12 体育馆"],
    "1181112190": ["13 格物园 E"],
    "1118551549": ["15 柳园餐厅", "柳园餐厅 ·", "柳园 · 餐厅"],
}
results = []
region = campuses["西丽湖"][1]
for key, (shape, tags) in areas.items():
    if "building" not in tags or "name" not in tags or not shape.centroid.within(region) or shape.area < 90:
        continue
    if key in ("1120956888","1094480244"):
        continue
    if key == "r14994486":
        # The south rotunda and its covered connector share one Blender assembly with Houde.
        shape = shape.union(areas["1120956888"][0])
    if key=="1094480243":
        shape=shape.union(areas["1094480244"][0])
    prefixes = custom.get(key, ["建筑 · " + tags["name"] + " ·",tags["name"]+" ·"])
    intended = rotate(shape, -12, origin=(0, 0))
    faces = []
    for mesh in doc["meshes"]:
        if not mesh["name"].startswith(tuple(prefixes)):
            continue
        for p in mesh["primitives"]:
            material = doc["materials"][p["material"]]["name"]
            if material.startswith("crown") or material in ("palm", "light"):
                continue
            pts = array(p["attributes"]["POSITION"])
            tri = pts[array(p["indices"])]
            relative=pts[:,1]-value(pts[:,0],-pts[:,2])
            tri = tri[relative[array(p["indices"])].min(axis=1) >= 4.3, :]
            if len(tri) == 0:
                continue
            polys = shp.polygons(tri[:, :, [0, 2]] * np.array([1, -1]))
            faces.extend(polys[shp.area(polys) > 0.18])
    if not faces:
        raise RuntimeError("No comparable group for " + key + " " + tags["name"])
    projected = shp.union_all(faces, grid_size=0.02).buffer(0.05).buffer(-0.05)
    common = intended.intersection(projected)
    row = {
        "name": {"r14994486":"厚德楼及南翼圆厅","1094480243":"柳园 F、G 栋及连廊"}.get(key,tags["name"]),
        "source": {"r14994486":"r14994486 + 1120956888","1094480243":"1094480243 + 1094480244"}.get(key,key),
        "source_m2": round(intended.area, 2),
        "plan_m2": round(projected.area, 2),
        "center_delta_m": round(projected.centroid.distance(intended.centroid), 2),
        "x_delta": round(intended.centroid.x - projected.centroid.x, 2),
        "y_delta": round(intended.centroid.y - projected.centroid.y, 2),
        "iou": round(common.area / (intended.area + projected.area - common.area), 3),
    }
    print(row["name"], row["center_delta_m"], row["iou"], row["x_delta"], row["y_delta"], flush=True)
    results.append(row)
Path("build/alignment.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
print("Matched", len(results), "median distance", np.median([r["center_delta_m"] for r in results]))
lines = [
    "# 西丽湖园区建筑轮廓核对",
    "",
    "下表比较 Blender 模型和建模时参考的地图。它衡量两者在平面布局上的一致程度，不能验证现场测量精度、楼高、立面形状或竣工状态。地图本身参与建模，二者并非独立观测。",
    "",
    "## 计算方法",
    "",
    "选取 [OpenStreetMap 西丽湖园区](https://www.openstreetmap.org/way/303303318) 内有名称、投影面积至少 90 平方米的建筑。厚德楼的南翼圆厅在地图上单列，在模型中与主楼相连，两部分合并为一组。柳园 F、G 栋共用连廊，也合并核对。排除在其他集合中的树木和路灯后，从 Blender 导出的原始 GLB 读取各组表面。将三个顶点都高于各自位置的坡面 4.3 米、平面投影面积超过 0.18 平方米的三角形合并。此方法保留了不少雨棚、连廊和屋顶外挑部分。",
    "",
    "中心距离是两个投影面几何中心之间的直线距离，保留一位小数。重叠率为两图形的交集面积除以并集面积。距离显示为 0.0 米表示数值取整后接近零。",
    "",
    "|建筑组|地图对象|参考面积（平方米）|模型投影（平方米）|中心距离（米）|重叠率|",
    "|---|---|---:|---:|---:|---:|",
]


def source_link(s):
    kind = "relation" if s.startswith("r") else "way"
    return f"[{s}](https://www.openstreetmap.org/{kind}/{s.lstrip('r')})"


for row in sorted(results, key=lambda r: r["iou"]):
    links = " + ".join(source_link(s) for s in row["source"].split(" + "))
    lines.append(
        f"|{row['name']}|{links}|{row['source_m2']:.0f}|{row['plan_m2']:.0f}|{row['center_delta_m']:.1f}|{row['iou']:.1%}|"
    )
lines += [
    "",
    "## 如何解读",
    "",
    "图书馆朝大运广场的低层门廊和日新楼弧形连廊使屋顶投影显著大于地图的主体轮廓。相应构件依据[学校公开相册](https://www.szpu.edu.cn/info/1010/20913.htm)里的大运广场、日新楼航拍和楼前照片近似搭建。体育馆和相邻游泳馆使用不同的集合。柳园 A、B 栋的外挑阳台也会增加投影面积。",
    "",
    "核对范围不含道路、树木、围墙、体育看台及校外环境。模型将湖区作为高度基准，柳园和均园采用不同的上坡曲线，楼面按各栋首层标高放平。道路坡度、岗亭方位、单车数量均依资料估算，没有现场测量。",
    "",
    "执行 `tools/build_model.sh east` 后运行 `.venv/bin/python tools/alignment.py` 可再生成本表。坐标换算见 `tools/geo.py`、`model/campus.py` 与 `public/data/footprints.zip`。",
    "",
    "地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL 1.0。",
    "",
]
Path("ALIGNMENT.md").write_text("\n".join(lines))
