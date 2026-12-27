<a href="https://szpus.zhongmengdong.tech/"><picture><source media="(max-width: 640px)" srcset="docs/media/xili-mobile.jpg"><img width="100%" alt="East Lake, two black swans and the Liuyuan towers. Open the interactive SZPU campus." src="docs/media/xili.jpg"></picture></a>

<p align="center">
  <strong><a href="https://szpus.zhongmengdong.tech/">Open the 3D campus</a></strong> ·
  <a href="https://github.com/supermeipork/szpu-3d/releases/latest">Downloads</a> ·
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

## Where shall we meet?

<a href="https://szpus.zhongmengdong.tech/#park=east&view=1"><img width="32%" src="docs/media/gate.jpg" alt="The main gate"></a>
<a href="https://szpus.zhongmengdong.tech/#park=east&view=7"><img width="32%" src="docs/media/towers.jpg" alt="The Liuyuan towers"></a>
<a href="https://szpus.zhongmengdong.tech/#park=east&view=0"><img width="32%" src="docs/media/aerial.jpg" alt="Aerial view of Xili Lake Campus"></a>

- Drag to look around. Pinch or scroll to zoom. Choose a landmark, such as the [front gate](https://szpus.zhongmengdong.tech/#park=east&view=1) or the [clock tower](https://szpus.zhongmengdong.tech/#park=east&view=16). The walking icon takes you to street level. Use the on-screen joystick, arrow keys or WASD to move.
- Both residence walks start as rendered camera moves. Tap to pause, explore one of eight 360° stops and choose **自由走** to continue walking from the same spot. Share copies your current viewpoint.
- The default view is the live 3D scene. Choose **实景视角** to see photographic references and **三维漫游** to return. Overview scenes are also available for Liuxiandong and Guanlongshan.

## Downloads

- **Students and alumni** can take a [walk up to Liuyuan](https://github.com/supermeipork/szpu-3d/releases/latest/download/Xili-Liuyuan.mp4), visit [Junyuan](https://github.com/supermeipork/szpu-3d/releases/latest/download/Xili-Junyuan.mp4), or save a [postcard](docs/SHARE.md). The [press kit](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-Press.zip) includes both videos, print posters, covers and messages in Chinese.
- **Artists** can open the [Xili scene](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-east.blend), [walking cameras](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-Paths.blend) or [storyboard with a soundtrack](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-Film.blend) in Blender 5.2. The storyboard has 12 shots in each of two orientations.
- **Developers** can download the [six base scenes and source data](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-source.zip), [static site](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-web.zip) and [SHA-256 checksums](https://github.com/supermeipork/szpu-3d/releases/latest/download/SHA256SUMS).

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
