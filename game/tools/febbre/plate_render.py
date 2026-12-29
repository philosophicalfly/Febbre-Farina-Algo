"""Letters the blank number plates for the Blender renders (box art and garage cards), as
scripts/fx/car_plates.gd does in the game."""
import os

import bpy


def letter_plates(root, word):
    """Planar coordinates on the blank "Plate" faces, textured with the game's own plate."""
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        slots = [i for i, sl in enumerate(o.material_slots) if sl.material and sl.material.name.startswith("Plate")]
        faces = [p for p in o.data.polygons if p.material_index in slots]
        uv = o.data.uv_layers.active or o.data.uv_layers.new()
        for end in (1, -1):  # front (+y), rear
            group = [p for p in faces if (o.matrix_world @ p.center).y * end > 0 and (o.matrix_world.to_3x3() @ p.normal).y * end > 0.6]
            pts = [o.matrix_world @ o.data.vertices[v].co for p in group for v in p.vertices]
            if not pts:
                continue
            x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
            z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
            for p in group:
                for li in p.loop_indices:
                    v = o.matrix_world @ o.data.vertices[o.data.loops[li].vertex_index].co
                    u = (x1 - v.x) / (x1 - x0) if end == 1 else (v.x - x0) / (x1 - x0)
                    uv.data[li].uv = (u, (v.z - z0) / (z1 - z0))
    for m in bpy.data.materials:
        if m.name.startswith("Plate"):
            m.use_nodes = True
            node = m.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(os.path.join(root, "assets", "textures", "plates", word + ".png"))
            m.node_tree.nodes.active = node
