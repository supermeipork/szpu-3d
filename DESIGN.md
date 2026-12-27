---
name: "深圳职业技术大学三维校园漫游"
description: "从西丽湖三维全景辨认地标，沿两条坡道进入宿舍区，在同一机位查看实景和三维重建。"
colors:
  tour: "#bd233b"
  gate: "#aa182c"
  campus-current: "#aa1830"
  landmark-focus: "#b02038"
  map-current: "#ac1c34"
  overlay: "rgb(13 29 36 / 0.76)"
  landmark: "rgba(12, 28, 35, 0.85)"
  map: "rgb(12 30 37 / 0.93)"
  caption: "#10212bee"
  line: "rgb(255 255 255 / 0.19)"
  paper: "#fafbf9"
  white: "#ffffff"
  ink: "#17302f"
  menu-ink: "#17322f"
  tool-ink: "#163035"
  tool-hover: "#152933"
  pause: "#f9fbfc"
  pause-ink: "#142b34"
  thumbnail: "#234242"
  map-label: "#112c35de"
  source: "#b7e5ea"
  guide-link: "#12625b"
  guide-close: "#dae5df"
  pair-notice: "#c5d6dc"
  map-base: "#36594c"
typography:
  identity:
    fontFamily: "SZPU, serif"
    fontSize: "30px"
    lineHeight: 1.18
    letterSpacing: "1px"
  place:
    fontFamily: "Lakeside, serif"
    fontSize: "clamp(32px, 3vw, 56px)"
    fontWeight: 700
    lineHeight: 1.28
    letterSpacing: "0.04em"
  place-mobile:
    fontFamily: "Lakeside, serif"
    fontSize: "clamp(23px, 6.6vw, 32px)"
    fontWeight: 700
    lineHeight: 1.28
    letterSpacing: "0.04em"
  tour:
    fontFamily: "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
    fontSize: "15px"
    fontWeight: 650
    letterSpacing: "0.04em"
  landmark:
    fontFamily: "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
    fontSize: "13px"
    fontWeight: 550
    letterSpacing: "0.04em"
  thumbnail:
    fontFamily: "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
    fontSize: "13px"
    fontWeight: 600
    letterSpacing: "0.025em"
  caption:
    fontFamily: "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
    fontSize: "14px"
    lineHeight: 1.8
  guide:
    fontFamily: "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
    fontSize: "14px"
    lineHeight: 1.85
  credits:
    fontFamily: "Noto Sans, 'Noto Sans CJK SC', sans-serif"
    fontSize: "12px"
    lineHeight: 1.4
rounded:
  map-label: "6px"
  landmark: "8px"
  view: "11px"
  caption: "13px"
  menu: "15px"
  map: "17px"
  guide: "21px"
  status: "22px"
  bar: "25px"
  tour: "36px"
  circle: "50%"
spacing:
  inset: "clamp(25px, 3.15vw, 70px)"
  bottom: "max(40px, calc(env(safe-area-inset-bottom) + 25px))"
  card: "clamp(104px, 8.3vw, 152px)"
  gap: "12px"
  side: "46px"
  inset-mobile: "17px"
  gap-mobile: "8px"
