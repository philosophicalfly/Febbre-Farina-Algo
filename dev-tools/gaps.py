# render exported cars on magenta with back faces culled: any magenta inside the car is a hole
import bpy, sys, os, math
from mathutils import Vector
G = os.environ.get("CAR_ROOT", "/userdata/roms/ports/FebbreFarina/game")
T = "/userdata/system/febbre-farina-tools/renders"
for cid in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"{G}/assets/models/car/{cid}.glb")
    bpy.data.materials["Window"].diffuse_color[3] = 1.0  # see-through windows are not holes
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 800, 500
    sc.view_settings.view_transform = "Standard"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_backface_culling = "STUDIO", "MATERIAL", True
    sc.world = bpy.data.worlds.new("w")
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 120
    sc.render.resolution_x, sc.render.resolution_y = 1200, 750
    for name, az, el, d in (("a", 40, 20, 10), ("b", 90, 6, 10), ("c", 140, 22, 10), ("d", 60, 50, 10), ("e", 180, 14, 10)):
        a, e = math.radians(az), math.radians(el)
        loc = Vector((d * math.cos(e) * math.sin(a), d * math.cos(e) * math.cos(a), d * math.sin(e) + 0.7))
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.7)) - loc).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{T}/gap_{cid}_{name}.png"
        bpy.ops.render.render(write_still=True)
