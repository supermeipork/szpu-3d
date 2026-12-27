"""Blender study file, one calibrated photographic relief and camera per scene.
Use the Scene selector in the Blender top bar. F12 evaluates the original
projection mathematically, including across the nonplanar parts of each surface.
"""
import os, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,str(Path("tools").resolve()))
from depth_data import raw_depth

items=json.loads(Path("src/catalog.json").read_text())
first=bpy.context.scene

def material(entry,file):
    mat=bpy.data.materials.new('投影 · '+entry['name'])
    mat.use_nodes=True
    if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    nodes.clear()
    def N(kind,x,y):
        o=nodes.new(kind);o.location=x,y
        return o
    src=N('ShaderNodeTexCoord',-1500,0)
    split=N('ShaderNodeSeparateXYZ',-1270,-268)
    links.new(src.outputs['Object'],split.inputs[0])
    distance=N('ShaderNodeMath',-1070,-269)
    distance.operation='MULTIPLY'
    distance.inputs[1].default_value=-1
    links.new(split.outputs['Z'],distance.inputs[0])
    render=N('ShaderNodeVectorMath',-835,0)
    render.operation='DIVIDE'
    links.new(src.outputs['Object'],render.inputs[0])
    links.new(distance.outputs[0],render.inputs[1])
    focal=entry['lens']/36
    fit=N('ShaderNodeVectorMath',-635,0)
    fit.operation='MULTIPLY'
    fit.inputs[1].default_value=(focal,focal*entry['width']/entry['height'],0)
    links.new(render.outputs[0],fit.inputs[0])
    offset=N('ShaderNodeVectorMath',-435,0)
    offset.operation='ADD'
    offset.inputs[1].default_value=(.5,.5,0)
    links.new(fit.outputs[0],offset.inputs[0])
    tex=N('ShaderNodeTexImage',-235,0)
    tex.image=bpy.data.images.load(os.path.abspath(file),check_existing=True)
    tex.extension="EXTEND"
    tex.label=entry['artist']+' · '+entry['name']
    links.new(offset.outputs[0],tex.inputs[0])
    glow=N('ShaderNodeEmission',118,0)
    links.new(tex.outputs[0],glow.inputs[0])
    links.new(glow.outputs[0],N('ShaderNodeOutputMaterial',369,0).inputs[0])
    return mat

def motion(scene, ob, p, entry):
    """Keep the reference projection still. Move the observer on a short loop."""
    slug=entry['slug']
    depth=raw_depth(Path('public/survey')/(slug+'.glb'))
    assert len(depth)==len(p)
    ob.shape_key_add(name='原始估深',from_mix=False)
    fit=ob.shape_key_add(name='移镜深度',from_mix=False)
    adjusted=(p*(depth/-p[:,2])[:,None]).astype('<f4')
    fit.data.foreach_set('co',adjusted.ravel())
    # Keep a non-moving image at the bookends so the first and last
    # evaluations agree exactly with the unmodified photographic mesh.
    for frame,value in [(1,0.),(3,1.),(191,1.),(193,0.)]:
        fit.value=value
        fit.keyframe_insert(data_path='value',frame=frame)
    scene.render.fps=24
    scene.frame_start=1
    scene.frame_end=192
    scene.frame_step=1
    cam=scene.camera
    pivot=ob.parent
    rotation=pivot.rotation_euler.to_quaternion()
    stride={'gate':.015,'jun':.0043}.get(slug,.0091)
    stride*=entry['near']*36/entry['lens']
    aspect=entry['width']/entry['height']
    for frame in range(1,194):
        angle=(frame-1)*math.tau/192
        envelope=0. if frame in (1,193) else math.sin(.5*angle)**2
        dx=1.31*envelope*math.sin(angle)
        dy=.47*envelope*math.sin(angle+math.pi/3)
        shift=Vector((dx, -dy*.83/aspect,0))*stride
        cam.location=pivot.location+(rotation@shift)
        cam.data.lens=entry['lens']*(1.+.048*envelope)
        cam.keyframe_insert(data_path='location',frame=frame)
        cam.data.keyframe_insert(data_path='lens',frame=frame)
    scene.timeline_markers.new('原片机位',frame=1)
    scene.timeline_markers.new('右移',frame=65)
    scene.timeline_markers.new('左移',frame=129)
    scene.frame_set(1)