components:
  tour:
    backgroundColor: "{colors.tour}"
    textColor: "{colors.white}"
    typography: "{typography.tour}"
    rounded: "{rounded.tour}"
    height: "52px"
    padding: "0 22px 0 17px"
  tour-hover:
    backgroundColor: "{colors.tool-hover}"
  tour-pause:
    backgroundColor: "{colors.pause}"
    textColor: "{colors.pause-ink}"
    typography: "{typography.tour}"
    rounded: "{rounded.tour}"
    height: "52px"
    padding: "0 22px 0 17px"
  tool:
    backgroundColor: "{colors.overlay}"
    textColor: "{colors.paper}"
    rounded: "{rounded.circle}"
    size: "{spacing.side}"
  tool-hover:
    backgroundColor: "{colors.tool-hover}"
  light-bar:
    backgroundColor: "{colors.overlay}"
    textColor: "{colors.paper}"
    rounded: "{rounded.bar}"
    padding: "4px"
  light-active:
    backgroundColor: "{colors.white}"
    textColor: "{colors.tool-ink}"
    rounded: "{rounded.status}"
    height: "38px"
    padding: "0 13px"
  campus-menu:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.menu-ink}"
    rounded: "{rounded.menu}"
    width: "189px"
    padding: "6px"
  campus-current:
    textColor: "{colors.campus-current}"
  pin:
    backgroundColor: "{colors.landmark}"
    textColor: "{colors.paper}"
    typography: "{typography.landmark}"
    rounded: "{rounded.landmark}"
    padding: "4px 12px"
  pin-focus:
    backgroundColor: "{colors.landmark-focus}"
  view:
    backgroundColor: "{colors.thumbnail}"
    textColor: "{colors.paper}"
    typography: "{typography.thumbnail}"
    rounded: "{rounded.view}"
    width: "{spacing.card}"
  map:
    backgroundColor: "{colors.map}"
    textColor: "{colors.paper}"
    rounded: "{rounded.map}"
    padding: "0 8px 9px"
  map-label:
    backgroundColor: "{colors.map-label}"
    textColor: "{colors.paper}"
    rounded: "{rounded.map-label}"
    padding: "1px 7px"
  map-label-current:
    backgroundColor: "{colors.map-current}"
    textColor: "{colors.white}"
  description:
    backgroundColor: "{colors.caption}"
    textColor: "{colors.paper}"
    typography: "{typography.caption}"
    rounded: "{rounded.caption}"
    width: "320px"
    padding: "15px 18px"
  guide:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.guide}"
    rounded: "{rounded.guide}"
    width: "min(92vw, 500px)"
    padding: "32px"
  status:
    backgroundColor: "{colors.overlay}"
    textColor: "{colors.paper}"
    rounded: "{rounded.status}"
    padding: "9px 16px"
---

# Design System: 深圳职业技术大学三维校园漫游

## Overview

**Creative North Star: "沿熟悉的路认校园"**

打开首页时默认进入西丽湖园区的三维全景。加载期间显示同一模型的俯瞰图。需要参考校方照片时，访客可以主动切换到实景视角。选择「柳园上坡」或「均园上坡」，可以从坡脚沿成排的自行车走到保安亭和宿舍楼前。

画面中央留给场景。顶部依次放置「三维漫游」和「实景视角」，右侧只显示当前可用的工具。底部缩略图随模式切换，进度条标出在坡道上已走的距离。拖动对照线可查看照片和模型之间的差异。

**Key Characteristics:**

- 校门拱形标记与毛笔校名位于主画面左上角。
- 宋体地名与缩略图中的短名称指向同一地点。来源和估算说明跟随当前视角。
- 航拍标签用细线和白点标出地标。沿路环顾和机位对照隐藏主工具栏。
- 横屏与竖屏独立取景，为路线进度、手势、步行摇杆和返回操作留出空间。

## Colors

林木、湖面和跑道的颜色来自场景。界面以半透明深蓝灰和近白色为底，漆红用于引导视线。

### Primary

- **漫游红**用于播放按钮。进入自动漫游后，按钮换为近白底、深色暂停图标和“暂停漫游”。
- **校门红**用于圆形拱门标记。园区菜单的勾选项、地图的当前地点与航拍标签的悬停态各有对应的深红色。

### Secondary

- **浅湖蓝**标出深底简介中的校方链接。浅色说明对话框内的链接用深青色。

### Neutral

- **深蓝灰**用于工具条和状态提示。地图、地标与简介各用较不透明的底色，方便隔着树冠或屋顶读字。
- **纸白**同时用于场景上的文字以及园区菜单和说明对话框的底色。选中时段用纯白底和深色图标。

**The Selection Rule.** 缩略图用白色内描边标出当前视角，地图用红底标出当前航拍地标，园区菜单用红字和勾号标出当前园区。

