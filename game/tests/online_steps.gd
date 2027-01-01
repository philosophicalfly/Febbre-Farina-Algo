extends SceneTree
## Every step of the online screens, in the real game against a server in this same process, with nothing but the
## buttons of a controller, or with `--keyboard` the keys. The other drivers are bare connections.
##   godot --headless --path game -s res://tests/online_steps.gd -- [--keyboard] [--shots DIR] [--size 1280x800]
## With --shots (on a real display) a picture of each step is saved.

const P := preload("res://scripts/net/protocol.gd")
const NetClient := preload("res://scripts/net/net_client.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")
const Lobby := preload("res://server/lobby_server.gd")
const Config := preload("res://server/config.gd")

const KEYS := {"ui_accept": KEY_ENTER, "ui_cancel": KEY_ESCAPE, "ui_left": KEY_LEFT, "ui_right": KEY_RIGHT, "ui_up": KEY_UP, "ui_down": KEY_DOWN}
const PADS := {"ui_accept": JOY_BUTTON_A, "ui_cancel": JOY_BUTTON_B, "ui_left": JOY_BUTTON_DPAD_LEFT, "ui_right": JOY_BUTTON_DPAD_RIGHT,
		"ui_up": JOY_BUTTON_DPAD_UP, "ui_down": JOY_BUTTON_DPAD_DOWN}

var game: Node
var main: Node
var ui: Control ## the online screen
var lobby: Lobby
var keyboard := OS.get_cmdline_user_args().has("--keyboard")
var port := 20000 + OS.get_process_id() % 20000 # so that several can run at once
var net := Transport.new()
var guests: Array = []
var failures := 0
var shots := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--shots"):
		shots = args[args.find("--shots") + 1]
	var config := Config.new()
	config.port = port
	lobby = Lobby.new(config)
	lobby.rules = P.RULES
	assert(net.listen(port, 32) == OK)
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	_run.call_deferred()


func _process(_delta: float) -> bool:
	var now := Time.get_ticks_msec() / 1000.0
	lobby.now = now
	lobby.take(net)
	lobby.tick(now)
	lobby.race_tick(int(now * P.TICK_RATE))
	lobby.deliver(net)
	for g: NetClient in guests:
		g.update()
		if not lobby.rooms.is_empty() and _room().phase == P.Phase.RACING: # somebody is there, and presses nothing
			g.send(P.Msg.INPUT, {"tick": _room().race.sim.tick + 4, "frames": PackedInt32Array([0, 0, 0, 0])}, false)
	return false


# ---------------------------------------------------------------- tools

func _ok(cond: bool, what: String) -> void:
	var held := root.gui_get_focus_owner()
	print("%s %s%s" % ["ok  " if cond else "FAIL", what, "" if cond else "   [%s, on %s, %s]" % [ui.page, held.get("text") if held != null else null, game.online.status]])
	failures += 0 if cond else 1


## After a few failures there is no sense in going on.
func _until(done: Callable, seconds := 10.0) -> bool:
	if failures > 3:
		quit(1)
		await create_timer(9.0).timeout
	var end := Time.get_ticks_msec() + seconds * 1000.0
	while not done.call() and Time.get_ticks_msec() < end:
		await process_frame
	return done.call()


func _wait(seconds: float) -> void:
	await create_timer(seconds, true, false, true).timeout


## Presses a button by its action, or a key of the keyboard by its letter.
func _press(what: String) -> void:
	for b: Control in root.find_children("*", "BaseButton", true, false):
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE # the mouse of this computer moves over the window too
	for down: bool in [true, false]:
		var event: InputEvent
		if keyboard or not PADS.has(what):
			event = InputEventKey.new()
			event.keycode = KEYS.get(what, what.unicode_at(0))
			event.physical_keycode = event.keycode
			event.unicode = 0 if KEYS.has(what) else what.unicode_at(0)
		else:
			event = InputEventJoypadButton.new()
			event.button_index = PADS[what]
		event.pressed = down
		Input.parse_input_event(event)
		await process_frame
		await process_frame


func _focused() -> String:
	var held := root.gui_get_focus_owner()
	return str(held.get("text")) if held != null and held.is_visible_in_tree() else "nothing"


## The page is up, something on it has the focus, and a picture is taken.
func _at(page: String, what := "") -> void:
	var there := await _until(func() -> bool: return ui.page == page and ui._dip.modulate.a == 0.0 and _focused() != "nothing", 20.0)
	_ok(there and root.disable_3d == (page == "car"), "%s %s" % [page, what])
	if shots != "":
		await _wait(1.6)
		root.get_texture().get_image().save_png("%s/%s%s.png" % [shots, page, what.replace(" ", "-")])


## A picture, after a while for everything to have moved into place.
func _picture(name: String, after: float) -> void:
	await _wait(after)
	if shots != "":
		root.get_texture().get_image().save_png("%s/%s.png" % [shots, name])


