"""Set up the editable Blender edition. Secondary materials are added after glTF export."""

import json
from kit import *


def image(asset):
    path = ROOT + "/public/" + asset + ".webp"
    return bpy.data.images.load(path, check_existing=True)


def add_material(kind, asset, scale, base, weight, bump):
    m = mats.get(kind)
    if m is None:
        return
    tree = m.node_tree
    ns = tree.nodes
    links = tree.links
    p = ns.get("Principled BSDF")
    geometry = ns.new("ShaderNodeNewGeometry")
    geometry.location = (-1440, -310)
    size = ns.new("ShaderNodeVectorMath")
    size.operation = "SCALE"
    size.inputs["Scale"].default_value = 1 / scale
    size.location = (-1250, -230)
    links.new(geometry.outputs["Position"], size.inputs[0])
    tex = ns.new("ShaderNodeTexImage")
    tex.location = (-1050, -220)
    tex.projection = "BOX"
    tex.projection_blend = 0.25
    tex.image = image("materials/" + asset)
    links.new(size.outputs[0], tex.inputs[0])
    tone = ns.new("ShaderNodeRGBToBW")
    tone.location = (-730, -95)
    links.new(tex.outputs["Color"], tone.inputs[0])
    gain = ns.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = base
    gain.location = (-520, -70)
    links.new(tone.outputs[0], gain.inputs[0])
    mix = ns.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = weight
    mix.location = (-273, 179)
    links.new(p.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
    links.new(gain.outputs[0], mix.inputs[2])
    links.new(mix.outputs["Color"], p.inputs["Base Color"])
    b = ns.new("ShaderNodeBump")
    b.location = (-280, -227)
    b.inputs["Strength"].default_value = 0.36
    b.inputs["Distance"].default_value = bump
    links.new(tone.outputs[0], b.inputs["Height"])
    links.new(b.outputs["Normal"], p.inputs["Normal"])


def tiled_walls(kind="city"):
    # Match the shader in src/world.js. Use the horizontal tangent of the current wall,
    # so the same window spacing continues around each mapped apartment footprint.
    m = mats.get(kind)
    if m is None:
        return
    t = m.node_tree
    new = t.nodes.new
    link = t.links.new
    p = t.nodes.get("Principled BSDF")
    base = p.inputs["Base Color"].links[0].from_socket
    base.node.location = (-650, 385)
    geom = new("ShaderNodeNewGeometry")
    geom.location = (-1550, -50)
    tangent = new("ShaderNodeVectorMath")
    tangent.operation = "CROSS_PRODUCT"
    tangent.location = (-1340, -80)
    tangent.inputs[1].default_value = (0, 0, 1)
    link(geom.outputs["True Normal"], tangent.inputs[0])
    dot = new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.location = (-1120, 34)
    link(tangent.outputs[0], dot.inputs[1])
    link(geom.outputs["Position"], dot.inputs[0])
    scale = new("ShaderNodeSeparateXYZ")
    scale.location = (-1100, -166)
    link(geom.outputs["Position"], scale.inputs[0])
    coords = new("ShaderNodeCombineXYZ")
    coords.location = (-910, -40)
    link(dot.outputs["Value"], coords.inputs["X"])
    link(scale.outputs["Z"], coords.inputs["Y"])
    tiles = new("ShaderNodeTexBrick")
    tiles.location = (-707, -41)
    tiles.offset = 0
    for key, value in {
        "Color1": (0.112, 0.186, 0.221, 1),
        "Color2": (0.32, 0.42, 0.467, 1),
        "Mortar": (0.89, 0.95, 0.985, 1),
        "Scale": 1.0,
        "Brick Width": 2.94,
        "Row Height": 3.1,
        "Mortar Size": 0.43,
        "Mortar Smooth": 0.03,
    }.items():
        tiles.inputs[key].default_value = value
    if kind=="ceramic":
        for key,value in {
            "Color1":(.901,.928,.932,1),"Color2":(.992,.994,.96,1),
            "Mortar":(.522,.536,.523,1),"Brick Width":.0851,"Row Height":.1575,
            "Mortar Size":.00163,"Mortar Smooth":.35
        }.items():
            tiles.inputs[key].default_value=value
    link(coords.outputs[0], tiles.inputs["Vector"])
    mix = new("ShaderNodeMixRGB")
    mix.location = (-262, 153)
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.92
    link(base, mix.inputs[1])
    link(tiles.outputs[0], mix.inputs[2])
    link(mix.outputs[0], p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value = 0.27
    p.inputs["Roughness"].default_value = 0.43
    relief = new("ShaderNodeBump")
    relief.location = (-330, -150)
    relief.inputs["Distance"].default_value = .0026 if kind=="ceramic" else 0.11
    relief.inputs["Strength"].default_value = 0.3
    link(tiles.outputs[1], relief.inputs["Height"])
    link(relief.outputs[0], p.inputs["Normal"])


def entry_finishes():
    # The real-time mesh separates paint and pavement by enough depth for a
    # distant camera. Ray tracing can resolve the true millimetre-scale layers.
    polished = mats["metal"].copy()
    polished.name = "抛光不锈钢 · 校门与群英谱"
    shader = polished.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = 0.98
    shader.inputs["Roughness"].default_value = 0.075
    # The arch is a series of brushed panels. Only the round finial
    # uses the highly polished steel above.
    satin = mats["metal"].copy()
    satin.name = "拉丝不锈钢 · 拱梁包板"
    shader = satin.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = .36
    shader.inputs["Roughness"].default_value = .368
    shader.inputs["Anisotropic"].default_value = .37
    tree=satin.node_tree
    geom=tree.nodes.new('ShaderNodeNewGeometry')
    geom.location=(-1220,-161)
    axis=tree.nodes.new('ShaderNodeVectorMath')
    axis.operation='MULTIPLY'
    axis.inputs[1].default_value=(28.3,32.28,1.21)
    axis.location=(-968,-157)
    tree.links.new(geom.outputs['Position'],axis.inputs[0])
    grain=tree.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=1.37
    grain.inputs['Detail'].default_value=4.
    grain.location=(-687,-152)
    tree.links.new(axis.outputs[0],grain.inputs['Vector'])
    normal=tree.nodes.new('ShaderNodeBump')
    normal.location=(-322,-144)
    normal.inputs['Strength'].default_value=.123
    normal.inputs['Distance'].default_value=.012
    tree.links.new(grain.outputs['Fac'],normal.inputs['Height'])
    tree.links.new(normal.outputs[0],shader.inputs['Normal'])
    from exposure import road_finish
    roadpaint=road_finish(mats['stone'])
    for mesh, treatments in studio_finishes:
        for kind, vertices, faces in treatments:
            if kind.startswith("paint"):
                # Adjacent strokes meet at arrowheads and cross in the yellow
                # grid. Keep them a fraction of a millimetre apart so a ray
                # cannot hit two top faces at exactly the same distance.
                layer = int(kind.removeprefix("paint") or 0)
                for i in vertices:
                    position = mesh.vertices[i].co
                    position.z = 0.1183 + (position.z - 0.16) * 0.011 + 0.00076 * layer
            elif kind in ("roadstripe","edgeline"):
                # The old, flat surface used thicker layers. Millimetre
                # markings already follow today's inclined .118 m road.
                slot=mesh.materials.find(roadpaint.name)
                if slot<0:
                    mesh.materials.append(roadpaint)
                    slot=len(mesh.materials)-1
                for i in faces:
                    mesh.polygons[i].material_index=slot
            elif kind == "sphere":
                for i in faces:
                    mesh.polygons[i].use_smooth=True
            elif kind == "satin":
                slot = mesh.materials.find(satin.name)
                if slot < 0:
                    mesh.materials.append(satin)
                    slot=len(mesh.materials)-1
                for i in faces:
                    mesh.polygons[i].material_index=slot
            elif kind == "polished":
                mesh.materials.append(polished)
                for i in faces:
                    mesh.polygons[i].material_index = len(mesh.materials) - 1
                    mesh.polygons[i].use_smooth = True
        mesh.update()


def finish(scene, key):
    tiled_walls()
    tiled_walls("ceramic")
    if key=='east':
        if 'kiosk' in mats:
            m=mats['kiosk']
            t=m.node_tree
            p=t.nodes.get('Principled BSDF')
            p.inputs['Metallic'].default_value=.91
            p.inputs['Roughness'].default_value=.101
            clear=t.nodes.new('ShaderNodeBsdfTransparent')
            clear.inputs[0].default_value=(.83,.92,.94,1.)
            clear.location=(-30,-256)
            mix=t.nodes.new('ShaderNodeMixShader')
            mix.location=(312,192)
            out=t.nodes.get('Material Output')
            out.location=(571,194)
            mix.inputs[0].default_value=.34
            t.links.new(clear.outputs[0],mix.inputs[1])
            t.links.new(p.outputs[0],mix.inputs[2])
            t.links.new(mix.outputs[0],out.inputs[0])
        p=mats['glass'].node_tree.nodes.get('Principled BSDF')
        p.inputs['Roughness'].default_value=.113
        p.inputs['Metallic'].default_value=.31
        p.inputs['Coat Weight'].default_value=.33
        p.inputs['Coat Roughness'].default_value=.047
        if 'lime' in mats:
            m=mats['lime']
            p=m.node_tree.nodes.get('Principled BSDF')
            p.inputs['Base Color'].links[0].from_node.inputs[0].default_value=.82
    
    if key == "east":
        from wildlife import animate

        entry_finishes()
        animate(scene)
    for info in [
        ("mulch", "grass", .531, 4.22, .72, .031),
        ("grass", "grass", 3.87, 4.47, 0.58, 0.095),
        ("paving", "paving", 3.36, 4.97, 0.67, 0.048),
        ("asphalt", "asphalt", 4.6, 15.36, 0.92, 0.045),
        ("granite", "sandstone", 3.41, 3.6, 0.85, 0.11),
        ("stone", "plaster", 6.71, 4.5, 0.31, 0.021),
    ]:
        add_material(*info)
    # Reflection falloff on a mildly rippled opaque lake.
    for k in ["water", "reservoir"]:
        m = mats.get(k)
        if not m:
            continue
        tree = m.node_tree
        ns = tree.nodes
        p = ns.get("Principled BSDF")
        p.inputs["Metallic"].default_value = 0.42
        p.inputs["Roughness"].default_value = 0.15
        coord = ns.new("ShaderNodeNewGeometry")
        coord.location = (-960, -240)
        noise = ns.new("ShaderNodeTexNoise")
        noise.location = (-670, -200)
        noise.inputs["Scale"].default_value = 2.01
        noise.inputs["Detail"].default_value = 2.0
        tree.links.new(coord.outputs["Position"], noise.inputs["Vector"])
        b = ns.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 0.27
        b.inputs["Distance"].default_value = 0.044
        b.location = (-300, -236)
        tree.links.new(noise.outputs["Fac"], b.inputs["Height"])
        tree.links.new(b.outputs["Normal"], p.inputs["Normal"])
    tree = scene.world.node_tree
    bg = tree.nodes.get("Background")
    sky = tree.nodes.new("ShaderNodeTexEnvironment")
    sky.image = image("sky")
    sky.location = (-420, 161)
    tree.links.new(sky.outputs["Color"], bg.inputs[0])
    bg.inputs["Strength"].default_value = 1.71 if key=="east" else 1.48
    if key=="east":
        import exposure
        exposure.tune(scene,mats)
    scene.cycles.transparent_max_bounces = 64
    scene.render.resolution_x = 2048
    scene.render.resolution_y = 1280
    scene.cycles.samples = 32
    viewpoints = json.load(open("build/" + key + "-views.json"))
    folder = collection("00 航拍机位 · 与网页版同步")
    for v in viewpoints:
        name = "%02d · %s" % (v["id"], v["title"])
        ob = scene.camera if v["id"] == 0 else bpy.data.objects.new(name, bpy.data.cameras.new(name))
        if v["id"] == 0:
            for old in list(ob.users_collection):
                old.objects.unlink(ob)
            ob.name = name
        folder.objects.link(ob)
        ob.location = Vector(v["eye"])
        ob.rotation_euler = (Vector(v["aim"]) - ob.location).to_track_quat("-Z", "Y").to_euler()
        ob.data.lens = {7:25.65,22:27.15,26:26.032,27:17.69}.get(v['id'],30.91) if key=='east' else 30.91
        ob.data.clip_end = 14900
        ob.data.clip_start = 0.17
        ob.data.display_size = 4
        ob["地标介绍"] = v["caption"]
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene["制作说明"] = (
        "校园三维外景。学校公开照片与开放地图提供参考，模型含估算。按 F12 查看选定机位的 Cycles 渲染。"
    )
    scene["数据来源"] = "© OpenStreetMap contributors · ODbL 1.0 / Mapzen · USGS SRTM / Poly Haven · CC0"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.clip_end = 14900
                space.camera = scene.camera
                space.region_3d.view_distance = 614
                space.region_3d.view_location = (0, 90, 13)
                space.region_3d.view_perspective = "CAMERA"
                space.region_3d.view_camera_zoom = 18.0
                space.shading.light = "FLAT"
                space.shading.color_type = "VERTEX"
                space.shading.show_cavity = True
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = scene.camera
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/model/SZPU-" + key + ".blend", compress=True)