## Typography

### Hierarchy

- **校名**使用本地毛笔楷书子集 SZPU，英文校名紧随下一行。
- **地名**使用本地宋体子集 Lakeside。宽屏随视口放大，手机允许长地名均衡换行。视口高度不超过 630px 时压至 22px。
- **控件与正文**使用苹方、微软雅黑和 Noto Sans CJK SC 回退序列。缩略图比场景标签稍粗。简介和操作指南用较宽松的行距，方便阅读连续中文。
- **辅助标注**仅在英文校名、底部署名、地图比例尺和地图指南针的北向标记中使用 Noto Sans。署名中的中文回退到 Noto Sans CJK SC，比例尺中的中文使用浏览器的无衬线回退字体。

**The Place Name Rule.** 左下角写完整地名，航拍标签和缩略图写短名称，例如“园区正门”和“正门”。

## Layout

视口是一张连续的画布。页首、地名与底栏沿同一侧边距对齐。顶部留出至少 30px，底栏按设备安全区上移。缩略图高度为宽度的 64%，单行横向滚动，当前项移出视野时自动滚回。

| 视口条件 | 界面与取景 |
| --- | --- |
| 宽度大于 1000px | 园区紧邻校名，光照与通用工具靠右。漫游按钮和带左右箭头的缩略图同行。 |
| 宽度不超过 1000px | 侧边距收至 23px，工具边长 42px，缩略图宽 104px，间距 9px。 |
| 宽度不超过 760px | 园区与光照移至第二行，时段仅显示图标。工具边长 39px。漫游按钮移至地名右侧，缩略图宽 93px，可滑动至屏幕边缘。 |
| 宽度不超过 385px | 保留分享和说明，隐藏全屏按钮。 |
| 高度不超过 630px | 缩略图宽 84px，收起地址。高度不超过 480px 时将地图与步行工具横排。 |

手机航拍视场角从 40° 扩到 53°。优先使用地标单独设定的手机机位，其余机位沿视线后退，默认距离为宽屏的 1.48 倍。步行视场角在宽屏为 63°，手机为 79°。

### 短屏上的工具与地图

手机宽度不超过 760px、高度为 481–670px 时，右侧工具栏底端比底栏基线高 142px，步行时高 232px，工具组间距收至 6px。这样即使浏览器地址栏展开，缩放按钮与“自动漫游”仍各有独立的点击区域。高度为 481–565px 时收起缩放按钮，可用双指捏合缩放。

手机高度不超过 755px 时，打开地图会暂时隐藏地名和漫游按钮。地图水平居中，边长根据动态视口高度和安全区计算，最大为 388px。高度不超过 630px 时，打开地图还会收起整个底栏，地图边长上限降至 350px。高度不超过 540px 时，地图移到画面中央附近，边长上限为 338px，同时隐藏页首、工具栏、步行控件和地图下方的提示。关闭地图后，原有控件恢复。

## Elevation & Depth

上下两道渐暗遮罩在宽屏上分别向画面内延伸 182px 与 275px，手机上缩短至 174px 与 222px。校名后另有向右淡出的遮罩。工具和地图对背后场景做 12px 模糊，操作指南打开时给整幅背景加 5px 模糊。

### Shadow Vocabulary

- 校名、地点、署名与园区菜单共享柔和阴影（`0 2px 8px rgb(4 19 27 / 0.44)`）。
- 地标（`0 3px 9px #05151c3d`）和缩略图（`0 3px 6px #0e202733`）各自与场景分离。
- 地图面积最大，使用扩散范围更宽的阴影（`0 7px 28px rgb(5 14 19 / 0.26)`）。

## Shapes

独立工具为圆形，成对工具放进竖向圆角条，中间用半透明白线分隔。图标使用 24 单位的 SVG 画框、1.75 单位的圆端描边，播放和暂停图形填实。地标采用小圆角矩形，下接 18px 引线与 7px 圆点。地图保持正方形，图内圆角小于外框。

