"""Prepare an editable, linked five-scene camera comparison in Blender.

Reference photos are front-of-camera viewport guides only. No photographic
plate is assigned to campus surfaces or connected to the render compositor.
"""
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path('model').resolve()))
import plate_light
from mathutils import Vector
import bpy

source=bpy.context.scene
import courtyard
courtyard.prepare(source)
assert Path(bpy.data.filepath).name=='SZPU-east.blend'
records={v["slug"]:v for v in json.loads(Path("src/catalog.json").read_text())}
plates=json.loads(Path("src/plates.json").read_text())
folder=bpy.data.collections.new("00 校方照片 · 对照机位")
source.collection.children.link(folder)
notes=bpy.data.texts.new("使用说明 · 校园对照")
notes.write(
    "在顶部场景菜单切换机位。按数字小键盘 0 进入或退出相机视角。\n"
    "选中各场景的对照相机，在相机数据属性中调整背景图像的不透明度，或取消勾选背景图像。\n"
    "背景为学校公开照片，仅用于对齐。F12 渲染独立三维模型，画幅和网页对照一致。\n"
    "五个场景共享建筑和环境。调整建筑会影响全部机位。相机姿态、焦距及建筑尺寸均含估算。\n"
    "原始摄影版权归摄影者和相关权利人所有。引用照片请保留摄影署名和来源。\n\n")
cams=[]
for index,(slug,plate) in enumerate(plates.items(),1):
    p=records[slug]
    title=f"{index:02} · {p['name']}"
    c=bpy.data.objects.new("对照 "+title,bpy.data.cameras.new(title))
    folder.objects.link(c)
    c.location=Vector(p["eye"])
    c.rotation_euler=(Vector(p["aim"])-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.lens=p["lens"]
    c.data.sensor_width=36
    c.data.sensor_fit='HORIZONTAL'
    c.data.clip_start=.09
    c.data.clip_end=14500
    c.data.display_size=1.25
    photo=bpy.data.images.load(str(Path("build/match",slug+".jpg").resolve()),check_existing=False)
    photo.name=title+" · "+p["artist"]
    photo.pack()
    photo.filepath="//sources/"+slug+".jpg"
    c.data.show_background_images=True
    bg=c.data.background_images.new()
    bg.image=photo
    bg.alpha=.46
    bg.display_depth='FRONT'
    bg.frame_method='FIT'
    bg.show_background_image=True
    c["原始摄影"]=p['artist']
    c["原图"]=p["original"]
    c["相册"]=p["source"]
    c["机位"]=slug
    c["网页对照"]="https://szpus.zhongmengdong.tech/#match="+slug
    c["对照提示"]=plate["detail"]
    notes.write(title+"　"+p["artist"]+"\n"+p["source"]+"\n"+p["original"]+"\n\n")
    cams.append((c,p,title))
source.render.engine="CYCLES"
source.render.resolution_percentage=100
source.render.image_settings.file_format="PNG"
source.render.image_settings.color_mode="RGB"
source.cycles.samples=72
source.cycles.use_adaptive_sampling=True
source.cycles.adaptive_threshold=.015
source.cycles.max_bounces=5
source.cycles.diffuse_bounces=3
source.cycles.glossy_bounces=3
source.cycles.transparent_max_bounces=52
source.cycles.use_denoising=True
source.cycles.denoiser='OPENIMAGEDENOISE'
scenes=[source]+[source.copy() for _ in cams[1:]]
for (c,p,title),s in zip(cams,scenes):
    s.name=title
    s.use_fake_user=True
    s.camera=c
    plate_light.setup(s,p["slug"])
    s.render.resolution_x=p["width"]
    s.render.resolution_y=p["height"]
    s.render.filepath="//../build/match-render/"+p["slug"]+"-"
    s["对照说明"]="背景图像仅在取景器中显示，渲染只使用三维建筑和环境。"
    s["原始摄影"]=p["artist"]
    s["来源"]=p["source"]
    s.view_layers[0].objects.active=c
    print('CAMERA',s.name,s.camera.data.lens,len(s.objects),flush=True)
bpy.context.window.scene=source
for ob in bpy.context.selected_objects:
    ob.select_set(False)
source.camera.select_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.use_local_camera=False
            space.camera=source.camera
            space.clip_start=.09
            space.clip_end=14500
            space.region_3d.view_perspective="CAMERA"
            space.region_3d.view_camera_zoom=1.0
            space.overlay.show_overlays=False
            space.shading.color_type="VERTEX"
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path("model/SZPU-Match.blend").resolve()),compress=True)
print('MATCH SAVED',len(scenes),len(bpy.data.objects),len(bpy.data.meshes),flush=True)
