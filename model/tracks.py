"""Add two editable walkthrough cameras and a timed cut to the Xili campus.

Run tools/tracks.sh. This reads the same sampled trajectories used in trace.py
without touching the checked production source or any of its cameras.
"""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from math import cos,sin,pi

s=bpy.context.scene
paths=json.loads(Path("build/paths.json").read_text())
assert set(paths)=={"willow","jun"}
assert Path(bpy.data.filepath).name=="SZPU-east.blend"
cut=bpy.data.collections.new("00 行走相机 · 柳园与均园")
s.collection.children.link(cut)
spheres=bpy.data.collections.new("01 站点全景 · 360°")
s.collection.children.link(spheres)
s.render.engine='CYCLES'
s.render.fps=24
s.render.fps_base=1
s.render.resolution_percentage=100
s.render.resolution_x=1440
s.render.resolution_y=1080
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.use_persistent_data=True
s.render.filepath="//../build/track-render/shot-"
s.cycles.samples=40
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.024
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=40
s.cycles.use_denoising=True
s.cycles.denoiser="OPENIMAGEDENOISE"
s.cycles.use_animated_seed=False
s.sync_mode='FRAME_DROP'
s.frame_start=1
offset=1
notes=bpy.data.texts.new("读我 · 两条宿舍步行路线")
notes.write("按空格沿时间轴预览，F12 查看单帧。Alt A 可取消选择。\n")
notes.write("相机位置、朝向全部使用逐帧关键帧，两处入口的坡度、岗亭和车辆为推算。\n")
notes.write("相机跟随道路与步行高程，眼高 1.66 米。原始航拍与地标相机仍保留。\n\n")
stations={key:[(c['index'],c['short']) for c in path['chapters'][1:]] for key,path in paths.items()}
heads=[]
for i,key in enumerate(('willow','jun')):
    path=paths[key]
    assert path["fps"]==24
    frames=path["frames"]
    cam=bpy.data.objects.new("漫游 "+path["name"],bpy.data.cameras.new("步行 18.9 mm"))
    cut.objects.link(cam)
    cam.data.lens=18.9
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    cam.data.clip_start=.09
    cam.data.clip_end=14500
    cam.data.display_size=.25
    cam["路线长度（模型米）"]=path["distance"]
    cam["网页"]="https://szpus.zhongmengdong.tech/#park=east&view="+str(20+i)+"&mode=walk&route="+key
    cam["起止帧"]=[offset,offset+len(frames)-1]
    heads.append(cam)
    for f,(x,y,z,yaw,pitch) in enumerate(frames):
        cam.location=(x,y,z)
        cam.rotation_euler=Vector((-sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch))).to_track_quat('-Z','Y').to_euler()
        for attr in ('location','rotation_euler'):
            cam.keyframe_insert(data_path=attr,frame=offset+f,group=path['name'])
    cam.animation_data.action.name="步行轨迹 · "+path["name"]
    m=s.timeline_markers.new(path["name"],frame=offset)
    m.camera=cam
    for frame,title in stations[key]:
        s.timeline_markers.new(title,frame=offset+frame)
    notes.write(f"{path['name']}，第 {offset} 到 {offset+len(frames)-1} 帧，约 {path['distance']:.1f} 米。\n{cam['网页']}\n")
    print('TRACK',key,len(frames),cam['起止帧'][:],flush=True)
    for number,stop in enumerate(path['chapters']):
        frame=stop['index']
        sph=bpy.data.objects.new('环顾 · '+stop['short'],bpy.data.cameras.new('360° · 等距柱状投影'))
        spheres.objects.link(sph)
        sph.data.type='PANO'
        sph.data.panorama_type='EQUIRECTANGULAR'
        sph.data.clip_start=.09
        sph.data.clip_end=14500
        sph.data.display_size=.23
        sph.location=frames[frame][:3]
        sph.rotation_euler=(pi/2,0.,0.)
        sph["起始朝向（弧度）"]=frames[frame][3:]
        sph["时间轴"]=frame+offset
        sph["网页"]="https://szpus.zhongmengdong.tech/#around="+key+str(number)
    offset+=len(frames)
notes.write("\n“01 站点全景”集合内的相机对应沿途八个机位。打开所需机位，在输出属性设置为 6144 × 3072，保持 2∶1，使用 Cycles 渲染。\n")
s.frame_end=offset-1
s.camera=heads[0]
s.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
heads[0].select_set(True)
bpy.context.view_layer.objects.active=heads[0]
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.camera=heads[0]
            space.clip_start=.09
            space.region_3d.view_perspective="CAMERA"
            space.region_3d.view_camera_zoom=2
            space.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(Path("model/SZPU-Paths.blend").resolve()),compress=True)
print('SAVED',s.frame_end,'frames',flush=True)

