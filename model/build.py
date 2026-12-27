"""Run with Blender --background --factory-startup --python-exit-code 1 --python model/build.py -- east"""

import bpy, sys, os, time

sys.path[:0] = [os.path.abspath(x) for x in [".bdeps", "tools", "model"]]
from campus import *
import grades
from shapely.geometry import mapping

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
key = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "east"
if key == "east":
    grades.enabled=True
    area, ag, road, side = east()
else:
    from parks import other

    area, ag, road, side = other(key)
make_text()
flush()
if key=="east":
    import avenue
    avenue.instantiate()
    import woodland
    woodland.instantiate()
print(
    "ASSEMBLED",
    len(bpy.data.objects),
    "meshes",
    sum(len(m.polygons) for m in bpy.data.meshes),
    "faces",
    len(trees),
    "trees",
    time.time() - t0,
    flush=True,
)
footprints = [g for k, g in ag.items() if "building" in geo.areas[k][1]]
if key=="east":
    import halls
    footprints=[g.difference(halls.shaft()) if g.intersects(halls.shaft()) else g for g in footprints]
with open("build/" + key + "-land.json", "w") as f:
    json.dump(
        dict(
            trees=trees,
            avenue=avenue.locations if key=="east" else [],
            woodland=woodland.sites if key=='east' else [],
            parking=__import__('residential_streets').parking if key=='east' else [],
            cycles=__import__('residential_streets').layout if key=='east' else [],
            wells=__import__('residential_streets').wells if key=='east' else [],
            bars=__import__('residential_streets').speed_bars if key=='east' else [],
            rails=__import__('residential_streets').rail_feet if key=='east' else [],
            terraces=[mapping(g) for g in __import__('residential_streets').terraces] if key=='east' else [],
            barriers=[list(b.exterior.coords) for b in __import__('residential_streets').blocks] if key=='east' else [],
            foot=[mapping(g) for g in footprints],
            area=mapping(area),
            roads=mapping(road),
            side=mapping(side),
        ),
        f,
    )
bpy.ops.object.camera_add(location=(745, -295, 475))
cam = bpy.context.object
scene.camera = cam
cam.rotation_euler = (Vector((0, 110, 8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 46
cam.data.clip_end = 5000
scene.render.engine = "CYCLES"
scene.cycles.samples = 18
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_x = 1600
scene.render.resolution_y = 950
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Shenzhen · clear")
scene.world.use_nodes = True
node = scene.world.node_tree.nodes.get("Background")
node.inputs["Strength"].default_value = 0.68
node.inputs["Color"].default_value = (0.7, 0.82, 1.0, 1.0)
bpy.ops.object.light_add(type="SUN", location=(300, -400, 600))
sun = bpy.context.object
sun.data.energy = 3.7 if key=='east' else 3.45
sun.data.angle = 0.027 if key=='east' else 0.072
sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
sun.data.color = (1,.95,.868) if key=='east' else (1,0.905,.747)
scene.view_settings.view_transform = "AgX"
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type == "VIEW_3D":
            a.spaces.active.clip_end = 6000
            a.spaces.active.clip_start = 0.19
            a.spaces.active.region_3d.view_perspective = "CAMERA"
            a.spaces.active.shading.color_type = "VERTEX"
            a.spaces.active.shading.show_cavity = True
            a.spaces.active.overlay.show_overlays = False
bpy.ops.export_scene.gltf(
    filepath=ROOT + "/build/" + key + ".glb",
    export_format="GLB",
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False,
    export_vertex_color="ACTIVE",
    export_yup=True,
    export_image_format="AUTO",
    export_normals=True,
)
print("GLB", time.time() - t0)

from studio import finish

finish(scene, key)
print("SAVED", time.time() - t0, flush=True)
