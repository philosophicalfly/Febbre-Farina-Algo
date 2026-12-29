extends SceneTree
## Stands a camera on each World Tour road and saves what it sees: two places in every sector, or
## with "items" one look at each of the track's own things.
##   godot --path game -s res://tools/febbre/world/shots.gd --resolution 960x540 -- <out dir> [items] [ids ...]
## "at=1.05,1.5" picks the places, as shares of the race (beyond 1: past the finish of an open road),
## "bridges" looks at every bridge from the road and from the side,
## "from=<dir>" looks at generated tracks kept there, "low" or "high" draws them as that preset does
## (without either: as Medium does).

const ThemeWorld := preload("res://scripts/world/theme_world.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
var spots: Array = [0.06, 0.2, 0.4, 0.53, 0.72, 0.86] ## of the race distance
const SETTLE := 6 ## frames for a view to be drawn

var out := ""
var by_item := false
var quality := "medium"
var bridges := false
var kept_in := "" ## generated tracks to look at
var items: Array = [] ## of the track being shot, when looking at its things
var ids: Array = []
var world: Node3D
var camera: Camera3D
var track_at := 0
var spot := 0
var waited := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[0]
	ids = args.slice(1)
	by_item = "items" in ids
	ids.erase("items")
	bridges = "bridges" in ids
	ids.erase("bridges")
	for q: String in ["low", "high"]:
		if q in ids:
			quality = q
			ids.erase(q)
	for a: String in ids.filter(func(i: String) -> bool: return i.begins_with("at=")):
		spots = Array(a.trim_prefix("at=").split_floats(","))
		ids.erase(a)
	for a: String in ids.filter(func(i: String) -> bool: return i.begins_with("from=")):
		kept_in = a.trim_prefix("from=")
		ids.erase(a)
	if ids.is_empty():
		for f in DirAccess.get_files_at("res://assets/world/tracks"):
			if f.ends_with(".road.gz"):
				ids.append(f.trim_suffix(".road.gz"))
	ids.sort()
	DirAccess.make_dir_recursive_absolute(out)
	world = ThemeWorld.new()
	world.map_id = ids[0]
	root.add_child(world)
	camera = Camera3D.new()
	camera.far = 2500.0
	camera.fov = 70.0
	root.add_child(camera)


func _process(_delta: float) -> bool:
	if not world.is_built:
		if kept_in != "":
			AlgoLib.dir = kept_in # (the Game autoload has set its own by now)
		world.build()
		world.set_quality(quality)
		camera.make_current()
		_aim()
		waited = -90 # the first views wait for the shaders and the land
		return false
	waited += 1
	if waited < SETTLE:
		return false
	var label := str(items[spot]["id"]) if by_item else str(spot)
	RenderingServer.force_draw() # a covered window is not drawn by itself
	root.get_texture().get_image().save_png("%s/%s_%s.png" % [out, ids[track_at], label])
	spot += 1
	if spot == (items.size() if by_item else spots.size()):
		spot = 0
		track_at += 1
		if track_at == ids.size():
			print("%d tracks shot" % ids.size())
			quit()
			return true
		world.select_route(ids[track_at])
	_aim()
	return false


func _aim() -> void:
	var t: RefCounted = world.track
	var s: float
	if bridges:
		if spot == 0:
			spots = _bridge_views(t)
		var view: Array = spots[spot] 
		camera.look_at_from_position(view[0], view[1])
		waited = 0
		return
	var target := Vector3.ZERO
	if by_item:
		if spot == 0:
			items = JSON.parse_string(FileAccess.get_file_as_string(
					"res://assets/world/tracks/%s.json" % ids[track_at]))["world"]["items"]
		s = float(items[spot]["s"]) - 38.0
		var p: Array = items[spot]["pos"]
		target = Vector3(p[0], float(p[1]) + 4.0, p[2])
	else:
		s = t.start_s + t.length * spots[spot]
	s = fposmod(s, t.length) if t.closed else s
	camera.position = t.position_at_abs(s, 0.0) + Vector3.UP * 3.2
	if not by_item:
		target = t.position_at_abs(fposmod(s + 30.0, t.length) if t.closed else s + 30.0, 0.0) + Vector3.UP * 2.0
	camera.look_at(target)
	waited = 0


## [camera, target] twice for each bridge of the track.
func _bridge_views(t: RefCounted) -> Array:
	var out_: Array = []
	var from := -1
	for i in t.count:
		var on: bool = t.flags(i) & 1 == 1
		if on and from < 0:
			from = i
		elif not on and from >= 0:
			var mid: int = (from + i) / 2
			out_.append([t.point(from - 14) + Vector3.UP * 4.0, t.point(mid) + Vector3.UP * 2.0])
			out_.append([t.point(mid) + t.right(mid) * 105.0 - t.forward(mid) * 60.0 + Vector3.UP * 14.0, t.point(mid) - Vector3.UP * 9.0])
			from = -1
	return out_
