"""Open all study scenes and examine their cameras, projection mapping and packing."""
import bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils import Vector

sys.path.insert(0,str(Path("tools").resolve()))
from depth_data import raw_depth

def verify_motion(cam,node,scene,row):
    assert scene.render.fps==24 and (scene.frame_start,scene.frame_end)==(1,192)
    original,fit=node.data.shape_keys.key_blocks
    assert original.name=='原始估深' and fit.name=='移镜深度' and fit.value==0
    p=np.empty((len(node.data.vertices),3),dtype='<f4')
    d=np.empty_like(p)
    original.data.foreach_get("co",p.ravel())
    fit.data.foreach_get("co",d.ravel())
    depth=raw_depth(Path('public/survey')/(row["slug"]+'.glb'))
    assert np.allclose(d[:,2],-depth,rtol=1.e-6)
    err=np.abs(p[:,:2]/p[:,2:]-d[:,:2]/d[:,2:])*row['lens']/36*row['width']
    assert err.max()<.002,(row['slug'],err.max())
    origin=node.parent.location.copy()
    inverse=node.parent.rotation_euler.to_quaternion().inverted()
    baseline={'jun':.0043,'gate':.015}.get(row['slug'],.0091)
    scale=row['near']*36/row['lens']
    for frame in (3,49,65,97,129,145,191,193):
        scene.frame_set(frame)
        delta=inverse@(cam.location-origin)
        assert node.parent.location==origin
        assert abs(delta.z)<.0001
        if frame==193:
            assert fit.value==0 and cam.location==origin
            assert abs(cam.data.lens-row['lens'])<.001
            break
        dx,dy=delta.x/scale,delta.y/scale*row['width']/row['height']
        assert abs(dx)<baseline and abs(dy)<.83*baseline
        crop=(1.-row['lens']/cam.data.lens)*.5
        assert fit.value>.999 and crop+.000001>max(abs(dx),abs(dy)),(scene.name,frame,fit.value,crop,dx,dy)
        if frame==65:assert dx>.84*baseline
        if frame==129:assert dx<-.84*baseline
    scene.frame_set(1)

entries=json.loads(Path("src/catalog.json").read_text())
scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(entries)==len(scenes)==22
for row,scene in zip(entries,scenes):
    bpy.context.window.scene=scene
    scene.frame_set(1)
    cam=scene.camera
    assert scene.name.endswith(row['name']),scene.name
    assert abs(cam.data.lens-row["lens"])<.001 and cam.data.sensor_width==36
    assert (Vector(row['eye'])-cam.location).length<.0005
    normal=cam.rotation_euler.to_quaternion()@Vector((0,0,-1))
    assert (normal-(Vector(row['aim'])-cam.location).normalized()).length<.00005
    assert (scene.render.resolution_x,scene.render.resolution_y)==(row['width'],row['height'])
    (node,)=[o for o in scene.objects if o.type=="MESH"]
    assert node.parent and len(node.data.vertices)==row['vertices']
    assert len(node.data.polygons)==row['faces']
    assert node["来源"]==row["source"] and node["原始摄影"]==row["artist"]
    assert node["纹理出处"]==row["original"]
    assert node.data.uv_layers.active and node.data.uv_layers.active.name=='Photograph'
    (tex,)=[n for n in node.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
    assert tex.image.packed_file and tex.image.size[:]==(row['width'],row['height'])
    assert node.parent.location==cam.location
    assert not node.library and not node.data.library
    verify_motion(cam,node,scene,row)
print("BLEND PASS Photo",len(entries),"calibrated scenes, cameras, packed photographs and 192-frame loops")
if "--render" in __import__('sys').argv:
    for scene,entry in zip(scenes,entries):
        if entry['slug'] not in ('willow','jun','gate','chongli','residence'):continue
        bpy.context.window.scene=scene
        scene.frame_set(1)
        scene.render.filepath=str(Path("build/proof-"+entry['slug']+".png").resolve())
        scene.cycles.device='CPU'
        bpy.ops.render.render(scene=scene.name,write_still=True)
        print('RENDER PASS',scene.name,flush=True)
        if entry['slug'] in ('willow','jun','gate'):
            bpy.context.window.scene=scene
            scene.frame_set(65)
            scene.render.film_transparent=True
            scene.render.image_settings.color_mode='RGBA'
            scene.render.filepath=str(Path('build/proof-motion-'+entry['slug']+'.png').resolve())
            bpy.ops.render.render(scene=scene.name,write_still=True)
            print('RENDER PASS',scene.name,'motion',flush=True)
            scene.frame_set(1)

