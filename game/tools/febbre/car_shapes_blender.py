"""The car silhouettes of the screen transitions (assets/ui/cars/shapes/<id>_side.png, nose to the
right, and <id>_top.png, nose up): white on nothing, one scale for all cars. Glass, tyres and dark
trim are left open, so each car still reads as itself.

    blender --background --factory-startup --python tools/febbre/car_shapes_blender.py -- [ids]
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARS = os.path.join(ROOT, "assets", "models", "car")
OUT = os.path.join(ROOT, "assets", "ui", "cars", "shapes")
OPEN = ("Window", "Glass", "Trim", "Rubber", "Seat", "Dash", "Plate")
PX_M = 110  # pixels per metre
# view: picture size in metres, middle of the picture, and the camera's right, up and back axes
VIEWS = {
    "side": ((4.8, 1.6), (10, 0, 0.76), ((0, 1, 0), (0, 0, 1), (1, 0, 0))),
    "top": ((2.2, 4.8), (0, 0, 10), ((1, 0, 0), (0, 1, 0), (0, 0, 1))),
}


def shoot(name, view):
    (wide, high), place, axes = VIEWS[view]
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = round(wide * PX_M), round(high * PX_M)
    scene.camera.matrix_world = Matrix.Translation(place) @ Matrix(axes).transposed().to_4x4()
    scene.camera.data.ortho_scale = max(wide, high)
    path = scene.render.filepath = os.path.join(OUT, f"{name}_{view}.png")
    bpy.ops.render.render(write_still=True)
    # white where the picture is white, open where it is black
    image = bpy.data.images.load(path)
    px = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, 3] *= px[:, 0]
    px[:, :3] = 1.0
    image.pixels.foreach_set(px.ravel())
    image.save()


os.makedirs(OUT, exist_ok=True)
ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for cid in ids or sorted(f[:-4] for f in os.listdir(CARS) if f.endswith(".glb") and not f.endswith("_hi.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CARS, cid + ".glb"))
    for m in bpy.data.materials:
        shade = 0.0 if m.name.split(".")[0] in OPEN else 1.0
        m.diffuse_color = (shade, shade, shade, 1.0)
    scene = bpy.context.scene
    scene.camera = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(scene.camera)
    scene.camera.data.type = "ORTHO"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.display.shading.light, scene.display.shading.color_type = "FLAT", "MATERIAL"
    scene.display.render_aa = "32"
    for view in VIEWS:
        shoot(cid, view)
    print("SHAPES", cid, flush=True)