func _guest(name: String, code: String) -> NetClient:
	var g := NetClient.new()
	var i := guests.size() + 1
	g.name = name
	g.welcomed.connect(func() -> void: g.send(P.Msg.JOIN, {"code": code, "car": i * 5 % P.CARS, "colour": i % P.COLOURS, "gems": 0}))
	g.track_named.connect(func(t: Dictionary) -> void: g.send(P.Msg.TRACK_READY, {"id": t["id"], "ok": 1}))
	g.gridded.connect(func(_g: Dictionary) -> void: g.send(P.Msg.BUILT))
	g.connect_to("127.0.0.1:%d" % port)
	guests.append(g)
	return g


func _tell(g: NetClient, state: int, loaded: int, car := 3) -> void:
	g.send(P.Msg.SET, {"car": car, "colour": 2, "bots": 0, "state": state, "loaded": loaded})


func _members() -> int:
	return game.online.room().get("members", []).size()


func _room() -> RefCounted:
	return lobby.rooms.values()[0]


# ---------------------------------------------------------------- the tour

func _run() -> void:
	game = root.get_node(^"Game")
	while game.state != game.State.MENU:
		await process_frame
	await _wait(3.0)
	await _press("ui_accept") # past "press any button"
	await _until(func() -> bool: return main.ui.title._started and _focused() != "nothing")
	await _wait(1.0)
	var args := OS.get_cmdline_user_args()
	if args.has("--size"):
		var wide := args[args.find("--size") + 1].split("x")
		root.mode = Window.MODE_WINDOWED
		root.size = Vector2i(int(wide[0]), int(wide[1]))
	ui = main.ui.online
	game.online.server = "127.0.0.1:%d" % port
	game.settings.merge({"online_rivals": 0, "online_name": "DRIVER"}, true)
	main.ui.title._open_online()
	await _as_host()
	await _race()
	await _as_guest()
	print("online steps: %d failures" % failures)
	quit(1 if failures > 0 else 0)


func _as_host() -> void:
	await _until(func() -> bool: return ui._entry != null)
	_ok(ui._entry != null, "a new player is asked for a name")
	for c in "TESTER":
		await _press(c)
	await _picture("name", 0.6)
	await _press_enter()
	await _at("home")
	_ok(game.get_setting("online_name") == "TESTER", "and has it")

	await _press("ui_accept")
	await _at("type")
	await _press("ui_accept")
	await _at("tracks", "surprise")
	await _press("ui_right")
	await _at("tracks", "a track")
	await _press("ui_cancel")
	await _at("type", "after Back")
	await _press("ui_right")
	await _press("ui_accept")
	await _until(func() -> bool: return not game.online.room()["cup"].is_empty())
	await _at("cup")
	_ok(_focused().begins_with("Continue"), "the way on is under the thumb")
	var five: Array = game.online.room()["cup"]
	await _press("ui_left")
	await _press("ui_accept")
	_ok(await _until(func() -> bool: return game.online.room()["cup"] != five, 5.0), "deal again")
	await _press("ui_right")
	await _press("ui_accept")
	await _at("car")
	await _press("ui_cancel")
	await _at("cup", "after Back")
	await _press("ui_accept")
	await _at("car", "again")
	await _press("ui_accept")
	await _at("lobby", "alone")

	var code: String = game.online.room()["code"]
	var anna := _guest("ANNA", code)
	var long := _guest("WWWWWWWWWWWWWWWW", code)
	_ok(await _until(func() -> bool: return _members() == 3), "two come in")
	_tell(anna, P.Seat.READY, 100, 7)
	_tell(long, P.Seat.WAITING, 45, 11)
	await _until(func() -> bool: return game.online.room()["members"][1]["state"] == P.Seat.READY)
	await _at("lobby", "with guests")
	_ok(_focused() == "Copy code", "the code is one press away")
	await _press("ui_accept")
	_ok(_focused().begins_with("Copied"), "copied")
	await _press("ui_down")
	_ok(_focused() == "Start race", "start")
	for k in 3:
		await _press("ui_right")
	await _press("ui_accept")
	await _at("options")
	await _press("ui_right")
	_ok(await _until(func() -> bool: return game.online.room()["bots"] == 1), "easy bots")
	await _press("ui_left")
	_ok(await _until(func() -> bool: return game.online.room()["bots"] == 0), "and none again")
	await _press("ui_cancel")
	await _at("lobby", "after the options")
	for i in 7:
		_guest("GUEST %d" % i, code)
	await _until(func() -> bool: return _members() == 10)
	await _at("lobby", "of ten")
	for i in range(3, 10):
		(guests[i - 1] as NetClient).send(P.Msg.LEAVE)
	await _until(func() -> bool: return _members() == 3)

	await _press("ui_cancel")
	_ok(await _until(func() -> bool: return ui._confirm.is_open), "leaving friends asks first")
	await _picture("leave", 0.8)
	await _press("ui_cancel")
	_ok(not ui._confirm.is_open and ui.page == "lobby", "and staying is the easy answer")


