"""Lighting for reference-camera studies only.

Daylight, cloud cover and exposure vary in the original campus albums.
Each setup uses a sun, world lighting and a sky. No photo is used to
shade or composite geometry. The walk retains its continuous daylight.
"""
import bpy
from mathutils import Vector
from math import radians

# Exposure in stops, sun direction toward the light, energy, angular
# diameter, skylight, camera-visible sky gain and overcast fraction.
settings={
 "willow":    (.12,( 6,-5, 8), 3.68, 1.64, 2.77,(.42,1.48,2.21),.00),
 "jun":       (-.13,( 1,-3, 5), 1.37,15.7, 3.13,(1.,1.,1.),.78),
 "chongli":   (.197,( 7,-1, 6), 4.48, 2.76, 3.55,(.30,.82,1.53),.00),
 "residence": (-.26,( 4,-6, 8), 4.81, 1.5, 2.19,(.64,2.32,2.19),.00),
 "gate":      (-.045,( 5,-2, 7), 4.61, 1.82, 2.29,(.251,1.32,1.87),.00),
}

def mist(scene):
    # The overcast gable study has a soft, low-contrast horizon. The Mist pass
    # works in metres and respects the visible surfaces of the 3D scene.
    # None of these nodes read an image or mask.
    start=24.0
    world=scene.world.mist_settings
    world.start=start
    world.depth=287
    world.falloff='LINEAR'
    scene.view_layers[0].use_pass_mist=True
    group=bpy.data.node_groups.new("均园 · 阴天远景","CompositorNodeTree")
    scene.compositing_node_group=group
    group.interface.new_socket(name="Image",in_out='OUTPUT',socket_type="NodeSocketColor")
    layers=group.nodes.new("CompositorNodeRLayers")
    layers.scene=scene
    layers.layer=scene.view_layers[0].name
    layers.location=(-620,20)
    amt=group.nodes.new("ShaderNodeMath")
    amt.operation='MULTIPLY'
    amt.inputs[1].default_value=.94
    amt.location=(-285,100)
    group.links.new(layers.outputs['Mist'],amt.inputs[0])
    mix=group.nodes.new("ShaderNodeMix")
    mix.data_type='RGBA'
    mix.location=(33,50)
    mix.inputs[7].default_value=(1.045,1.084,1.125,1.)
    group.links.new(amt.outputs[0],mix.inputs[0])
    group.links.new(layers.outputs['Image'],mix.inputs[6])
    target=group.nodes.new('NodeGroupOutput')
    target.location=(291,50)
    group.links.new(next(p for p in mix.outputs if p.enabled),target.inputs['Image'])

def setup(scene,key):
    ev,az,energy,angle,fill,sky,overcast=settings[key]
    old=scene.view_settings.view_transform
    saved=scene.view_settings.look
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    original=scene.world
    previous=scene.view_settings.exposure
    lamp=next(ob for ob in scene.objects if ob.type=="LIGHT" and ob.data.type=="SUN")
    # Master scene collections are distinct. Share all campus data but
    # isolate the one direct light even when the mesh scene is linked.
    if lamp.name not in scene.collection.objects:
        raise AssertionError([lamp.name,[c.name for c in lamp.users_collection]])
    sun=lamp.copy()
    sun.data=lamp.data.copy()
    scene.collection.objects.link(sun)
    scene.collection.objects.unlink(lamp)
    sun.name="参考日照 · "+key
    sun.location=Vector(az)*64
    sun.rotation_euler=(-sun.location).to_track_quat("-Z","Y").to_euler()
    sun.data.energy=energy
    sun.data.angle=radians(angle)
    sun.data.color=(1.,.982,.949)
    scene.world=original.copy()
    scene.world.name="参考天空 · "+key
    scene.view_settings.exposure=ev
    tree=scene.world.node_tree
    nodes,link=tree.nodes,tree.links.new
    bg=nodes.get("Background")
    origin=bg.inputs["Color"].links[0].from_socket
    heading={"willow":-73,"jun":10,"gate":31,"chongli":29,"residence":56}[key]
    tex=nodes.new("ShaderNodeTexCoord")
    tex.location=(-1280,416)
    spin=nodes.new("ShaderNodeVectorRotate")
    spin.location=(-1030,422)
    spin.rotation_type='Z_AXIS'
    spin.inputs['Angle'].default_value=radians(heading)
    origin.node.location=(-759,400)
    link(tex.outputs["Generated"],spin.inputs["Vector"])
    link(spin.outputs["Vector"],origin.node.inputs["Vector"])
    path=next(n for n in nodes if n.type=="LIGHT_PATH")
    gain=bg.inputs['Strength'].links[0].from_node
    # Camera and glossy rays see the same sky. The diffuse term is brighter
    # to model incident illumination outside the LDR sky's captured range.
    gain.inputs[1].default_value=fill-1.62
    color=nodes.new("ShaderNodeMixRGB")
    color.blend_type="MULTIPLY"
    color.inputs[0].default_value=1.0
    separation=nodes.new("ShaderNodeSeparateColor")
    separation.location=(-765,1006)
    link(origin,separation.inputs[0])
    whiten=nodes.new("ShaderNodeMapRange")
    whiten.location=(-532,1048)
    whiten.inputs[1].default_value=.099
    whiten.inputs[2].default_value=.416
    whiten.clamp=True
    link(separation.outputs[0],whiten.inputs[0])
    tint=nodes.new("ShaderNodeMixRGB")
    tint.inputs[1].default_value=(*sky,1.)
    tint.inputs[2].default_value=(1.12,1.14,1.16,1.)
    tint.location=(-320,890)
    link(whiten.outputs[0],tint.inputs[0])
    link(tint.outputs[0],color.inputs[2])
    color.location=(-460,550)
    link(origin,color.inputs[1])
    cloud=nodes.new("ShaderNodeMixRGB")
    cloud.inputs[0].default_value=overcast
    cloud.inputs[2].default_value=(2.92,3.05,3.21,1.)
    cloud.location=(-240,440)
    link(color.outputs[0],cloud.inputs[1])
    diffuse=nodes.new("ShaderNodeMixRGB")
    diffuse.inputs[0].default_value=overcast*.52
    diffuse.inputs[2].default_value=(.51,.55,.63,1.)
    diffuse.location=(-570,167)
    warmth=nodes.new("ShaderNodeMixRGB")
    warmth.blend_type='MULTIPLY'
    warmth.inputs[0].default_value=1.
    warmth.inputs[2].default_value=(1.04,1.,1.01,1.)
    warmth.location=(-707,12)
    link(origin,warmth.inputs[1])
    link(warmth.outputs[0],diffuse.inputs[1])
    switch=nodes.new("ShaderNodeMixRGB")
    switch.location=(-18,290)
    link(path.outputs["Is Diffuse Ray"],switch.inputs[0])
    link(cloud.outputs[0],switch.inputs[1])
    link(diffuse.outputs[0],switch.inputs[2])
    link(switch.outputs[0],bg.inputs["Color"])
    old_group=scene.compositing_node_group
    old_pass=scene.view_layers[0].use_pass_mist
    if key=='jun':
        mist(scene)
    def restore():
        if key=='jun':
            scene.compositing_node_group=old_group
            scene.view_layers[0].use_pass_mist=old_pass
        scene.world=original
        scene.view_settings.view_transform=old
        scene.view_settings.look=saved
        scene.view_settings.exposure=previous
        scene.collection.objects.link(lamp)
        scene.collection.objects.unlink(sun)
    return restore
