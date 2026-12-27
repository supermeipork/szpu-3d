# 从三维漫游到 Blender 工程

[打开校园](https://szpus.zhongmengdong.tech/) · [八页导览册](https://szpus.zhongmengdong.tech/guide.pdf) · [摄影署名、地图与材质来源](public/data/sources.txt)

西丽湖园区是本项目的重点。首页默认进入西丽湖三维全景。拖动旋转，滚轮或双指缩放，点地标可前往相应位置。需要照片参考时，点顶部「实景视角」，再点「三维漫游」可回到模型。分享链接保留指定的模式和机位。这是一份独立制作的校园外景重建。

## 先走两条宿舍路

| 路线 | 从坡下出发 | 自行车区 | 保安亭 | 楼前 | 同机位对照 |
| --- | --- | --- | --- | --- | --- |
| 柳园 | [正业路](https://szpus.zhongmengdong.tech/#route=willow) | [看车列](https://szpus.zhongmengdong.tech/#around=willow1) | [向右看](https://szpus.zhongmengdong.tech/#around=willow2) | [崇理书院](https://szpus.zhongmengdong.tech/#around=willow3) | [题字与连廊](https://szpus.zhongmengdong.tech/#match=chongli) · [F、G 栋](https://szpus.zhongmengdong.tech/#match=willow) |
| 均园 | [正行路](https://szpus.zhongmengdong.tech/#route=jun) | [看车列](https://szpus.zhongmengdong.tech/#around=jun1) | [看转角](https://szpus.zhongmengdong.tech/#around=jun2) | [D、E 栋](https://szpus.zhongmengdong.tech/#around=jun3) | [E 栋山墙](https://szpus.zhongmengdong.tech/#match=jun) |

- **跟随路线**　点画面可暂停，拖动进度条移动。沿途的八个停靠点可进入 360° 全景。每个站点的朝向和相机坐标都取自对应视频帧。选择「自由走」可保留当前的位置、朝向和缩放比例，接着在模型中行走。
- **查看沿途细节**　环顾时拖动画面转头，双指或滚轮缩放，按 Home 复位。正面视野按设备能力补充一张同机位的 2560 × 1920 透视渲染。使用节省流量模式或显存受限时可继续浏览轻量全景。
- **宿舍夜景**　从[柳园保安亭](https://szpus.zhongmengdong.tech/#park=east&view=20&time=2&mode=walk&at=29.264749,284.584408,-1.283728,0.032079&zoom=0.95238)或[均园保安亭](https://szpus.zhongmengdong.tech/#park=east&view=21&time=2&mode=walk&at=-204.949175,219.15237,-0.536876,0.071998&zoom=0.95238)进入地面视角。右上角可切换白天、黄昏和夜晚。路线影片和环顾全景固定在日间。
- **实景视角**　22 个机位保留摄影者和原图链接。照片投到由单张照片估算深度的网格上，适合小范围改变视角。移动到遮挡边缘时可能拉伸，复位可回到原始构图。
- **同机位对照**　可在正门、柳园院落、均园 E 栋、柳园双塔和崇理书院拖动分界线。左侧显示校方照片，右侧为独立的 Blender Cycles 渲染。使用方向键可移动分界线，滚轮或双指可放大细节。
- **三维漫游**　点地标、缩略图或地图切换镜头。拖动旋转，右键或双指平移，滚轮或捏合缩放。步行时用摇杆、方向键或 WASD 移动，Shift 加速。拖动画面环顾，双指、滚轮或加减键可调整视野，按 Home 恢复常规视角。按 Esc 可退出当前视图。分享链接保留当前场景、进度或观看方向。
- **设备支持**　浏览器启用 WebGL 2 后可自由移动。三维功能不可用时仍可打开模型预览、实景图、视频和导览册。减少动态效果选项会简化过渡。

## 依据与精度

两片宿舍的上坡、集中停车和安保亭来自使用者的现场描述。校方的[园区照片](https://www.szpu.edu.cn/info/1010/20913.htm)、[柳园介绍](https://www.szpu.edu.cn/info/1422/23031.htm)、[均园介绍](https://www.szpu.edu.cn/info/1422/23032.htm)、[宿舍分布](https://xsc.szpu.edu.cn/info/1019/1451.htm)和[地理信息平台](https://gis.szpu.edu.cn/)用于辨认楼号、窗格、阳台、连廊和大致位置。资料拍摄时间各异，网页也收录了 20 个校方全景入口。校方照片的著作权归相应权利人所有。

| 模型内的量 | 柳园 | 均园 |
| --- | ---: | ---: |
| 路线长度 | 约 51 米 | 约 70 米 |
| 步行地表起终点高差 | 约 4.15 米 | 约 2.25 米 |
| 自行车数量 | 114 辆 | 122 辆 |
| 路线帧数 | 566 | 672 |

坡度取自局部地形曲线，轨迹相机按眼高 1.66 米平滑取样。实时导览与 Blender 都按沿途前后 0.88 米内的 17 个位置计算眼高。自由步行时以三次样条平滑跨越路沿的镜头运动，碰撞检测仍按原始地形判断。地表和镜头端点读数会有几厘米差别。岗亭外观与具体方位、单车数量和停车排布、植被、晾晒物、局部楼高及部分立面均为估计。没有现场测绘、连续多视角原片或点云，无法证明与现状逐点相同。请以学校公布的信息和现场标识为准。

柳园双塔夜间的明暗关系参考[2021 年西丽湖 A、B 栋亮灯照片](https://www.sohu.com/a/471544236_121124337)。网页按窗格几何生成固定的灯光分布，仅为模拟，不反映寝室使用情况。各灯具的功率、色温及开关状态均未测量。

建筑和道路依据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的数据与公开照片调整。西丽湖使用米制局部坐标，参考原点为东经 113.946 度、北纬 22.59 度，绕竖轴旋转 −12°。另两个园区采用各自的原点。[地图摘录](public/data/footprints.zip)按 ODbL 1.0 提供。[建筑轮廓核对表](ALIGNMENT.md)比较模型和参考底图的投影，结果衡量两者的一致程度。底图本身参与建模，无法替代独立的实地精度验证。

## Blender 工程与交付物

Git 仓库包含完整网页、建模脚本和网页所需的资源。要编辑 Blender 场景，请从[发行页](https://github.com/supermeipork/szpu-3d/releases/latest)下载 [SZPU-source.zip](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-source.zip)，内含下表六个基础场景和原始资料。只想浏览校园可以直接跳到[本地运行](#本地浏览与构建)。

用 Blender 5.2 LTS 打开 `model/` 中的工程，纹理已打包。选定相机后按 Ctrl 加数字键盘 0 切换，F12 渲染。在照片工程里，第 1 帧显示原始构图。用空格播放第 1 至 192 帧，相机小幅横移并逐渐收窄视野，避免露出照片以外的空白。可以在「形态键」里检查原始估深和移镜深度。脚本重建会替换同名的生成文件，手工修改请另存。

| 工程 | 内容 |
| --- | --- |
| `SZPU-east.blend` | 西丽湖主场景，28 个相机，东湖、教学区、两片生活区、运动场及地形 |
| `SZPU-Paths.blend` | 两段步行相机和八台全景相机。每秒 24 帧，第 567 帧切到均园 |
| `SZPU-Match.blend` | 五个相机对照场景，独立日照与天空，场景共享模型网格 |
| `SZPU-Xili-Photo.blend` | 22 个照片投影场景，包含原片、固定投影坐标系及可播放的 8 秒移镜循环 |
| `SZPU-west.blend` | 留仙洞外景概览，8 个相机 |
| `SZPU-north.blend` | 官龙山外景概览，5 个相机 |

另有一份[可编辑的短片分镜](https://github.com/supermeipork/szpu-3d/releases/latest/download/SZPU-Film.blend)。在 Blender 5.2 的场景菜单可切换横竖屏。每条时间轴有 768 帧、十二个相机标记，按空格预览，按 F12 渲染当前帧。音乐和环境拟音使用 OpenAI Sound 为本项目生成，并打包在工程内。两段上坡的完整成片可以从[发行页](https://github.com/supermeipork/szpu-3d/releases/latest)分别下载。

完整工程包的 `delivery/` 保存 16 张 PNG、PDF 导览册和宣传原稿，视频位于 `public/paths/`，全景位于 `public/around/`。逐帧渲染的 PNG 等临时文件保存在 `build/`，不随包分发。要核对下载内容，可在同一目录放置[校验表](https://github.com/supermeipork/szpu-3d/releases/latest/download/SHA256SUMS)，在支持 GNU coreutils 的终端中运行 `sha256sum --check --ignore-missing SHA256SUMS`。

## 本地浏览与构建

网页构建使用 Node.js 22 和 npm。解压 `SZPU-web.zip` 后可在解压目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，通过 [本机站点](http://127.0.0.1:8000/) 浏览。请通过 HTTP 加载模块和贴图。

在源码根目录运行以下命令启动开发站点。使用现有模型即可构建网页。

```sh
npm ci
npm run dev -- --port 5281 --strictPort
```

在另一个终端构建和预览生产版。

```sh
npm run build
npm run preview -- --host 127.0.0.1 --port 5287 --strictPort
```

## 检查打包的工程

如果只想打开场景，解压源码包后直接用 Blender 打开 `model/` 下的工程即可。要批量检查六个工程，先在 Linux 或 WSL 安装 Node.js 22、Blender 5.2 LTS 和 uv，再运行以下命令。检查脚本会重新计算步行镜头的位置，逐一打开打包的工程，并核对材质、相机、几何和照片投影。整个过程无需重建模型或渲染视频。

```sh
npm ci
tools/bootstrap.sh
tools/validate.sh
```

## 重新生成模型与影像

制作环境为 Linux 或 WSL、Blender 5.2.3 LTS、uv、Python 3.11 和 Blender 内置 Python 3.13。渲染使用 Cycles，优先选择 CUDA。导出视频需要带 libx264 的 FFmpeg 和 ffprobe。字体依赖 DejaVu Sans、Noto Sans CJK 和 Noto Serif CJK。PDF 检查需要 Poppler 的命令行工具。建议在一份新解压的源码中重建。

```sh
npm ci
tools/bootstrap.sh browser
tools/build_model.sh east
tools/build_model.sh west
tools/build_model.sh north
.venv/bin/python tools/provenance.py east-grade.png east-walk.png
node tools/bake_paths.mjs
node tools/panoramas.mjs --poses
.venv/bin/python tools/alignment.py
tools/tracks.sh
tools/match.sh
tools/survey.sh --render
tools/validate.sh
```

- `model/build.py` 在 Blender 中生成几何，先导出 GLB，再为 Cycles 增加材质细节。`tools/precise_ground.mjs` 保留大范围路面顶点精度。山林、行道树和单车使用实例化，网页按当前视角切换远近细节。
- `tools/road_light.py` 使用未压缩的 Blender GLB 对四片地面逐点追踪天空可见度。柳园和均园的坡道、柳园 F 与 G 栋院落及正门各占贴图的四分之一。单车、车架、树干、花盆和岗亭的遮蔽与实时太阳阴影分开计算。
- `tools/lamps.py` 根据灯具的实际模型位置，把灯下地面、墙角和栏杆的投影渲染到一张灰度图。仅在西丽湖实时场景切换黄昏或夜间时加载。窗户亮度按完整的玻璃面分配，阳台扶手不发光。设备支持时，亮窗还会照亮邻近的窗框和阳台。
- `tools/survey.sh` 从网页 GLB 还原 Blender 所需网格和嵌入的原片，无需重新下载或推理。`tools/photofield.py` 是生成新投影的研究脚本，需要相应原片、估深数组与 SciPy。现成场景的复现不依赖这些中间数据。
- 重新生成照片网格后，先运行 `node tools/parallax.mjs --publish`，再运行 `tools/survey.sh --render`。第一步只增加移动时使用的深度属性。原始坐标、贴图坐标、三角形和嵌入 JPEG 保持不变。第二步打包 Blender 工程并渲染原片机位与偏移视角。
- `.venv/bin/python tools/check_parallax.py` 检查 489,399 个三角形在允许的相机平移范围内是否翻转。网格顶点沿原投影方向移动，静止时保持构图。检查结果仅约束投影形变，无法验证实际物距或推断被遮挡的景物。
- `tools/render_residences.sh` 依次生成对照图、上坡站点、航拍、环顾全景和 1,238 帧步行画面。高分辨率全景分块渲染，并用重叠区检查接缝。`node tools/detail_views.mjs` 从八幅站点正视渲染生成高清纹理。两段无声视频使用 H.264 双遍编码，发布前逐帧检查解码、运动和压缩质量。
- 路径渲染把输入摘要保存在 `build/runs/model.sha256`。中断后保持同一份输入即可继续。若已更换模型，请把旧版 `build/runs`、`build/panorama`、`build/encoded` 和相关校验表一并移入归档目录，避免混用。制作脚本配置的来源记录工具为可选项。保留逐帧 PNG 时，可用 `.venv/bin/python tools/check_frames.py` 检查 16 张静帧、64 块全景、1,238 帧步行画面的采样数和视频的源文件摘要。

```sh
tools/render_residences.sh
tools/fonts.sh
.venv/bin/python tools/credits.py
```

通过 5281 端口保持开发服务器运行，再开一个终端执行 `tools/preview_browser.sh`，它在本机 9482 端口启动专用 Chromium。浏览器就绪后可生成网页中的地图、反射和预览，再构建导览册。

```sh
tools/previews.sh east
.venv/bin/python tools/guide.py
.venv/bin/python tools/guide_test.py --scan
.venv/bin/python tools/provenance.py
npm run build
.venv/bin/python tools/assets_test.py dist
node tools/connectivity.mjs dist
node tools/pavement_test.mjs dist
node tools/windows_test.mjs dist
node tools/quality_test.mjs
```

## 测试、发布与打包

保持 5281 端口的开发服务器、5287 端口的生产预览和调试端口 9482 上的专用 Chromium 同时运行。在开发服务器上，`tools/edge_test.py` 将手机视口下的树叶、车轮、栏杆等边缘与双倍宽高的渲染对比。桌面端使用多重采样时会跳过这一步屏幕抗锯齿处理。各浏览器检查可依次运行。低分辨率与横屏模拟用于检查交互和遮挡，具体设备的显存和流畅度仍会有差异。

```sh
.venv/bin/python tools/entry_test.py
.venv/bin/python tools/tour_test.py
.venv/bin/python tools/camera_test.py
.venv/bin/python tools/lake_test.py
.venv/bin/python tools/position_test.py
.venv/bin/python tools/resize_test.py http://127.0.0.1:5287/
.venv/bin/python tools/fallback_test.py
.venv/bin/python tools/film_test.py http://127.0.0.1:5287/ --handover
.venv/bin/python tools/pair_test.py http://127.0.0.1:5287/ --handover --failures
.venv/bin/python tools/around_test.py http://127.0.0.1:5287/ --handover --recovery
.venv/bin/python tools/detail_test.py http://127.0.0.1:5287/
.venv/bin/python tools/walk_lens_test.py http://127.0.0.1:5287/
.venv/bin/python tools/night_test.py http://127.0.0.1:5287/ --failures
.venv/bin/python tools/edge_test.py
```

WebKit 的触摸测试使用 iPhone 14 的视口和触摸参数。需要 Playwright 的 WebKit 运行库，视频测试还需要系统提供 H.264 解码器。测试检查横竖屏切换后，暂停画面是否停留在同一个岗亭，以及播放、前进和回退是否正常。

```sh
.venv/bin/python -m playwright install webkit
.venv/bin/python tools/entry_test.py --engine webkit
.venv/bin/python tools/webkit_test.py http://127.0.0.1:5287/
.venv/bin/python tools/resize_test.py http://127.0.0.1:5287/ --engine webkit
.venv/bin/python tools/film_webkit.py http://127.0.0.1:5287/
.venv/bin/python tools/pair_test.py http://127.0.0.1:5287/ --engine webkit
.venv/bin/python tools/around_test.py http://127.0.0.1:5287/ --engine webkit
```

## GitHub 素材与发行包

在完整工程包内，`tools/press.py` 用 `delivery/` 下的原始三维渲染排版封面、明信片、A4 海报和地点图。工具依赖 Playwright Chromium、Noto CJK 与 Poppler。重新生成后，宣传包里的三种封面对应 `docs/media/article.jpg`、`square.jpg` 和 `community.jpg`。动画预览由 `tools/readme-reels.sh` 从两段上坡视频抽取。README 在窄屏选择另一种封面，在系统开启减少动态效果时使用静帧。

只打包网站可运行 `.venv/bin/python tools/deliver.py --only web`。完整打包前请确认 Blender 场景的贴图已打包、工作目录的绝对路径已经清理。可通过 `--native-dir` 指向校验后的六份副本，用 `--out` 选择输出目录。

下面的部署指令用于项目维护者发布本站。部署自己的副本时，请替换为自己的 Pages 项目名和域名。密钥只通过本地环境变量提供。

```sh
npx wrangler pages deploy dist --project-name szpus --branch main
.venv/bin/python tools/verify.py szpus.zhongmengdong.tech
.venv/bin/python tools/deliver.py
sha256sum -c delivery/SHA256SUMS
```

