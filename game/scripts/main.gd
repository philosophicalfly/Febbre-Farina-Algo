extends Node
## Main scene: owns the world, the car, the cameras, the screen passes and the UI layer, and
## drives the game state (docs/CONTRACTS.md, docs/UI.md). The world (ThemeWorld) is
## built once behind the boot cover and kept; every drive selects the track it loads
## (`select_route`).
##
##   BOOT -> MENU        an autopilot car laps a track under the flyover camera behind
##                       the title screen
##   start -> LOADING    ink covers the screen while the car is placed at rest on the grid
##   -> INTRO            camera swoop onto the car, letterboxed
##   -> COUNTDOWN        the car is held in neutral, throttle revs it
##   -> RACING
##   -> FINISHED         slow-motion beat; the cars race on (the players' under AI) while the
##                       camera orbits the player's car behind the results card
##
## A race (Game.MODE_RACE) puts the fifteen rivals (Game.rival_field) on a grid with the player's car,
## in the order of Game.starting_order, each driven by a RivalBrain; every car collides with
## the others (Car.car_contacts) and a RaceField times them all. Past the line they race on.

const TrackViews := preload("res://scripts/ui/widgets/track_views.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const UI_ROOT := preload("res://scenes/ui/ui_root.tscn")
const RenderSize := preload("res://scripts/game/render_size.gd")
const Pointer := preload("res://scripts/ui/widgets/pointer.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarSpecs := preload("res://scripts/sim/car_specs.gd")
const Celebration := preload("res://scripts/ui/widgets/celebration.gd")
const INTRO_TIME := 3.4
const BARS_LEAD := 1.2 ## seconds before the end of the intro at which the letterbox opens
## Minimum time the loading card stays up: its brush animation plays, first-use shaders
## compile and the placed car settles on its springs behind the ink.
const MIN_COVER := 0.75
## Race grid: slot 0 (pole) on the route's spawn, each next slot RACE_GRID_GAP metres further
## back, alternating RACE_GRID_LAT metres left and right of the centre line.
const RACE_GRID_GAP := 5.0
const RACE_GRID_LAT := 2.2
const RACE_TICKS := 60
## A rival's name tag shows within NAME_TAG_RANGE metres of the camera: the cars around you, not
## a pack further up the road, whose tags would pile up into one smear.
const NAME_TAG_RANGE := 16.0

var ui: CanvasLayer
var post: PostFX
var _curtain: ColorRect ## black between two laps of a finished car's road
const LOOP_FADE := 0.4
var render_size: Node
var chase: ChaseCamera
var cine: CineCamera
## Static shot over the car at a branch gate as it opens (the Continue beat).
var gate_cam: Camera3D
var map: MapWorld
var car: Car
var fx: CarFX
var session: RaceSession
var autopilot: Autopilot
var menu_stage: MenuStage
## A race: its timing, the rivals' cars and their wheel effects (empty outside a race).
var race: RaceField
var rivals: Array[Car] = []
var rival_fx: Array[CarFX] = []

const SplitView := preload("res://scripts/game/split_view.gd")
## Longest the first player home waits for the other one before the results (s).
var mates: Array[Car] = [] ## split screen: players 2 to 4
var _ticks: int = Engine.physics_ticks_per_second ## the project's own
var car2: Car: ## player 2's (null alone)
	get:
		return mates[0] if not mates.is_empty() else null
var bubbles: Bubbles ## the rivals' speech, in a race
var _split: CanvasLayer

var _run: int = 0
const OnlineSession := preload("res://scripts/net/online_session.gd")
var online: OnlineSession
var curtain: Node ## the maker's logo (ui/screens/daleo.gd), over everything while the game gets ready; null without it
var _online_drivers: Array = [] ## by slot
var _busy: bool = false
var _time_tween: Tween
var _cam_tween: Tween


func _ready() -> void:
	ui = UI_ROOT.instantiate()
	add_child(ui)
	render_size = RenderSize.new()
	add_child(render_size)
	add_child(Pointer.new())
	post = PostFX.new()
	post.name = "PostFX"
	add_child(post)
	chase = ChaseCamera.new()
	chase.name = "ChaseCamera"
	add_child(chase)
	cine = CineCamera.new()
	cine.name = "CineCamera"
	add_child(cine)
	gate_cam = Camera3D.new()
	gate_cam.name = "GateCamera"
	gate_cam.fov = 52.0
	gate_cam.near = 0.1
	add_child(gate_cam)
	Game.start_requested.connect(_on_start_requested)
	Game.restart_requested.connect(_on_restart_requested)
	Game.menu_requested.connect(_on_menu_requested)
	menu_stage = MenuStage.new()
	menu_stage.name = "MenuStage"
	add_child(menu_stage)
	online = OnlineSession.new()
	online.name = "Online"
	add_child(online)
	Game.online = online
	online.race_ready.connect(_on_online_race)
	online.countdown.connect(_on_online_countdown)
	online.results_in.connect(_on_online_results)
	online.race_over.connect(func() -> void:
		ui.results.hide_result(true)
		_on_menu_requested())
	online.closed.connect(func(_why: String) -> void:
		if not _online_drivers.is_empty():
			Game.request_menu())
	Game.menu_view_changed.connect(_on_menu_view_changed)
	Game.settings_changed.connect(_on_settings_changed)
	get_window().size_changed.connect(func() -> void:
		Quality.apply_render_scale(str(Game.get_setting("quality")), get_window()))
	Quality.apply_render_scale(str(Game.get_setting("quality")), get_window())
	RenderingServer.set_default_clear_color(UITheme.NIGHT) # all there is behind the menu before the first track
	Game.forge.world.changed.connect(_on_tracks_built)
	ui.transition.cover(0.01)
	_busy = true
	var args := OS.get_cmdline_user_args()
	if curtain != null: # not in a test that brings its own tree
		await ui.play_splash(curtain)
	_enter_menu(_street(), _run)
	_online_arguments(args)


## `--server host:port` points Online somewhere else; `--join CODE` goes straight into a room.
func _online_arguments(args: PackedStringArray) -> void:
	var at := args.find("--server")
	if at >= 0 and at + 1 < args.size():
		online.server = args[at + 1]
	at = args.find("--join")
	if at < 0 or at + 1 >= args.size():
		return
	while Game.state != Game.State.MENU:
		await get_tree().process_frame
	Game.request_online()
	online.open(str(Game.get_setting("online_name")),
			[OnlineSession.P.Msg.JOIN, {"code": args[at + 1], "colour": int(Game.get_setting("car_color")),
			"car": maxi(Game.CARS.find(Game.get_car(str(Game.get_setting("car_id")))), 0), "gems": Game.car_gems()}])


func _process(_delta: float) -> void:
	# (a camera that stays at the flag is not fast)
	var driving := car != null and chase.is_processing() and (Game.state == Game.State.RACING \
			or Game.state == Game.State.LIAISON)
	post.speed_target = PostFX.streaks(car) if driving else 0.0
	post.blur_target = PostFX.blur(car) if driving else 0.0
	post.lens.driving = driving
	post.lens.car = car
	post.lens.world = map as ThemeWorld


# ------------------------------------------------------------------ requests

func _on_start_requested(map_id: String, mode: String) -> void:
	if _busy:
		return
	_run += 1
	var run := _run
	_busy = true
	await ui.transition_out()
	if run == _run:
		_start_race(map_id, mode, run)


func _on_restart_requested() -> void:
	if _busy or map == null:
		return
	_run += 1
	var run := _run
	_busy = true
	var route := map.route_id
	await ui.transition_out()
	if run == _run:
		_start_race(route, str(Game.mode), run)


func _on_menu_requested() -> void:
	if _busy:
		return
	_run += 1
	var run := _run
	_busy = true
	await ui.transition_out()
	if run == _run:
		_enter_menu(_street(), run)


## Swaps the players' engine sounds when Settings picks another one.
func _refresh_engine() -> void:
	if car == null or not is_instance_valid(car):
		return
	_swap_engine(car, Game.engine_key())
	for k in mates.size():
		_swap_engine(mates[k], Game.engine_key(_car_of(k + 1)))


func _swap_engine(of: Car, key: String) -> void:
	var audio := of.get_node_or_null(^"CarAudio")
	if audio == null or of.engine_sound == key:
		return
	of.engine_sound = key
	var script: Script = audio.get_script()
	of.remove_child(audio)
	audio.queue_free()
	var fresh := Node3D.new()
	fresh.set_script(script)
	fresh.name = "CarAudio"
	fresh.set("duck_db", audio.get("duck_db"))
	of.add_child(fresh)


## The car (one of Game.CARS) of player `k`, 0 the first.
func _car_of(k: int) -> Dictionary:
	return Game.get_car(str(Game.get_setting(Game.car_key(k))))


func _on_settings_changed() -> void:
	_refresh_engine()
	if Game.state == Game.State.MENU:
		menu_stage.apply_car_settings()
	elif car != null:
		var c := Game.car_colors()
		car.set_livery(c["primary"], c["secondary"])
	_apply_quality()


## Title hub pages: the garage parks the menu car on the workshop's display spot under a showroom
## orbit (MenuStage; the car switch drives cars off and in there).
func _on_menu_view_changed(view: String) -> void:
	if Game.state == Game.State.MENU:
		menu_stage.set_view(view)


# ------------------------------------------------------------------ flows

## A race of a country already open, for the title screen to drive.
func _street() -> String:
	# the track already in is as good as any, and costs nothing to show
	if map != null:
		return map.route_id
	var here: Array = []
	for code: String in Game.world_tour.open:
		here.append_array(Game.world_tour.race_ids(code).filter(AlgoLib.built))
	return "" if here.is_empty() else here.pick_random()


## The first launch has no track built yet: the menu gets its street as soon as there is one.
func _on_tracks_built() -> void:
	if map != null or _busy or Game.state != Game.State.MENU:
		return
	var id := _street()
	if id != "":
		_show_track(id)
		menu_stage.enter(self)


func _enter_menu(map_id: String, run: int) -> void:
	var covered_at := Time.get_ticks_msec()
	_restore_time()
	Game.set_state(Game.State.LOADING)
	_clear_car()
	cine.stop()
	if map_id != "":
		_show_track(map_id)
		menu_stage.enter(self)
	post.letterbox_target = 0.0
	post.snap()
	await _hold_cover(covered_at)
	if run != _run:
		return
	Sound.play_music(&"menu")
	Sound.set_backdrop_mix(true, 0.01)
	Game.set_state(Game.State.MENU)
	_busy = false
	ui.transition_in()


## A drive from a route's spawn, placed at rest under the cover (screen covered on entry):
## Time Attack, a race (its grid), a retry.
func _start_race(route: String, mode: String, run: int) -> void:
	var covered_at := Time.get_ticks_msec()
	_restore_time()
	Game.set_state(Game.State.LOADING)
	_clear_car()
	cine.stop()
	TrackViews.clear()
	_show_track(route)
	var dice := RandomNumberGenerator.new()
	dice.randomize()
	(map as ThemeWorld).bottles = CarSim.bottle_spots(map.track, dice)
	_spawn_car(true, mode)
	if mode == Game.MODE_RACE:
		_spawn_race(route)
	Game.player_car = car
	Game.session = session
	Game.race = race
	chase.target = car
	car.launch_hold = true
	if car2 != null:
		await _start_split(route, mode, run, covered_at)
		return
	await _hold_cover(covered_at)
	if run != _run:
		return
	Game.notify_session_started(route, mode)
	Sound.set_backdrop_mix(false, 0.01)
	Sound.play_music(&"drive", 2.5)
	Game.set_state(Game.State.INTRO)
	post.letterbox_target = 1.0
	post.snap()
	chase.snap()
	cine.play_intro(car, INTRO_TIME, chase)
	# the bars are gone by the time the swoop lands
	get_tree().create_timer(INTRO_TIME - BARS_LEAD, false).timeout.connect(func() -> void:
		if run == _run:
			post.letterbox_target = 0.0)
	_busy = false
	ui.transition_in()
	await cine.intro_finished
	if run != _run:
		return
	chase.make_current()
	await _countdown(run)


## Two players: both views are built and drawn while the cover is still up, so the screen opens
## straight onto the split grid: no one-screen intro, no switch at the countdown.
func _start_split(route: String, mode: String, run: int, covered_at: int) -> void:
	post.letterbox_target = 0.0
	post.snap()
	chase.make_current()
	chase.snap()
	_split = SplitView.new()
	add_child(_split)
	_split.setup([car] + mates, map)
	_split.show_bubbles(bubbles)
	post.grade_layer.visible = false # covered by the two halves, so not drawn
	ui.set_hud_visible(false)
	for i in 20: # both viewports compile their shaders and settle behind the ink
		await get_tree().process_frame
		if run != _run:
			return
	await _hold_cover(covered_at)
	if run != _run:
		return
	Game.notify_session_started(route, mode)
	Sound.set_backdrop_mix(false, 0.01)
	Sound.play_music(&"drive", 2.5)
	_busy = false
	await ui.transition_in()
	if run != _run:
		return
	await get_tree().create_timer(0.5, false).timeout
	if run == _run:
		await _countdown(run)


## COUNTDOWN on the spot (the cars are held on the line), then RACING.
func _countdown(run: int) -> void:
	Game.set_state(Game.State.COUNTDOWN)
	for v in [3, 2, 1]:
		Game.notify_countdown(v)
		await get_tree().create_timer(1.0, false).timeout
		if run != _run:
			return
	Game.notify_countdown(0)
	car.launch_hold = false
	for rival in rivals:
		rival.launch_hold = false
	session.start_timer()
	if race != null:
		race.start()
	Game.set_state(Game.State.RACING)
	Game.notify_race_started()


# ------------------------------------------------------------------ online

## The server has set a grid and the track is here: build every car, each showing its slot of the
## predicted race.
func _on_online_race(grid: Dictionary) -> void:
	_run += 1
	var run := _run
	_busy = true
	var route := online.track_id
	await ui.transition_out()
	if run != _run:
		return
	if not online.racing: # it ended behind the cover
		_enter_menu(_street(), run)
		return
	var covered_at := Time.get_ticks_msec()
	_restore_time()
	Game.set_state(Game.State.LOADING)
	_clear_car()
	cine.stop()
	_show_track(route)
	(map as ThemeWorld).bottles = online.race.sim.bottles
	_spawn_online(grid)
	_apply_quality()
	Game.player_car = car
	Game.session = session
	Game.race = race
	chase.target = car
	chase.make_current()
	chase.snap()
	await _hold_cover(covered_at)
	if run != _run:
		return
	if not online.racing:
		_enter_menu(_street(), run)
		return
	Game.notify_session_started(route, Game.MODE_RACE)
	Sound.set_backdrop_mix(false, 0.01)
	Sound.play_music(&"drive", 2.5)
	Game.set_state(Game.State.COUNTDOWN)
	_busy = false
	ui.transition_in()
	online.drive()
	if not online.results.is_empty(): # it ended behind the cover
		_on_online_results()


func _spawn_online(grid: Dictionary) -> void:
	var mine: int = online.race.slot
	var rows: Array = grid["rows"]
	var field: Array = []
	for i in rows.size():
		var row: Dictionary = rows[i]
		var spec: Dictionary = Game.CARS[int(row["car"]) % Game.CARS.size()]
		var paint := Game.paint_of(spec, int(row["colour"]))
		var c := (load(str(spec["scene"])) as PackedScene).instantiate() as Car
		if i == mine:
			_detail(c)
		c.name = "PlayerCar" if i == mine else "Driver%d" % i
		c.controlled_by_player = i == mine
		c.with_audio = i == mine
		c.engine_sound = Game.engine_key()
		add_child(c)
		c.set_livery(paint["primary"], paint["secondary"])
		c.place_at_rest(_grid_slot(i))
		c.car_contacts = false
		var driver := ArcadeDriver.new()
		driver.name = "ArcadeDriver"
		driver.world = map as ThemeWorld
		driver.net = online
		driver.slot = i
		driver.exhausts = spec["exhaust"]
		c.add_child(driver)
		_online_drivers.append(driver)
		if i == mine:
			car = c
			var lights := CarLook.apply(c, hash([grid["seed"], i]))
			fx = CarFX.new()
			fx.name = "CarFX"
			add_child(fx)
			fx.setup(c, lights, map)
		else:
			c.add_child(_name_tag(str(row["name"])))
			rivals.append(c)
		field.append({"car": c, "info": {"name": row["name"], "team": spec["name"], "player": i == mine,
				"car_id": spec["id"], "colors": [paint["primary"], paint["secondary"]]}})
	PaceBot.flatten(rivals)
	for i in rows.size(): # the same people on everybody's screen
		if i != mine and rows[i]["id"] == 0:
			Pilot.seat_named(_online_drivers[i].car, str(rows[i]["name"]))
		elif i != mine:
			Pilot.seat_any(_online_drivers[i].car, hash([grid["seed"], i]))
	if mine < 0: # watching: follow the first car
		car = _online_drivers[0].car
	session = RaceSession.new()
	session.name = "Session"
	add_child(session)
	session.setup(map, car, Game.MODE_RACE)
	race = RaceField.new()
	race.name = "Race"
	race.reports = false
	race.car_finished.connect(_on_race_car_finished)
	add_child(race)
	race.setup(map, session, int(grid["laps"]))
	race.humans.assign(_online_drivers.filter(func(d: ArcadeDriver) -> bool: return rows[d.slot]["id"] != 0).map(func(d: ArcadeDriver) -> Car: return d.car))
	for entry: Dictionary in field:
		race.add(entry["car"], entry["info"])
	if race.player == null:
		race.player = race.entrants[0]


func _on_online_countdown(value: int) -> void:
	if session == null:
		return
	Game.notify_countdown(value)
	if value == 0:
		session.start_timer()
		race.start()
		Game.set_state(Game.State.RACING)
		Game.notify_race_started()


## The race is over for everybody: on to the results, as offline.
func _on_online_results() -> void:
	if _online_drivers.is_empty() or _busy or Game.state == Game.State.FINISHED:
		return
	var run := _run
	await ui.close_race()
	if run != _run or not online.racing:
		return
	Game.set_state(Game.State.FINISHED)
	var result := online.result()
	result["top_speed_kmh"] = session.top_speed_kmh
	ui.results.show_result(result)
	_orbit(run)


## What the prediction saw in its newest ticks, shown by the car it happened to.
func _physics_process(_delta: float) -> void:
	if _online_drivers.is_empty() or online.race == null:
		return
	for e: Array in online.race.events:
		if e[0] in ["knock", "pole", "crash", "pickup", "bump"] and e[1] < _online_drivers.size():
			if e[0] != "pickup" or e[1] == online.race.slot:
				(_online_drivers[e[1]] as ArcadeDriver).happened(e, _online_drivers)
	online.race.events.clear()


## The player lets go and the AI drives the car on round the track (the results play over it).
func _take_over(c: Car, flat_out := false) -> void:
	c.controlled_by_player = false
	var driver := c.get_node_or_null(^"ArcadeDriver") as ArcadeDriver
	if driver != null:
		driver.take_over(flat_out)


## A finished car runs out of road (one from a start to a finish): round it again.
## The player's own car goes back behind a fade. Any other (a rival, or a player whose half of the
## screen stays at the flag) just leaves the picture.
func _on_road_ending(driver: ArcadeDriver) -> void:
	if driver.car != car or _split != null:
		driver.car.visible = false
		driver.to_start()
		return
	if _curtain == null:
		var layer := CanvasLayer.new()
		layer.layer = 5 # over the world, under the menus
		add_child(layer)
		_curtain = ColorRect.new()
		_curtain.color = Color(0, 0, 0, 0)
		_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		layer.add_child(_curtain)
	var tw := create_tween()
	tw.tween_property(_curtain, "color:a", 1.0, LOOP_FADE)
	tw.tween_callback(driver.to_start) # (skipped if the race was left during the fade)
	tw.tween_property(_curtain, "color:a", 0.0, LOOP_FADE)


func _on_session_finished(result: Dictionary) -> void:
	if Game.state != Game.State.RACING or online.racing:
		return
	# (the race field only reports once both players are home, or the cut has fallen)
	Game.set_state(Game.State.FINISHED)
	var run := _run
	# Nothing slows at the flag: the cameras stay on the line while the players' cars, now driven
	# by the AI, run off to the horizon under the celebration; then the screen is swept and the
	# cinematic orbit takes up the car.
	_take_over(car, true)
	for mate in mates:
		_take_over(mate, true)
	if _split == null:
		chase.set_process(false)
		post.still()
	Sound.stop_music(0.4)
	await get_tree().create_timer(Celebration.COVER_AT, true, false, true).timeout
	if run != _run:
		return
	_end_split()
	_orbit(run)


## The cinematic orbit round the player's car, behind the results.
func _orbit(run: int) -> void:
	chase.set_process(true)
	chase.snap()
	post.letterbox_target = 1.0
	car.visible = true
	cine.start_finish(car)
	var audio := car.get_node_or_null(^"CarAudio")
	if audio != null:
		audio.set("duck_db", -12.0)
	# the winner's fanfare (7.6 s) plays over quiet; the results music follows it
	await get_tree().create_timer(5.0, true, false, true).timeout
	if run == _run and Game.state == Game.State.FINISHED:
		Sound.play_music(&"results", 2.0)


# ------------------------------------------------------------------ building blocks

## The world on a track: built the first time (behind the boot cover), then only the track changes.
func _show_track(id: String) -> void:
	if map != null:
		map.select_route(id)
		return
	map = ThemeWorld.new()
	map.name = "Map"
	map.map_id = id
	add_child(map)
	map.build()


## New car at the route's spawn (in a race: the last slot of the grid), placed at rest,
## cel-converted, with wheel effects and a route follower (the session also supplies reset points
## for the menu car).
func _spawn_car(player: bool, mode: String) -> void:
	car = (load(str(Game.current_car()["scene"])) as PackedScene).instantiate() as Car
	_detail(car)
	car.name = "PlayerCar" if player else "MenuCar"
	car.controlled_by_player = player
	car.engine_sound = Game.engine_key()
	add_child(car)
	var c := Game.car_colors()
	car.set_livery(c["primary"], c["secondary"])
	car.place_at_rest(_grid_slot(Game.RIVAL_TEAMS.size()) if mode == Game.MODE_RACE else map.spawn)
	var lights := CarLook.apply(car)
	fx = CarFX.new()
	fx.name = "CarFX"
	add_child(fx)
	fx.setup(car, lights, map)
	session = RaceSession.new()
	session.name = "Session"
	add_child(session)
	session.setup(map, car, mode)
	session.finished.connect(_on_session_finished)
	session.reset_needed.connect(func(_reason: String) -> void: car.reset_to_track())
	if player:
		var driver := ArcadeDriver.new()
		driver.name = "ArcadeDriver"
		driver.world = map as ThemeWorld
		driver.top_mult = float(Game.current_car()["top"])
		driver.accel_mult = float(Game.current_car()["accel"])
		driver.exhausts = Game.current_car()["exhaust"]
		driver.road_ending.connect(_on_road_ending.bind(driver))
		car.add_child(driver)
	_apply_quality()


## A race: every car on its place of the grid (Game.starting_order), the rivals held on the line and
## driven from GO by a RivalBrain; every car of the race collides with the others; the RaceField
## enters them all.
func _spawn_race(route: String) -> void:
	var grid := Game.rival_field()
	var order := Game.starting_order(grid)
	var humans := Game.players
	var names := Game.player_names(humans)
	var split := humans > 1
	var sources := Game.share_pads(humans)
	# sixteen cars: one physics step a frame instead of one and a half, to keep the frame rate
	Engine.physics_ticks_per_second = RACE_TICKS
	car.place_at_rest(_grid_slot(order.find(names[0])))
	var field: Array[Car] = [car]
	for g in grid.size():
		var r: Dictionary = grid[g]
		var rival := (load(str(Game.get_car(str(r["car"]))["scene"])) as PackedScene).instantiate() as Car
		rival.name = "Rival%d" % g
		rival.controlled_by_player = false
		rival.with_audio = false
		rival.add_child(_name_tag(str(r["name"])))
		add_child(rival)
		rival.set_livery(r["colors"][0], r["colors"][1])
		rival.place_at_rest(_grid_slot(order.find(r["name"])))
		rival.launch_hold = true
		rivals.append(rival)
		field.append(rival)
	PaceBot.flatten(rivals)
	for g in grid.size():
		Pilot.seat_named(rivals[g], str(grid[g]["name"]))
	for k in range(1, humans):
		var own := _car_of(k)
		var mate := (load(str(own["scene"])) as PackedScene).instantiate() as Car
		_detail(mate)
		mate.is_mate = true
		mate.engine_sound = Game.engine_key(own)
		mate.name = "Player%d" % (k + 1)
		mate.controlled_by_player = false
		add_child(mate)
		var paint := Game.player_paint(k)
		mate.set_livery(paint["primary"], paint["secondary"])
		CarLook.apply(mate) # the same cel paint and glass as player 1's
		mate.place_at_rest(_grid_slot(order.find(names[k])))
		mate.launch_hold = true
		rivals.append(mate)
		mates.append(mate)
		field.append(mate)
	race = RaceField.new()
	race.name = "Race"
	add_child(race)
	race.setup(map, session, Game.laps_of(map.route_id))
	race.car_finished.connect(_on_race_car_finished)
	var you := Game.current_car()
	race.humans = [car]
	race.add(car, {"name": names[0], "team": you["name"],
			"player": true, "car_id": you["id"], "colors": [car.livery_primary, car.livery_secondary]})
	var pace := CarSpecs.rival_pace(range(humans).map(func(k: int) -> int: return Game.CARS.find(_car_of(k))))
	for g in grid.size():
		var r: Dictionary = grid[g]
		race.add(rivals[g], {"name": r["name"], "team": r["team"], "player": false,
				"car_id": r["car"], "colors": r["colors"]})
		var driver := ArcadeDriver.new()
		driver.name = "ArcadeDriver"
		driver.world = map as ThemeWorld
		var spec := Game.get_car(str(r["car"]))
		driver.top_mult = float(spec["top"])
		driver.accel_mult = float(spec["accel"])
		driver.exhausts = spec["exhaust"]
		driver.brain = RivalBrain.new()
		driver.brain.top = float(r["top"])
		driver.brain.start_top = float(grid[0]["top"])
		driver.brain.field_pace = pace
		driver.brain.skill = RivalBrain.skill_for(float(r["top"]))
		driver.brain.burst = 2 if g < Game.Bots.FIGHTERS else 1
		driver.brain.laps = Game.laps_of(map.route_id)
		driver.brain.lane = (g % 3 - 1) * 4.5
		driver.road_ending.connect(_on_road_ending.bind(driver))
		rivals[g].add_child(driver)
	bubbles = Bubbles.new()
	bubbles.race = race
	add_child(bubbles)
	if not split:
		var layer := CanvasLayer.new()
		layer.layer = 4
		bubbles.add_child(layer)
		var shout := BubbleView.new()
		shout.bubbles = bubbles
		shout.scale_text = 1.0
		layer.add_child(shout)
	for k in range(1, humans):
		var mate := mates[k - 1]
		var spec := _car_of(k)
		race.humans.append(mate)
		race.add(mate, {"name": names[k], "team": spec["name"], "player": false,
				"car_id": spec["id"], "colors": [mate.livery_primary, mate.livery_secondary]})
		var driver := ArcadeDriver.new()
		driver.name = "ArcadeDriver"
		driver.world = map as ThemeWorld
		driver.pad = sources[k]
		driver.player = k
		driver.top_mult = float(spec["top"])
		driver.accel_mult = float(spec["accel"])
		driver.exhausts = spec["exhaust"]
		driver.road_ending.connect(_on_road_ending.bind(driver))
		mate.add_child(driver)
	for c in field:
		c.car_contacts = false # rivals never block the road
	for c in race.humans: # several engines at once: together no louder than one
		c.get_node(^"CarAudio").set("duck_db", linear_to_db(1.0 / sqrt(humans)))


## A car took the flag. Rivals simply race on. In a split screen a player's car is handed to the AI and
## their view stays at the line, with their place (one player: _on_session_finished).
func _on_race_car_finished(c: Car, place: int) -> void:
	if online.racing:
		if c == car and online.race.slot >= 0:
			# as at any flag; from here the server has the car
			chase.set_process(false)
			post.still()
			Sound.stop_music(0.4)
			ui.show_finish(place, race.entrant_of(c).time)
		return
	if mates.is_empty() or (c != car and not c in mates):
		return
	_take_over(c, true)
	if _split != null:
		_split.finish(mates.find(c) + 1, place, race.entrant_of(c).time)


## Race grid slot `g` (0: pole) on the selected route, facing along the road.
func _grid_slot(g: int) -> Transform3D:
	var t := map.track
	var s := t.abs_s(t.nearest(map.spawn.origin), map.spawn.origin) - RACE_GRID_GAP * g
	return t.transform_at_abs(s, -RACE_GRID_LAT if g % 2 == 0 else RACE_GRID_LAT)


## The name over a rival's car, drawn at a fixed size, fading out beyond NAME_TAG_RANGE.
func _name_tag(text: String) -> Label3D:
	var label := Label3D.new()
	label.name = "NameTag"
	label.text = text
	label.font = UITheme.FONT_UI
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.fixed_size = true
	label.pixel_size = 0.0011
	label.font_size = 26
	label.outline_size = 8
	label.position = Vector3(0.0, 2.0, 0.0)
	label.visibility_range_end = NAME_TAG_RANGE
	label.visibility_range_end_margin = 10.0
	label.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	return label


## Autopilot on the route (replacing any earlier one). An open route's line runs on 45 m past
## the arrival along its heading, so the lookahead never ends at the car.
## `style`: &"tidy" for the calm drives (tool flows), &"showoff" for driving on show (the title
## flyover, see Autopilot).
func _attach_autopilot(speed_scale: float, _max_kmh: float, _style: StringName = &"tidy") -> void:
	var bot := PaceBot.new()
	bot.name = "PaceBot"
	bot.track = map.track
	bot.pace = 0.7 * speed_scale
	car.add_child(bot)


## The selected route as an autopilot line (tools use it too).
func drive_curve() -> Curve3D:
	var c := map.track.to_curve()
	if not map.track.closed:
		var fwd := -map.arrival.basis.z
		for k in range(1, 6):
			c.add_point(map.arrival.origin + fwd * (9.0 * k) + Vector3.UP * 0.3)
	return c


func _end_split() -> void:
	post.grade_layer.visible = true
	if _split != null:
		# out of the tree now, not at the end of the frame: its clean-up switches the full-screen 3D
		# view back on, and after a new split is set up that drew a third view (41 fps)
		remove_child(_split)
		_split.queue_free()
		_split = null
		ui.set_hud_visible(true)


func _clear_car() -> void:
	_end_split()
	_online_drivers.clear()
	Engine.physics_ticks_per_second = _ticks
	if not mates.is_empty():
		Game.share_pads(1)
		mates.clear() # freed with the rivals
	Game.player_car = null
	Game.session = null
	Game.race = null
	chase.target = null
	for n: Node in [autopilot, car, fx, session, race, bubbles] + rivals + rival_fx:
		if n != null and is_instance_valid(n):
			n.queue_free()
	autopilot = null
	car = null
	fx = null
	session = null
	race = null
	bubbles = null
	rivals.clear()
	rival_fx.clear()


func _hold_cover(since_ms: int) -> void:
	var left := MIN_COVER - (Time.get_ticks_msec() - since_ms) / 1000.0
	if left > 0.0:
		await get_tree().create_timer(left, true, false, true).timeout


func _restore_time() -> void:
	if _time_tween != null and _time_tween.is_valid():
		_time_tween.kill()
	Engine.time_scale = 1.0
	Sound.set_slowmo(1.0)


## High draws the players' own cars from the finer models (rivals keep the normal ones: sixteen
## of the fine ones would cost the frame rate, and so would two half screens of them).
func _detail(c: Car) -> void:
	if str(Game.get_setting("quality")) != "high" or Game.players > 1:
		return
	for n in c.get_children():
		if "model_path" in n:
			var fine := str(n.get("model_path")).replace(".glb", "_hi.glb")
			if ResourceLoader.exists(fine):
				n.set("model_path", fine)


func _apply_quality() -> void:
	var q := Quality.for_players(str(Game.get_setting("quality")), Game.players)
	Quality.apply(q, get_window(), map)
	# two views of a big screen: the ink, drawn over each, is what costs Medium its 60 fps there
	post.apply_quality("low" if Game.players > 1 and Quality.big_medium(q, get_window()) else q)
	if fx != null:
		fx.set_quality(q)
	for rfx in rival_fx:
		rfx.set_quality(q)
