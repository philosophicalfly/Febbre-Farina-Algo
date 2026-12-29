"""The garage strip pictures (assets/ui/cars/<id>.png), rendered in Blender so no window is needed.
The same view as tools/build/car_thumbs.gd (yaw 38, pitch 11, lens 24 deg, standing on the bottom
margin), flat cel colours with an ink outline. Paint comes from each car's entry in game.gd.

    blender --background --factory-startup --python tools/febbre/car_thumbs_blender.py -- [ids]
"""
import math
import os
import re
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from plate_render import letter_plates

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
game = open(os.path.join(ROOT, "scripts", "autoload", "game.gd"), encoding="utf-8").read()
PAINT = dict(re.findall(r'"id": "(\w+)",[^{]*?"paints": \[Color\("(\w{6})"\)', game, re.S))
W, H = 464, 224


def lin(h):
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1.0,)


ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for cid in ids or list(PAINT):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "car", cid + ".glb"))
    for m in bpy.data.materials:
        base = m.name.split(".")[0]
        flat = {"Paint": PAINT[cid], "Paint2": PAINT[cid], "Glass": "2c3a56"}.get(base)
        if base == "Window":
            m.diffuse_color = lin("0c0e12")[:3] + (0.78,)
            continue
        if flat:
            m.diffuse_color = lin(flat)
        elif m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    m.diffuse_color = n.inputs["Base Color"].default_value
    letter_plates(ROOT, "farina" if (ids or list(PAINT)).index(cid) % 2 else "febbre")
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.45
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "TEXTURE"
    sh.show_object_outline = True
    sh.object_outline_color = (0.023, 0.016, 0.036)
    sh.show_specular_highlight = True
    scene.display.render_aa = "32"
    pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    centre = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    yaw, pitch = math.radians(38.0), math.radians(11.0)
    # ahead of the nose (+Y here), turned to the car's left (-X), raised
    way = Vector((-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(24.0)
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    rot = cam.rotation_euler.to_matrix()
    right, up = rot.col[0], rot.col[1]
    ty = math.tan(math.radians(12.0))
    tx = ty * W / H
    # the nearest distance and shift that hold every vertex, 6 px of air, the car on the bottom edge
    mx, my = tx * (1 - 12 / W), ty * (1 - 12 / H)
    rel = [((p - centre).dot(right), (p - centre).dot(up), (p - centre).dot(way)) for p in pts]
    lo, hi = 1.0, 60.0
    for _ in range(50):
        d = (lo + hi) / 2
        left = max(u - mx * (d - w) for u, v, w in rel)
        rightmost = min(u + mx * (d - w) for u, v, w in rel)
        bottom = min(v + my * (d - w) for u, v, w in rel)
        top = max(v - my * (d - w) for u, v, w in rel)
        lo, hi = (lo, d) if left <= rightmost and top <= bottom else (d, hi)
    d = hi
    sx = (max(u - mx * (d - w) for u, v, w in rel) + min(u + mx * (d - w) for u, v, w in rel)) / 2
    sy = min(v + my * (d - w) for u, v, w in rel)
    cam.location = centre + way * d + right * sx + up * sy
    scene.render.filepath = os.path.join(ROOT, "assets", "ui", "cars", cid + ".png")
    bpy.ops.render.render(write_still=True)
    print("THUMB", cid, flush=True)