## Components

### 实景视角与同机位对照

默认按场景焦点取景。实景投影限制平移幅度，复位回到原拍摄方向，查看完整画面时保持照片比例。摄影者姓名和查看原图入口随地点变化。五处对照共用一组缩放和平移参数，分界线左侧为学校照片，右侧为独立渲染。键盘方向键可移动分界线，关闭后回到原机位。

### 两条上坡路线

每条路线各有坡下、单车、保安亭和楼前四个站点。播放条同时显示所在地点、已走距离和路线长度。点画面暂停，拖动进度条定位。竖屏时将地名与进度条分放在画面上下方，尽量保留路面和楼体。短横屏收起辅助内容，保留播放、进度和返回控件。

### 站点环顾

全屏环顾沿用所在帧的朝向。顶部保留返回入口，下方显示站点切换、复位和自由行走。拖动转头，双指或滚轮缩放。先载入轻量全景，清晰画面就绪后沿用当前朝向。正面细节随视角投射，边缘渐隐。开启节省流量或低内存时省去额外纹理。切换到自由行走时保持位置、朝向和视角大小。模型载入期间保留上一帧画面。两个模式中的拖动方向和双指缩放一致。

### 园区与光照

园区按钮展开时箭头转动 180°，下方显示三个园区。悬停或键盘聚焦时给选项铺一层浅绿底。白天、黄昏和夜晚共享一个分段控件，宽屏只展开当前时段的文字，手机保留每项的无障碍名称。

### 地标与缩略图

标签随镜头投影移动，避开工具区和其他名称。视口宽度达到 1080px 时最多显示八个，761–1079px 最多六个，手机最多四个。当前地标、过近的镜头、自动漫游、步行和地图展开状态都会减少或隐藏标签。悬停或聚焦缩略图时，图像在裁切框内放大到 1.12 倍。

### 自动漫游与镜头

选择地标触发 1570ms 的弧线飞行。自动漫游每 6800ms 换一处，飞行占 2460ms，回到全景后停止。拖动场景可以随时接管镜头。启用减少动态效果时，视角直接切换，取消惯性、平滑滚动和界面过渡，自动漫游按 4200ms 间隔切换。

### 地图与步行

三维漫游的白天、黄昏和夜晚共用同一镜头。切换时保持位置、视线和缩放。灯光由模型模拟，离线渲染的路线和环顾全景保持日景。

正投影地图用方向箭头、北向标识和 100 米比例尺帮助定位。文字避让箭头和其他名称，移开的文字用线连回原坐标。点地名切换视角，点可落脚的空地进入自由行走。摇杆、方向键或 WASD 控制移动。收起地图后，可用“返回航拍”或 Esc 离开步行。

### 说明与状态

地名旁的按钮在标题上方展开简介。右上角说明按钮打开可滚动的操作指南，列明模型范围、估算项目与来源。一般按钮按下时缩至 95%，键盘聚焦时显示 3px 白色轮廓，指南内改用 2px 深红轮廓。载入期间漫游按钮禁用并降至 48% 不透明度。三维场景无法显示时，模型图集保留园区、地标、漫游与重试入口。

## Do's and Don'ts

### Do:

- **Do** 使用当前模式对应画面制作缩略图和载入画面，选中项保留白色内描边。
- **Do** 区分学校照片、实景投影、校方全景和三维渲染，保留摄影与地图署名。
- **Do** 在手机实测地标、摇杆、指南针和地图的位置，给画面中央留出拖动空间。

### Don't:

- **Don't** 给当前航拍地标重复叠加悬浮标签，当前名称由左下角标题和缩略图标明。
- **Don't** 在模型图集中显示需要三维场景才能操作的光照、步行和镜头工具。
- **Don't** 把正投影地图上的可落脚区域当作实际通行依据。
- **Don't** 将手工推定的坡度、车辆数量、保安亭外形或位置称作现场测量结果。
