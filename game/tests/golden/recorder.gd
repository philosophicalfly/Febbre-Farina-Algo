extends Node
## The recorder behind record.gd: golden runs of the offline driving, on ten World Tour tracks with three scripted cars.
##   godot --headless --path game -s res://tests/golden/record.gd               record
##   godot --headless --path game -s res://tests/golden/record.gd -- --check    compare
## Runs in real time: the driver before the shared simulation timed its rules by the wall clock.

const Brain := preload("res://tests/golden/script_brain.gd")
const TRACKS: Array[String] = ["wt_br_1", "wt_bo_2", "wt_us_2", "wt_it_1", "wt_no_1", "wt_is_2", "wt_ma_1", "wt_jp_1", "wt_au_3", "wt_aq_3"]
const TICKS := 1350
const FIELDS := 8
const DIR := "res://tests/golden/runs"
## [pace, metres behind the leader's start, metres right of the middle]
const GRID := [[0.9, 0.0, -1.2], [1.0, 9.0, -0.2], [1.1, 18.0, -1.0]]

var check := false
var world: ThemeWorld
var drivers: Array = []
var rows := PackedFloat32Array()
var at := -1
var tick := 0
var failures := 0


class Sampler:
	extends Node
	var owner_tree: Node

	func _physics_process(_dt: float) -> void:
		owner_tree.sample()


func _ready() -> void:
	check = OS.get_cmdline_user_args().has("--check")
	seed(7)
	var sampler := Sampler.new()
	sampler.owner_tree = self
	sampler.process_physics_priority = 100
	get_tree().root.add_child(sampler)


func _start(id: String) -> void:
	if world != null:
		world.free()
	for d: ArcadeDriver in drivers:
		d.car.free()
	drivers.clear()
	world = ThemeWorld.new()
	get_tree().root.add_child(world)
	world.map_id = id
	world.build()
	var game := get_tree().root.get_node(^"Game")
	var track := world.track
	var start := track.abs_s(track.nearest(world.spawn.origin), world.spawn.origin)
	for k in GRID.size():
		var spec: Dictionary = game.CARS[k]
		var car := (load(str(spec["scene"])) as PackedScene).instantiate() as Car
		car.controlled_by_player = false
		get_tree().root.add_child(car)
		car.place_at_rest(track.transform_at_abs(track.wrap_s(start - GRID[k][1]), GRID[k][2]))
		var driver := ArcadeDriver.new()
		driver.name = "ArcadeDriver"
		driver.world = world
		var brain := Brain.new()
		brain.pace = GRID[k][0]
		brain.phase = k * 2.1
		driver.brain = brain
		car.add_child(driver)
		drivers.append(driver)
	rows.clear()
	tick = 0


func sample() -> void:
	if drivers.is_empty() or tick >= TICKS:
		return
	for d: ArcadeDriver in drivers:
		rows.append_array(PackedFloat32Array([d._s, d._lat, d._v, d._yaw, d._crash_t, d.nitro, d.crashes, d.rolls]))
	tick += 1


func _process(_delta: float) -> void:
	if at >= 0 and tick < TICKS:
		return
	if at >= 0:
		_done(TRACKS[at])
	at += 1
	if at >= TRACKS.size():
		print("golden: %s, %d failures" % ["checked" if check else "recorded", failures])
		get_tree().quit(1 if failures > 0 else 0)
		set_process(false)
		return
	_start(TRACKS[at])


func _done(id: String) -> void:
	var path := "%s/%s.bin" % [DIR, id]
	var crashes := 0
	var rolls := 0
	for d: ArcadeDriver in drivers:
		crashes += d.crashes
		rolls += d.rolls
	if not check:
		DirAccess.make_dir_recursive_absolute(DIR)
		var f := FileAccess.open(path, FileAccess.WRITE)
		f.store_buffer(rows.to_byte_array())
		f.close()
		print("%-8s %d ticks, crashes %d, rolls %d" % [id, TICKS, crashes, rolls])
		return
	var want := FileAccess.get_file_as_bytes(path).to_float32_array()
	var worst := PackedFloat32Array()
	worst.resize(FIELDS)
	var first := -1
	for i in mini(want.size(), rows.size()):
		var diff := absf(want[i] - rows[i])
		if i % FIELDS == 0:
			diff = absf(wrapf(want[i] - rows[i], -world.track.length * 0.5, world.track.length * 0.5))
		worst[i % FIELDS] = maxf(worst[i % FIELDS], diff)
		if diff > 0.02 and first < 0:
			first = i / (FIELDS * GRID.size())
	var good := want.size() == rows.size() and first < 0
	if not good:
		failures += 1
	print("%-8s %s  worst s %.4f lat %.4f v %.4f yaw %.4f crash_t %.3f, crashes %d rolls %d%s" % [id, "ok  " if good else "FAIL",
			worst[0], worst[1], worst[2], worst[3], worst[4], crashes, rolls, "" if good else ", first at tick %d" % first])
