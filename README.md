# 深圳职业技术大学 3D 校园漫游

[![西丽湖园区的三维全景，点击进入漫游](public/photos/east0.webp)](https://szpus.zhongmengdong.tech/)

[进入西丽湖](https://szpus.zhongmengdong.tech/) · [走上柳园](https://szpus.zhongmengdong.tech/#route=willow) · [走上均园](https://szpus.zhongmengdong.tech/#route=jun) · [查看导览册](public/guide.pdf) · [模型与构建指南](BUILD.md)

从正门出发，沿正德路走到钟塔。过了东湖，往宿舍走，坡道两边停着一排排自行车。你会在第一个路口转弯，还是一直走到保安亭？

An independent, browser-based 3D tour of Shenzhen Polytechnic University. Explore Xili Lake Campus, follow the paths to the dormitories, or switch from an aerial view to a walk at street level.

## 先逛哪一段

- [到东湖看黑天鹅](https://szpus.zhongmengdong.tech/#park=east&view=3)。在三维校园里拖动旋转，滚轮或双指缩放，点行人图标进入地面视角。
- [从柳园岗亭环顾](https://szpus.zhongmengdong.tech/#around=willow2)。拖动画面转身，也可以在当前位置接着走。
- [从均园坡顶看宿舍](https://szpus.zhongmengdong.tech/#around=jun3)。把喜欢的角度分享给同学，他们也能从这里出发。

## 本地运行

网页已包含可直接浏览的场景，只需 Node.js 22 和 npm。

```sh
git clone --depth 1 https://github.com/supermeipork/szpu-3d.git
cd szpu-3d
npm ci
npm run dev
```

用浏览器打开终端显示的地址。运行 `npm run build` 后可将 `dist/` 发布为静态站点。详见[建模、渲染与测试](BUILD.md)。

这是独立制作的校园外景重建。坡度、岗亭和单车排布含估算。实景由访客选择查看，保留摄影署名和校方原图链接。地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。[完整来源](public/data/sources.txt)
