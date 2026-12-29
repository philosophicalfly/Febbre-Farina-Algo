extends SceneTree
## Times the drawing of World Tour tracks: the camera stands at the places of shots.gd, and the
## milliseconds a frame takes are averaged, per preset. The frames are drawn into a viewport of their
## own and never shown: macOS shows a hidden window's only once a second.
##   godot --path game -s res://tools/febbre/world/frametime.gd --resolution 1280x720 -- wt_br_1 wt_no_1

const ThemeWorld := preload("res://scripts/world/theme_world.gd")
const PRESETS := ["low", "medium", "high"]
const SPOTS := [0.06, 0.2, 0.4, 0.53, 0.72, 0.86] ## of the race distance
const SETTLE := 30 ## frames before a place is timed
const TIMED := 120

var ids: PackedStringArray
var world: Node3D
var camera: Camera3D
var view := SubViewport.new()


func _initialize() -> void:
	ids = OS.get_cmdline_user_args()
	view.size = Vector2i(1280, 720)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(view)
	world = ThemeWorld.new()
	world.map_id = ids[0]
	root.add_child(world)
	camera = Camera3D.new()
	camera.far = 2500.0
	camera.fov = 70.0
	view.add_child(camera)
	_time()


func _time() -> void:
	await process_frame # the game's autoloads are there now
	world.build()
	for preset: String in PRESETS:
		for id in ids:
			world.select_route(id)
			Quality.apply(preset, root, world)
			view.msaa_3d = root.msaa_3d
			view.screen_space_aa = root.screen_space_aa
			view.mesh_lod_threshold = root.mesh_lod_threshold
			var took := 0
			for spot: float in SPOTS:
				_stand(spot)
				await physics_frame # High drops its tufts on the road's collision
				await process_frame
				for i in 4:
					world._process(0.0) # the world culls a quarter of its blocks a call
				for frame in SETTLE:
					RenderingServer.force_draw(false)
				var from := Time.get_ticks_usec()
				for frame in TIMED:
					RenderingServer.force_draw(false)
				RenderingServer.force_sync()
				took += Time.get_ticks_usec() - from
			printerr("%s %s %.2f ms, %d triangles" % [id, preset, took / 1000.0 / (TIMED * SPOTS.size()),
					view.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)])
	quit()


func _stand(spot: float) -> void:
	var track: RefCounted = world.track
	var s: float = track.start_s + spot * (track.length if world.closed else track.span() - track.start_s)
	var here: Vector3 = track.position_at_abs(s, 0.0)
	var ahead: Vector3 = track.forward_at_abs(s)
	camera.look_at_from_position(here - ahead * 7.0 + Vector3.UP * 3.0, here + ahead * 20.0 + Vector3.UP, Vector3.UP)
	camera.current = true
