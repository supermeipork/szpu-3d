"""Verify each editable Blender deliverable without relying on external assets."""

from mathutils import Vector
from math import cos,sin
import sys
from pathlib import Path
import bpy, json

name = Path(bpy.data.filepath).stem.split("-")[-1]
scene = bpy.context.scene
expected = {"east": 28, "west": 8, "north": 5, "Paths": 38}
cams = [i for i in scene.objects if i.type == "CAMERA"]
assert len(cams) == expected[name], (len(cams), name)
assert scene.camera and (name=="Paths" or scene.camera.name.startswith("00"))
meshes = [m for m in bpy.data.meshes if m.users]
faces = sum(len(m.polygons) for m in meshes)
assert faces > 200000
images = [i for i in bpy.data.images if i.source == "FILE" and i.users]
assert len(images) >= 10
assert all(im.packed_file and im.size[0] > 2 and im.size[1] > 2 for im in images)
assert all("Color" in m.color_attributes for m in meshes)
assert not any(o.library for o in scene.objects)
assert scene.cycles.transparent_max_bounces >= (40 if name=="Paths" else 64)
if name=="Paths":
    paths=json.loads(Path("build/paths.json").read_text())
    markers=[m for m in scene.timeline_markers if m.camera]
    assert sorted(m.frame for m in markers)==[1,567]
    assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,1238,24)
    assert (scene.render.resolution_x,scene.render.resolution_y)==(1440,1080)
    n=0
    for key in ("willow","jun"):
        dat=paths[key]
        for member in dat['chapters']:
            frame=member['index']
            cam=scene.objects['环顾 · '+member['short']]
            assert cam.data.type=='PANO' and cam.data.panorama_type=='EQUIRECTANGULAR'
            assert (cam.location-Vector(dat['frames'][frame][:3])).length < .0008
            assert cam['时间轴']==1+n+frame
        for row in dat['frames']:
            n+=1
            scene.frame_set(n)
            cam=scene.camera
            assert cam.animation_data and cam.animation_data.action and cam.name.endswith(dat["name"]), (n,cam.name)
            x,y,z,yaw,pitch=row
            axis=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
            aim=Vector((-sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)))
            assert (cam.matrix_world.translation-Vector((x,y,z))).length<.001,n
            assert (axis-aim).length<.00001,n
            assert abs(cam.data.lens-18.9)<.0001
    assert n==scene.frame_end
    print('TRACK PASS',n,'sampled poses and two camera bindings')
if name in ("east","Paths"):
    trees=[o for o in scene.objects if o.type=='MESH' and o.name.endswith('·spray')]
    cycles=[o for o in scene.objects if o.type=='MESH' and o.active_material and o.active_material.name=="cycle"]
    forest=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('山林') and o.name[2:7].isdigit()]
    assert len(forest)==7440 and len(set(o.data for o in forest))==11, len(forest)
    assert all(o.scale.x>0 and o.scale.z>0 for o in forest)
    assert len(cycles)==236 and len(set(o.data for o in cycles))==12,len(cycles)
    # A portable project contains packed objects and no intermediate export.
    assert len(trees)==1997,len(trees)
    export=Path('build/east-land.json')
    if export.is_file():
        assert len(trees)==len(json.loads(export.read_text())['avenue']),len(trees)
    for hall in ('柳园','均园'):
        assert any(o.name.startswith(hall+' · 保安亭') for o in scene.objects)
    scene.frame_set(1)
    # Check both raised sets of transverse stripes after the final material
    # pass. The old Blender-only finish buried them beneath the asphalt.
    if Path(".bdeps").is_dir():
        sys.path[:0]=[str(Path(x).resolve()) for x in [".bdeps","model"]]
        import grades
        paint=bpy.data.materials["宿舍坡道 · 磨损标线"]
        stripe=[]
        for m in meshes:
            if not m.name.startswith('生活区 · 路缘与标线'):continue
            slot=m.materials.find(paint.name)
            if slot<0:continue
            stripe.extend(m.vertices[i].co[:] for poly in m.polygons if poly.material_index==slot for i in poly.vertices)
        for sign in (-1,1):
            xyz=[v for v in stripe if sign*v[0]>0]
            assert len(xyz)>=50, len(xyz)
            err=max(abs(z-.1215-float(grades.value(x,y))) for x,y,z in xyz)
            assert err < .000006,(sign,err)
            print('STRIPES PASS',sign,len(xyz),'triangle corners, peak error',round(err*1000,4),'mm')
    chrome = bpy.data.materials["抛光不锈钢 · 校门与群英谱"]
    assert sum(any(mat == chrome for mat in m.materials) for m in meshes) == 2
    paint = [
        v.co.z
        for m in meshes
        if m.name.startswith("01 正门 · 不锈钢板与灯具 · stone")
        for v in m.vertices
        if v.co.x > 370 and -1 < v.co.y < 12
    ]
    assert paint and min(paint) > 0.118 and max(paint) < 0.123
    birds = [ob for ob in scene.objects if ob.name.startswith("Swan")]
    assert len(birds) == 3
    assert all(ob.animation_data and ob.animation_data.action for ob in birds)
    start = [ob.matrix_world.copy() for ob in birds]
    scene.frame_set(240)
    assert all(ob.matrix_world != old for old, ob in zip(start, birds))
print(
    "BLEND PASS",
    name,
    len(meshes),
    faces,
    len(cams),
    "cameras",
    len(images),
    "embedded images",
    len(bpy.data.collections),
    "collections",
)
