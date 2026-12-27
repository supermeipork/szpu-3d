[![回到西丽湖。湖面上游着两只黑天鹅，柳园双塔在树梢上方。点击进入深圳职业技术大学三维校园。](docs/media/xili.jpg)](https://szpus.zhongmengdong.tech/)

<p align="center">
  <strong><a href="https://szpus.zhongmengdong.tech/">进入 3D 校园</a></strong>　·　
  <a href="https://szpus.zhongmengdong.tech/#route=willow">走上柳园</a>　·　
  <a href="https://szpus.zhongmengdong.tech/#route=jun">走上均园</a>　·　
  <a href="https://szpus.zhongmengdong.tech/guide.pdf">八页导览册</a>　·　
  <a href="README.en.md">English</a>
</p>

# 深圳职业技术大学 3D 校园漫游

在东湖边停一会儿，等黑天鹅游过小桥。回宿舍的时候，你走正业路，还是正行路？

这是一份可以在手机和电脑上逛的西丽湖园区三维模型。打开就能俯瞰校园，点一栋楼飞过去，或点行人图标落到地面。找到熟悉的路口，点分享，把你正在看的角度发给同学。

<a href="https://szpus.zhongmengdong.tech/#route=willow"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/media/willow-still.webp"><img width="49%" alt="柳园。沿正业路上坡，转向左边的单车，经过保安亭抵达崇理书院。" src="docs/media/willow.webp"></picture></a>
<a href="https://szpus.zhongmengdong.tech/#route=jun"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/media/jun-still.webp"><img width="49%" alt="均园。沿正行路上坡，经过右边的车列和转角的保安亭，抵达宿舍。" src="docs/media/jun.webp"></picture></a>

| 从坡下出发 | 转头看看单车 | 在保安亭停一下 | 走到楼下 |
| --- | --- | --- | --- |
| **[柳园 · 正业路](https://szpus.zhongmengdong.tech/#route=willow)** | [左边的树荫](https://szpus.zhongmengdong.tech/#around=willow1) | [柳园岗亭](https://szpus.zhongmengdong.tech/#around=willow2) | [崇理书院](https://szpus.zhongmengdong.tech/#around=willow3) |
| **[均园 · 正行路](https://szpus.zhongmengdong.tech/#route=jun)** | [右边的楼下](https://szpus.zhongmengdong.tech/#around=jun1) | [均园岗亭](https://szpus.zhongmengdong.tech/#around=jun2) | [D、E 栋](https://szpus.zhongmengdong.tech/#around=jun3) |

点一下画面可以暂停。沿途有八处 360° 全景，拖动画面环顾，选「自由走」就能从面对的方向继续走。

## 约在哪里见？

- **第一次来**　从[正门](https://szpus.zhongmengdong.tech/#park=east&view=1)认一认拱门，沿中轴找[厚德楼的钟塔](https://szpus.zhongmengdong.tech/#park=east&view=16)。出发前可以把[导览册](https://szpus.zhongmengdong.tech/guide.pdf)存到手机里。
- **刚下课**　去[东湖边](https://szpus.zhongmengdong.tech/#park=east&view=3&mode=walk)看一眼水面，或到[黄昏的柳园双塔](https://szpus.zhongmengdong.tech/#park=east&view=7&time=1)等朋友。
- **毕业以后**　从[晚上的西丽湖](https://szpus.zhongmengdong.tech/#park=east&view=0&time=2)出发，找找当年住的那栋楼。也可以把一张[校园明信片](docs/SHARE.md)发回班群。

## 如果你熟悉这条路

哪一段坡更陡，拐角的树在哪一边？欢迎[补充校园细节](https://github.com/supermeipork/szpu-3d/issues/new?template=campus.yml)。只要地点、面朝的方向和你记得的样子就能帮上忙。请避开人脸、车牌、宿舍内景和个人信息。

## 在本地打开

网页已经包含浏览器使用的模型和纹理。安装 Node.js 22.12 或更新的兼容版本，然后运行

```sh
git clone --depth 1 https://github.com/supermeipork/szpu-3d.git
cd szpu-3d
npm ci
npm run dev
```

浏览器打开终端显示的地址。构建静态网站用 `npm run build`，输出在 `dist/`。

| 想了解什么 | 从这里看 |
| --- | --- |
| 建筑、地形和植被 | [Blender 工程与建模流程](BUILD.md) · [轮廓核对](ALIGNMENT.md) |
| 从影片切换到实时行走 | [路线取样](src/routes.js) · [步行相机](src/ground.js) · [离线镜头](model/trace.py) |
| 浏览器里的校园 | [Three.js 场景](src/world.js) · [地标与相机](src/views.js) · [构建与测试](BUILD.md) |
| 参与改进 | [贡献说明](CONTRIBUTING.md) · [反馈网页问题](https://github.com/supermeipork/szpu-3d/issues/new?template=browser.yml) |

## 画面与来源

本项目由个人独立制作，重点复原西丽湖园区，留仙洞与官龙山提供概览。上方画面来自三维渲染。坡度、岗亭位置、单车排布、立面及绿化含估算，室内未建模。参观与通行请以学校通知和现场标识为准。

实景参考由你主动选择。22 个实景机位保留摄影署名与原图链接，照片版权归各自权利人。地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 提供。[数据摘录](public/data/footprints.zip) · [摄影、材质与字体来源](public/data/sources.txt)
