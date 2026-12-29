extends SceneTree
## Writes the game's workshop (game/scripts/ui/widgets/garage_view.gd) for the site's garage:
##
##   HOME=/tmp/febbre godot --path game -s "$PWD/site/scripts/export-workshop.gd" -- OUT
##
## Into the folder OUT go room.bin (vertices, corners, then position, normal and colour of each vertex, then
## the corners), roller.bin, floor-dark.png, wall-dark.png and game.png, a picture to compare the site with.
## Then run build-workshop.mjs on the folder.
const SIZE := Vector2i(1600, 1000)
const DETAIL := 0.3 ## of the exported room: the game's own has a million triangles
var out := ""
var frames := 0
var full: SubViewportContainer
var light: SubViewportContainer

func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]

func _process(_d: float) -> bool:
	frames += 1
	if frames == 10:
		root.get_node(^"Game").set_setting("quality", "high")
		full = _workshop(1.0)
		light = _workshop(DETAIL)
	if frames < 40:
		return false
	full.view.get_texture().get_image().save_png(out + "/game.png")
	_write(_largest(light.view), "room.bin")
	_write(_largest(light._rollers[0][0]), "roller.bin")
	for r: Array in light._rollers:
		print("roller at ", r[0].global_position)
	for which: String in ["floor_dark", "wall_dark"]:
		var picture: Image = (full._skin.get_shader_parameter(which) as Texture2D).get_image()
		picture.save_png("%s/%s.png" % [out, which.replace("_", "-")])
	quit()
	return true

func _workshop(detail: float) -> SubViewportContainer:
	var game := root.get_node(^"Game")
	var view: SubViewportContainer = load("res://scripts/ui/widgets/garage_view.gd").new() # not preloaded: it needs the running game
	view.detail = detail
	view.car_at = Vector2.ZERO
	view.size = SIZE
	root.add_child(view)
	view.show_car(game.CARS[0], [Color("cf1420"), Color("cf1420")])
	view.running(true)
	return view

## The joined mesh is the biggest that hangs directly in a room or a roller.
func _largest(home: Node) -> Mesh:
	var joined := home.find_children("*", "MeshInstance3D", true, false).filter(func(n: MeshInstance3D) -> bool:
			return n.mesh is ArrayMesh and n.material_override == light._skin)
	joined.sort_custom(func(a: MeshInstance3D, b: MeshInstance3D) -> bool: return a.mesh.surface_get_array_len(0) > b.mesh.surface_get_array_len(0))
	return joined[0].mesh

func _write(mesh: Mesh, file: String) -> void:
	var a := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var colours: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var corners: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(points.size()))
	var f := FileAccess.open("%s/%s" % [out, file], FileAccess.WRITE)
	f.store_32(points.size())
	f.store_32(corners.size())
	f.store_buffer(points.to_byte_array())
	f.store_buffer(normals.to_byte_array())
	f.store_buffer(colours.to_byte_array())
	f.store_buffer(corners.to_byte_array())
	print(file, " ", points.size(), " ", corners.size() / 3)
