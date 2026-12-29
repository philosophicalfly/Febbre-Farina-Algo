"""Doubles the polygons of an existing car GLB: rounds curved surfaces (one Catmull-Clark level)
while keeping creases, panel edges and decals where they are.
   blender -b --factory-startup --python tools/febbre/upres.py -- in.glb out.glb"""
import math
import sys

import bmesh
import bpy

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
done = set()
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    me = ob.data
    if me.name in done or len(me.polygons) < 4:
        continue
    done.add(me.name)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(12), angle_shape_threshold=math.radians(60),
                             cmp_materials=True, cmp_sharp=True)
    crease = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
    for e in bm.edges:
        hard = len(e.link_faces) != 2 or e.calc_face_angle(0.0) > math.radians(28) \
            or e.link_faces[0].material_index != e.link_faces[1].material_index
        e[crease] = 1.0 if hard else 0.0
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(30))
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    mod = ob.modifiers.new("up", "SUBSURF")
    mod.levels = mod.render_levels = 1
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_apply=True, export_yup=True)
print("[upres] done", dst)
