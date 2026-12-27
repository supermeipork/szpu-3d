# 西丽湖园区建筑轮廓核对

下表比较 Blender 模型和建模时参考的地图。它衡量两者在平面布局上的一致程度，不能验证现场测量精度、楼高、立面形状或竣工状态。地图本身参与建模，二者并非独立观测。

## 计算方法

选取 [OpenStreetMap 西丽湖园区](https://www.openstreetmap.org/way/303303318) 内有名称、投影面积至少 90 平方米的建筑。厚德楼的南翼圆厅在地图上单列，在模型中与主楼相连，两部分合并为一组。柳园 F、G 栋共用连廊，也合并核对。排除在其他集合中的树木和路灯后，从 Blender 导出的原始 GLB 读取各组表面。将三个顶点都高于各自位置的坡面 4.3 米、平面投影面积超过 0.18 平方米的三角形合并。此方法保留了不少雨棚、连廊和屋顶外挑部分。

中心距离是两个投影面几何中心之间的直线距离，保留一位小数。重叠率为两图形的交集面积除以并集面积。距离显示为 0.0 米表示数值取整后接近零。

|建筑组|地图对象|参考面积（平方米）|模型投影（平方米）|中心距离（米）|重叠率|
|---|---|---:|---:|---:|---:|
|西丽湖园区图书馆|[1118551545](https://www.openstreetmap.org/way/1118551545)|2043|3130|7.3|64.8%|
|日新楼|[1118551543](https://www.openstreetmap.org/way/1118551543)|3979|5491|8.6|70.9%|
|柳园A栋|[1094480235](https://www.openstreetmap.org/way/1094480235)|957|1194|1.2|80.2%|
|均园A栋|[1120956863](https://www.openstreetmap.org/way/1120956863)|905|1120|0.0|80.8%|
|均园E栋|[r14994487](https://www.openstreetmap.org/relation/14994487)|1017|1249|0.4|81.4%|
|均园D栋|[r14994488](https://www.openstreetmap.org/relation/14994488)|1017|1249|0.4|81.4%|
|厚德楼及南翼圆厅|[r14994486](https://www.openstreetmap.org/relation/14994486) + [1120956888](https://www.openstreetmap.org/way/1120956888)|2536|2742|1.4|84.3%|
|柳园E栋|[r14579389](https://www.openstreetmap.org/relation/14579389)|577|681|0.4|84.7%|
|柳园C栋|[r14579387](https://www.openstreetmap.org/relation/14579387)|625|733|0.4|85.3%|
|柳园D栋|[r14579388](https://www.openstreetmap.org/relation/14579388)|625|730|0.4|85.6%|
|南体育馆|[1120956885](https://www.openstreetmap.org/way/1120956885)|1883|2182|0.4|86.3%|
|柳园 F、G 栋及连廊|[1094480243](https://www.openstreetmap.org/way/1094480243) + [1094480244](https://www.openstreetmap.org/way/1094480244)|1567|1798|0.6|87.2%|
|柳园餐厅|[1118551549](https://www.openstreetmap.org/way/1118551549)|2574|2677|1.6|87.5%|
|柳园B栋|[1094480236](https://www.openstreetmap.org/way/1094480236)|1292|1474|1.4|87.6%|
|均园C栋|[1120956861](https://www.openstreetmap.org/way/1120956861)|503|541|0.1|93.0%|
|均园B栋|[1120956862](https://www.openstreetmap.org/way/1120956862)|512|549|0.1|93.2%|
|西丽湖园区体育馆|[1094480245](https://www.openstreetmap.org/way/1094480245)|5342|5726|1.7|93.3%|
|格物园E栋|[1181112190](https://www.openstreetmap.org/way/1181112190)|2316|2432|0.2|95.1%|
|学术交流中心|[1120956902](https://www.openstreetmap.org/way/1120956902)|680|714|0.0|95.2%|
|信息楼|[1118551546](https://www.openstreetmap.org/way/1118551546)|1530|1580|0.0|96.8%|
|格物园C座|[1120956900](https://www.openstreetmap.org/way/1120956900)|2317|2380|0.4|97.4%|
|格物园D座|[1120956899](https://www.openstreetmap.org/way/1120956899)|3106|3183|0.0|97.6%|
|格物园餐厅|[1118551547](https://www.openstreetmap.org/way/1118551547)|2412|2468|0.0|97.7%|
|格物园B座|[1120956894](https://www.openstreetmap.org/way/1120956894)|2042|2083|0.0|98.0%|
|均园餐厅|[1118551544](https://www.openstreetmap.org/way/1118551544)|1433|1459|0.0|98.2%|
|格物园A座|[1120956893](https://www.openstreetmap.org/way/1120956893)|3177|3221|0.0|98.6%|
|物联网研究院|[1120956901](https://www.openstreetmap.org/way/1120956901)|3092|3132|0.0|98.7%|

## 如何解读

图书馆朝大运广场的低层门廊和日新楼弧形连廊使屋顶投影显著大于地图的主体轮廓。相应构件依据[学校公开相册](https://www.szpu.edu.cn/info/1010/20913.htm)里的大运广场、日新楼航拍和楼前照片近似搭建。体育馆和相邻游泳馆使用不同的集合。柳园 A、B 栋的外挑阳台也会增加投影面积。

核对范围不含道路、树木、围墙、体育看台及校外环境。模型将湖区作为高度基准，柳园和均园采用不同的上坡曲线，楼面按各栋首层标高放平。道路坡度、岗亭方位、单车数量均依资料估算，没有现场测量。

执行 `tools/build_model.sh east` 后运行 `.venv/bin/python tools/alignment.py` 可再生成本表。坐标换算见 `tools/geo.py`、`model/campus.py` 与 `public/data/footprints.zip`。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL 1.0。