for j,entry in enumerate(items):
    title=f"{j+1:02d}  "+entry['name']
    slug=entry['slug']
    with np.load("build/fields/"+slug+".npz",allow_pickle=False) as data:
        p=data['xyz']
        tri=data['tri']
        uv=data['uv']
        file=data['photo'].item()
    scene=bpy.data.scenes.new(title) if j else first
    scene.name=title
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="Standard"
    scene.render.engine='CYCLES'
    scene.cycles.use_denoising=False
    # Each photographic sample is already reconstructed and anti-aliased on
    # the sensor grid. A wide reconstruction filter would blur the image twice.
    scene.cycles.use_light_tree=False
    scene.cycles.samples=1
    scene.cycles.filter_width=.015
    scene.render.filter_size=.015
    scene.render.dither_intensity=0
    scene.cycles.max_bounces=0
    scene.render.resolution_x,scene.render.resolution_y=entry['width'],entry['height']
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    cam=bpy.data.objects.new(title+' · 相机',bpy.data.cameras.new('校准相机'))
    cam.location=Vector(entry['eye'])
    cam.rotation_euler=(Vector(entry['aim'])-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.sensor_width=36
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens=entry['lens']
    cam.data.clip_start=.05
    cam.data.clip_end=6800
    scene.collection.objects.link(cam)
    scene.camera=cam
    anchor=bpy.data.objects.new('原投影坐标系 · '+slug,None)
    anchor.location=cam.location.copy()
    anchor.rotation_euler=cam.rotation_euler.copy()
    scene.collection.objects.link(anchor)
    mesh=bpy.data.meshes.new(slug)
    mesh.from_pydata(p.tolist(),[],tri.tolist())
    mesh.update()
    layer=mesh.uv_layers.new(name="Photograph")
    uv[:,1]=1.-uv[:,1]
    layer.data.foreach_set("uv",uv[tri.reshape(-1)].ravel())
    mesh.materials.append(material(entry,file))
    ob=bpy.data.objects.new(title+' · 深度网格',mesh)
    ob.parent=anchor
    scene.collection.objects.link(ob)
    motion(scene,ob,p,entry)
    ob['原始摄影']=entry['artist']
    ob['来源']=entry['source']
    ob['纹理出处']=entry['original']
    scene['说明']='第 1 帧为原片机位。空格播放 8 秒轻微移镜，深度经单目估算并限制视差。遮挡面和绝对尺度未经测量。'
    scene['浏览器机位']='https://szpus.zhongmengdong.tech/#photo='+slug
    print("MESH",slug,len(p),len(tri),flush=True)
bpy.context.window.scene=first
notes=bpy.data.texts.new("从这里开始")
notes.write("每个场景对应一张西丽湖照片。\\n在顶部场景选择器切换，数字小键盘 0 恢复相机视角，F12 渲染。\\n第 1 帧保持原始构图。按空格预览 8 秒循环，建议用渲染预览查看照片投影。\\n每张照片只有一个拍摄位置。移镜深度形态键限制遮挡边缘的拉伸，不能补全背面。\\n原始摄影与出处在网格自定义属性中。照片版权归摄影者或校方。\\n独立重建，非实测。完整可通行的三维校园见 SZPU-east.blend。".replace("\\n","\n"))
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.camera=first.camera
            space.clip_end=6800
            space.region_3d.view_perspective="CAMERA"
            space.overlay.show_overlays=False
            space.shading.color_type="TEXTURE"
            space.shading.light="FLAT"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('model/SZPU-Xili-Photo.blend'),compress=True)
print("PROJECTIONS",len(items),sum(e['vertices'] for e in items),sum(e['faces'] for e in items))
