"""Cycles materials for the close-up campus paths."""
import bpy

def tune(scene,mats):
    # A diffuse ray sees the light from the broad expanse of the sky. The
    # background plate alone is LDR, so use its chroma with more diffuse fill.
    tree=scene.world.node_tree
    links=tree.links
    nodes=tree.nodes
    path=nodes.new("ShaderNodeLightPath")
    path.location=(-665,-110)
    gain=nodes.new("ShaderNodeMath")
    gain.operation="MULTIPLY_ADD"
    gain.location=(-248,-160)
    gain.inputs[1].default_value=1.31
    gain.inputs[2].default_value=1.62
    links.new(path.outputs['Is Diffuse Ray'],gain.inputs[0])
    links.new(gain.outputs[0],nodes.get("Background").inputs["Strength"])
    scene.view_settings.exposure=.35
    # Angular green leaves reflect the sky at grazing angles. A restrained
    # coat keeps the silhouettes detailed at grazing angles without making
    # the whole understory self-illuminating.
    for name in ('leaf','spray','groundflora','palm'):
        if name not in mats: continue
        p=mats[name].node_tree.nodes.get('Principled BSDF')
        p.inputs['Roughness'].default_value=.707
        p.inputs['Specular IOR Level'].default_value=.178
        p.inputs['Coat Weight'].default_value=.008
        p.inputs['Coat Roughness'].default_value=.61
    if 'cycle' in mats:
        p=mats['cycle'].node_tree.nodes.get('Principled BSDF')
        p.inputs['Metallic'].default_value=.281
        p.inputs['Roughness'].default_value=.358
        p.inputs['Coat Weight'].default_value=.218
        p.inputs['Coat Roughness'].default_value=.276
    # Chalk at the tree base lets the fractured bark read through it.
    tree=mats['lime'].node_tree
    p=tree.nodes.get('Principled BSDF')
    mix=p.inputs['Base Color'].links[0].from_node
    mix.blend_type="SCREEN"
    mix.inputs[0].default_value=.333
    # Uneven aging in exposed porous surfaces. Use real world scale, including
    # the inclined street surfaces. Texture phase never moves with the camera.
    for kind,scale,detail,floor,gain in (('asphalt',.572,6.,.39,1.24),
                                        ('paving',.381,5.,.62,.71),
                                        ('stone',.141,4.,.807,.355)):
        t=mats[kind].node_tree
        p=t.nodes.get('Principled BSDF')
        src=p.inputs['Base Color'].links[0].from_socket
        src.node.location=(-600,520)
        def source(type,x,y):
            node=t.nodes.new(type)
            node.location=x,y
            return node
        coord=source("ShaderNodeNewGeometry",-1392,922)
        noise=source('ShaderNodeTexNoise',-1146,1002)
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=detail
        noise.inputs['Roughness'].default_value=.627
        t.links.new(coord.outputs['Position'],noise.inputs['Vector'])
        i=source('ShaderNodeMath',-663,983)
        i.operation='MULTIPLY_ADD'
        i.inputs[1].default_value=gain
        i.inputs[2].default_value=floor
        t.links.new(noise.outputs['Fac'],i.inputs[0])
        v=source('ShaderNodeVectorMath',-258,744)
        v.operation='SCALE'
        t.links.new(src,v.inputs[0])
        t.links.new(i.outputs[0],v.inputs['Scale'])
        t.links.new(v.outputs[0],p.inputs['Base Color'])
        if kind=='asphalt':
            grit=source('ShaderNodeTexNoise',-1097,-754)
            grit.inputs['Scale'].default_value=76.21
            grit.inputs['Detail'].default_value=3.2
            grit.inputs['Roughness'].default_value=.61
            t.links.new(coord.outputs['Position'],grit.inputs['Vector'])
            rough=source('ShaderNodeMath',-792,-701)
            rough.operation='MULTIPLY_ADD'
            rough.inputs[1].default_value=.54
            rough.inputs[2].default_value=.384
            t.links.new(grit.outputs['Fac'],rough.inputs[0])
            t.links.new(rough.outputs[0],p.inputs['Roughness'])
            micro=source("ShaderNodeBump",-465,-656)
            micro.inputs['Strength'].default_value=.28
            micro.inputs['Distance'].default_value=.0071
            t.links.new(grit.outputs['Fac'],micro.inputs['Height'])
            t.links.new(p.inputs["Normal"].links[0].from_socket,micro.inputs['Normal'])
            t.links.new(micro.outputs[0],p.inputs['Normal'])
            p.inputs['Specular IOR Level'].default_value=.36


def road_finish(base):
    """Thin textured road paint, with fine wear fixed in local world space."""
    m=base.copy()
    m.name='宿舍坡道 · 磨损标线'
    t=m.node_tree
    def add(kind,x,y):
        n=t.nodes.new(kind)
        n.location=(x,y)
        return n
    p=t.nodes.get('Principled BSDF')
    color=p.inputs['Base Color'].links[0].from_socket
    color.node.location=(-1011,369)
    xyz=add('ShaderNodeNewGeometry',-1482,-41)
    grain=add('ShaderNodeTexNoise',-1211,-3)
    grain.inputs['Scale'].default_value=85.334
    grain.inputs['Detail'].default_value=3.761
    grain.inputs['Roughness'].default_value=.55
    t.links.new(xyz.outputs['Position'],grain.inputs['Vector'])
    scuff=add('ShaderNodeTexNoise',-1211,-422)
    scuff.inputs['Scale'].default_value=2.71
    scuff.inputs['Detail'].default_value=5.
    scuff.inputs['Roughness'].default_value=.61
    t.links.new(xyz.outputs['Position'],scuff.inputs['Vector'])
    mask=add('ShaderNodeMath',-943,-158)
    mask.operation='MULTIPLY_ADD'
    mask.inputs[1].default_value=.619
    t.links.new(scuff.outputs['Fac'],mask.inputs[0])
    t.links.new(grain.outputs['Fac'],mask.inputs[2])
    remap=add('ShaderNodeMapRange',-661,-158)
    remap.inputs[1].default_value=.615
    remap.inputs[2].default_value=.798
    remap.clamp=True
    t.links.new(mask.outputs[0],remap.inputs[0])
    mx=add('ShaderNodeMixRGB',-299,84)
    mx.inputs[1].default_value=(.075,.084,.091,1.)
    t.links.new(remap.outputs[0],mx.inputs[0])
    t.links.new(color,mx.inputs[2])
    t.links.new(mx.outputs[0],p.inputs['Base Color'])
    relief=add('ShaderNodeBump',-354,-359)
    relief.inputs['Strength'].default_value=.341
    relief.inputs['Distance'].default_value=.006
    t.links.new(grain.outputs['Fac'],relief.inputs['Height'])
    t.links.new(relief.outputs['Normal'],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=.616
    return m
