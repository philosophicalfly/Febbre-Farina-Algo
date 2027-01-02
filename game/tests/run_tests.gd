extends SceneTree
## godot --headless --path <game or server tree> -s res://tests/run_tests.gd -- [net|sim|ui|all]
## One line per failed check, a summary, exit code 1 on any failure.

const SUITES := {"net": ["res://tests/net/test_codec.gd", "res://tests/net/test_rooms.gd", "res://tests/net/test_clock.gd", "res://tests/net/test_race.gd", "res://tests/net/test_launch.gd", "res://tests/net/test_rules.gd", "res://tests/net/test_update.gd"],
		"sim": ["res://tests/sim/test_sim.gd", "res://tests/sim/test_parity.gd", "res://tests/sim/test_round.gd"],
		"ui": ["res://tests/ui/test_shot_rig.gd", "res://tests/ui/test_car_selector.gd", "res://tests/ui/test_car_locks.gd", "res://tests/ui/test_world_tour.gd", "res://tests/ui/test_sectors.gd", "res://tests/ui/test_chase_camera.gd", "res://tests/ui/test_generated_tracks.gd", "res://tests/ui/test_shaders.gd", "res://tests/ui/test_wheel_fx.gd", "res://tests/ui/test_world_build.gd", "res://tests/ui/test_sky_light.gd", "res://tests/ui/test_sun_air.gd", "res://tests/ui/test_live_lights.gd", "res://tests/ui/test_tip_card.gd", "res://tests/ui/test_grid.gd", "res://tests/ui/test_players.gd", "res://tests/ui/test_track_views.gd", "res://tests/ui/test_garage.gd", "res://tests/ui/test_pilot.gd", "res://tests/ui/test_splash.gd", "res://tests/ui/test_car_sound.gd", "res://tests/ui/test_rain.gd"]}

## A script error ends a test without a word: it counts as a failure.
class Errors extends Logger:
	var runner: SceneTree

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT:
			runner.ok.call_deferred(false, "script error at %s:%d: %s" % [file, line, rationale if rationale != "" else code])


var checks := 0
var failures := 0
var _suite := ""


func _initialize() -> void:
	var errors := Errors.new()
	errors.runner = self
	OS.add_logger(errors)
	var wanted := OS.get_cmdline_user_args()
	await process_frame # from now on what a test adds to the root is ready at once
	for key: String in SUITES:
		if not wanted.is_empty() and not wanted.has(key) and not wanted.has("all"):
			continue
		if key == "ui" and not DirAccess.dir_exists_absolute("res://scripts/ui"):
			continue # the server tree has no menus
		for path: String in SUITES[key]:
			_suite = path.get_file()
			var script: GDScript = load(path)
			if script == null or not script.can_instantiate():
				ok(false, "suite did not load")
				continue
			var suite: Object = script.new()
			for m: Dictionary in suite.get_method_list():
				if str(m["name"]).begins_with("test_"):
					var before := checks
					suite.call(m["name"], self)
					ok(checks > before, "%s checked nothing" % m["name"])
	await process_frame # errors are counted a frame late
	OS.remove_logger(errors)
	print("%d checks, %d failed" % [checks, failures])
	quit(1 if failures > 0 or checks == 0 else 0)


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL %s: %s" % [_suite, what])