## The keyboard saves a name with Enter; so does the controller, with Start.
func _press_enter() -> void:
	if keyboard:
		await _press("ui_accept")
		return
	for down: bool in [true, false]:
		var event := InputEventJoypadButton.new()
		event.button_index = JOY_BUTTON_START
		event.pressed = down
		Input.parse_input_event(event)
		await process_frame


## The last race of the championship: its results, the podium, the waiting room.
func _race() -> void:
	_room().cup.round_index = P.CUP_RACES - 1
	ui._steps["lobby"].focus()
	await _press("ui_accept")
	_ok(await _until(func() -> bool: return game.state == game.State.RACING, 90.0) and not root.disable_3d, "the race is on")
	await _picture("race", 1.0)
	# we are home; the two others stand at the lights
	var race: RefCounted = _room().race
	race.sim.rules.entries[race.slot_of(game.online.client.player_id)].finished = true
	race.sim.rules.entries[race.slot_of(game.online.client.player_id)].finish_time = 8200
	main.race._finish(main.race.player, 91.11)
	_ok(main.ui.celebration.visible and not main.ui.hud.shown, "the place slams in")
	await _picture("finish", 1.9)
	_ok(await _until(func() -> bool: return ui._waiting.visible and _focused() == "End race"), "those still out are listed")
	_ok(await _until(func() -> bool: return ui._waiting._rows.size() == 2 and ui._waiting._rows.all(func(r: Array) -> bool: return "NOT MOVED" in r[1]), 25.0),
			"who stands still is named")
	await _picture("waiting", 0.5)
	await _press("ui_accept")
	_ok(ui._confirm.is_open, "ending it asks first")
	await _picture("end-race", 0.8)
	await _press("ui_right")
	await _press("ui_accept")
	_ok(await _until(func() -> bool: return main.ui.results.shown), "the results card")
	_ok(game.state == game.State.FINISHED and not ui._waiting.visible, "as offline")
	await _picture("results", 2.5)
	_ok(_focused().begins_with("Next"), "on to the table")
	await _press("ui_accept")
	await _picture("results-table", 2.0)
	_ok(_focused().begins_with("Podium"), "on to the podium")
	await _press("ui_accept")
	await _until(func() -> bool: return ui.page == "podium", 5.0)
	await _until(func() -> bool: return game.state == game.State.MENU, 40.0)
	await _at("podium")
	await _press("ui_accept")
	await _at("next", "after a championship")
	await _press("ui_accept")
	await _at("cup", "the next one")
	_ok(game.online.room()["cup"].size() == 5 and game.online.room()["round"] == 0, "another championship with one press")
	await _press("ui_accept")
	await _at("lobby", "next championship")
	_ok(_members() == 3 and _focused() == "Start race", "in the same room, with everybody in it")


func _as_guest() -> void:
	await _press("ui_cancel")
	await _until(func() -> bool: return ui._confirm.is_open)
	await _press("ui_right")
	await _press("ui_accept")
	await _at("home", "again")
	_ok(game.online.client == null, "left")
	var code: String = _room().code
	await _press("ui_right")
	await _press("ui_accept")
	await _at("join")
	await _press("ui_accept") # the pad starts on 5
	_ok(ui._steps["join"]._boxes.digits == "5", "the number pad types")
	await _press("ui_cancel")
	await _at("home", "after Back")
	await _press("ui_right")
	await _press("ui_accept")
	await _at("join", "again")
	for c in "%06d" % ((code.to_int() + 1) % 100000):
		await _press(c)
	_ok(await _until(func() -> bool: return ui._steps["join"]._boxes.bad), "a wrong code is refused")
	await _at("join", "refused")
	for c in code:
		await _press(c)
	await _at("car", "of a guest")
	_ok(game.online.me()["state"] == P.Seat.CHOOSING, "the others see us choosing")
	await _press("ui_accept")
	await _at("lobby", "as a guest")
	await _press("ui_accept")
	_ok(await _until(func() -> bool: return game.online.me()["state"] == P.Seat.READY), "ready")
	await _at("lobby", "ready")
	(guests[0] as NetClient).send(P.Msg.LEAVE)
	(guests[1] as NetClient).send(P.Msg.LEAVE)
	_ok(await _until(func() -> bool: return game.online.hosting()), "the host leaves: we are it")
	await _at("lobby", "as the new host")
	await _press("ui_cancel")
	await _at("home", "once more")
	lobby.release += 1
	await _press("ui_accept")
	await _at("update")
	_ok(_focused() == "Update", "the server plays a newer version: one press brings it")
	await _press("ui_cancel")
	await _at("home", "not now")
	lobby.release -= 1
