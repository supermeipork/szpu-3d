"""Check independent model geometry, native photo framing, and packed guides."""
from mathutils import Vector
from pathlib import Path
import bpy, json, hashlib, sys, math
sys.path.insert(0,str(Path('model').resolve()))
import plate_light
plates=json.loads(Path("src/plates.json").read_text())
catalog={p["slug"]:p for p in json.loads(Path("src/catalog.json").read_text())}
scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(scenes)==len(plates),[s.name for s in scenes]
assert bpy.context.scene.camera["机位"]==next(iter(plates))
meshes=None
worlds=set()
lamps=set()
for scene,slug in zip(scenes,plates):
    p=catalog[slug]
    c=scene.camera
    assert c['机位']==slug and c['原图']==p['original']
    assert c['原始摄影']==p['artist'] and c['相册']==p['source']
    assert c.data.type=='PERSP' and c.data.sensor_fit=='HORIZONTAL'
    assert (Vector(p['eye'])-c.location).length<.001
    axis=(Vector(p['aim'])-c.location).normalized()
    assert (c.rotation_euler.to_matrix()@Vector((0,0,-1))-axis).length<.0001
    assert abs(c.data.lens-p['lens'])<.0001 and c.data.sensor_width==36.
    right=c.rotation_euler.to_matrix()@Vector((1,0,0))
    assert abs(right.z)<.0001
    suns=[ob for ob in scene.objects if ob.type=="LIGHT" and ob.data.type=="SUN"]
    assert len(suns)==1 and suns[0].name=="参考日照 · "+slug
    sun=suns[0]
    ev,az,energy,angle,*_=plate_light.settings[slug]
    assert abs(scene.view_settings.exposure-ev)<.0001
    assert scene.view_settings.view_transform=='Standard'
    assert abs(sun.data.energy-energy)<.0001 and abs(math.degrees(sun.data.angle)-angle)<.0001
    assert (sun.rotation_euler.to_matrix()@Vector((0,0,1))-Vector(az).normalized()).length < .0001
    comp=scene.compositing_node_group
    if slug=="jun":
        assert comp and scene.view_layers[0].use_pass_mist
        assert all(n.type not in ("IMAGE","MOVIECLIP","MASK") for n in comp.nodes)
        sources=[n for n in comp.nodes if n.type=="R_LAYERS" or n.bl_idname=="CompositorNodeRLayers"]
        assert len(sources)==1 and sources[0].scene==scene
    else:
        assert comp is None
    assert scene.world.name=="参考天空 · "+slug
    assert scene.world not in worlds and sun.data not in lamps
    worlds.add(scene.world)
    lamps.add(sun.data)
    w,h=p['width'],p['height']
    assert (scene.render.resolution_x,scene.render.resolution_y)==(w,h)
    assert c.data.show_background_images and len(c.data.background_images)==1
    bg=c.data.background_images[0]
    assert bg.show_background_image and bg.display_depth=='FRONT' and bg.frame_method=='FIT'
    assert .3<bg.alpha<.7 and bg.image.packed_file and tuple(bg.image.size)==(w,h)
    # Reference must be the JPEG inside the calibrated GLB, with unmodified bytes.
    image=bytes(bg.image.packed_file.data)
    assert image.startswith(b'\xff\xd8') and image in (Path('public/survey')/(slug+".glb")).read_bytes()
    current={ob.as_pointer() for ob in scene.objects if ob.type=='MESH'}
    if meshes is None:
        trees=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('山林') and o.name[2:7].isdigit()]
        assert len(trees)==7440 and len({o.data for o in trees})==11
        meshes=current
    assert len(current)>6000 and current==meshes
    assert c.name in scene.objects
    print('MATCH',slug,w,h,len(image),hashlib.sha256(image).hexdigest()[:12])
    for m in bpy.data.materials:
        if m.node_tree:
            assert all(getattr(node,"image",None)!=bg.image for node in m.node_tree.nodes),m.name
print("MATCH PASS",len(plates),"scenes,",len(meshes),"shared model objects",flush=True)
