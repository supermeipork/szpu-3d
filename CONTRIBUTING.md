# 帮忙认一认西丽湖

描述你在校园公共区域见到的一个细节，就能帮忙改进模型。中英文反馈都可以。

## 校园细节

1. 在[三维校园](https://szpus.zhongmengdong.tech/)找到对应位置，点分享复制网址。
2. 打开[校园细节反馈](https://github.com/supermeipork/szpu-3d/issues/new?template=campus.yml)，写下地标、面朝的方向，以及画面和你记忆里不同的一点。说明大致年份，有助于分清改建前后。
3. 图片完全可选。只使用自己有权公开分享的资料。避免上传人脸、车牌、宿舍内部、实时位置和出入凭证，先清除照片定位。无需提供姓名、学号、班级或联系方式。

## 网页与模型

如果画面停住、按钮点不到或手机旋转后显示异常，请用[浏览器问题模板](https://github.com/supermeipork/szpu-3d/issues/new?template=browser.yml)。设备类型、浏览器、操作顺序和是否能重现，通常比长日志更有用。请从截图和控制台日志中去掉令牌、Cookie 与个人路径。

代码改动请集中在一个问题上。用 `npm ci` 安装依赖，执行 `npm run build`。如果改了路线或相机，请核对[建模与测试说明](BUILD.md)，并说明检查过哪些设备与方向。页面改动请保留首页直接进入三维模式的行为，实景参考由访问者选择。所有新增素材请注明来源与使用条件。

## In English

English issues are welcome. Send a link to the in-model viewpoint, which way you are facing, and what looks different. Public exterior details are enough. Please omit identifying details, private interiors, location metadata and credentials. For changes to the viewer, include the browser, screen size and reproduction steps. Test with `npm run build`. Document the source and usage terms of any new assets.
