[![Two black swans on East Lake with Liuyuan's twin towers in the distance. Open the interactive campus.](docs/media/xili.jpg)](https://szpus.zhongmengdong.tech/)

<p align="center">
  <strong><a href="https://szpus.zhongmengdong.tech/">Open the 3D campus</a></strong> ·
  <a href="https://szpus.zhongmengdong.tech/#route=willow">Liuyuan</a> ·
  <a href="https://szpus.zhongmengdong.tech/#route=jun">Junyuan</a> ·
  <a href="https://szpus.zhongmengdong.tech/guide.pdf">Campus guide (中文)</a> ·
  <a href="README.md">中文</a>
</p>

# Shenzhen Polytechnic University in 3D

Start at [East Lake](https://szpus.zhongmengdong.tech/#park=east&view=3&mode=walk), watch the swans pass, and pick a road back to the dorms. This independent model of Shenzhen Polytechnic University (SZPU) opens in your browser. The main scene is Xili Lake Campus, 西丽湖园区. The on-screen controls are in Chinese.

<a href="https://szpus.zhongmengdong.tech/#route=willow"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/media/willow-still.webp"><img width="49%" alt="Bicycle racks on the left along the walk to Liuyuan." src="docs/media/willow.webp"></picture></a>
<a href="https://szpus.zhongmengdong.tech/#route=jun"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/media/jun-still.webp"><img width="49%" alt="A right-hand row of bikes and the bend by the booth on the way to Junyuan." src="docs/media/jun.webp"></picture></a>

| Walk uphill | Bikes | Gatehouse | Last stop |
| --- | --- | --- | --- |
| [Liuyuan · 柳园](https://szpus.zhongmengdong.tech/#route=willow) | [Under the trees](https://szpus.zhongmengdong.tech/#around=willow1) | [Liuyuan](https://szpus.zhongmengdong.tech/#around=willow2) | [Chongli College](https://szpus.zhongmengdong.tech/#around=willow3) |
| [Junyuan · 均园](https://szpus.zhongmengdong.tech/#route=jun) | [By the building](https://szpus.zhongmengdong.tech/#around=jun1) | [Junyuan](https://szpus.zhongmengdong.tech/#around=jun2) | [Blocks D and E](https://szpus.zhongmengdong.tech/#around=jun3) |

## Finding your way

- Drag to look around. Pinch or scroll to zoom. Choose a landmark, such as the [front gate](https://szpus.zhongmengdong.tech/#park=east&view=1) or the [clock tower](https://szpus.zhongmengdong.tech/#park=east&view=16). The walking icon takes you to street level. Use the on-screen joystick, arrow keys or WASD to move.
- Both residence walks start as rendered camera moves. Tap to pause, explore one of eight 360° stops and choose **自由走** to continue walking from the same spot. Share copies your current viewpoint.
- The default view is the live 3D scene. Choose **实景视角** to see photographic references and **三维漫游** to return. Overview scenes are also available for Liuxiandong and Guanlongshan.

## Run it locally

The repo includes the browser-ready meshes, navigation layers and textures. Use Node.js 22.12 or a newer compatible release.

```sh
git clone --depth 1 https://github.com/supermeipork/szpu-3d.git
cd szpu-3d
npm ci
npm run dev
```

Open the address printed by Vite. Run `npm run build` to create a static site in `dist/`. Blender is only needed to work on the source scenes. The path evaluator in [routes.js](src/routes.js) feeds the [offline cameras](model/trace.py) and the [live walker](src/ground.js). See the [Blender and testing guide](BUILD.md), [geometry comparison](ALIGNMENT.md) and [contribution notes](CONTRIBUTING.md).

## Scope and credits

This is a personal exterior study. Elevations, booths, planting and bicycle placement are estimates. Consult campus signs and university notices for directions and access. Photographs and illustrations have separate rights. The 22 photo references retain photographer credits and links to the originals. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL. [Map extract](public/data/footprints.zip) · [Sources and credits](public/data/sources.txt).
