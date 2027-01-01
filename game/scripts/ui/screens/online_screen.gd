extends Control
## Online play, one step on the screen at a time (screens/online/): home, the code or the choice of the race, the car,
## the waiting room; over a race who is still out, and the question before leaving.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const P := preload("res://scripts/net/protocol.gd")
const Step := preload("res://scripts/ui/screens/online/step.gd")
const Home := preload("res://scripts/ui/screens/online/home.gd")
const Join := preload("res://scripts/ui/screens/online/join.gd")
const RaceType := preload("res://scripts/ui/screens/online/race_type.gd")
const TrackPick := preload("res://scripts/ui/screens/online/track_pick.gd")
const CupPick := preload("res://scripts/ui/screens/online/cup_pick.gd")
const Lobby := preload("res://scripts/ui/screens/online/lobby.gd")
const Options := preload("res://scripts/ui/screens/online/options.gd")
const Next := preload("res://scripts/ui/screens/online/next.gd")
const UpdateStep := preload("res://scripts/ui/screens/online/update.gd")
const Waiting := preload("res://scripts/ui/screens/online/waiting.gd")
const GaragePanel := preload("res://scripts/ui/screens/garage_panel.gd")
const NameEntry := preload("res://scripts/ui/widgets/name_entry.gd")
const ConfirmDialog := preload("res://scripts/ui/widgets/confirm_dialog.gd")
const Podium := preload("res://scripts/ui/widgets/podium.gd")

const SHADE := {"race": 0.0, "car": 0.0, "tracks": 0.8, "podium": 0.0} ## how dark it is behind a page; else 0.55
const HOSTS: Array[String] = ["type", "tracks", "cup", "options", "next"] ## the pages only the host has
const NOBODY := "DRIVER" ## the name of a player who has not given one
const DIP := 0.14 ## seconds to black, and back, between two pages

var page := "" ## "" (hidden) | "home" | "join" | "type" | "tracks" | "cup" | "car" | "lobby" | "options" | "race" | "podium" | "next" | "update"
var _session: Node
var _steps := {} ## page -> its step
var _shade := ColorRect.new()
var _dip := ColorRect.new()
var _dip_tween: Tween
var _garage: GaragePanel ## made when a car is first chosen: it holds the whole workshop
var _badge := Panel.new() ## the room's code, on the steps before the waiting room
var _badge_text: Label
var _watching: Label ## over a race we only look on
var _waiting := Waiting.new()
var _overlay := Control.new() ## the badge and what stands over a race, at 1920x1080
var _confirm := ConfirmDialog.new()
var _entry: NameEntry
var _podium: Podium
var _settled := false ## we have been in this waiting room: the steps lead back to it
var _final: Array = [] ## the table of a championship that has just ended


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_overlay.size = Vector2(1920, 1080)
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.z_index = 1
	add_child(_overlay)
	_badge.add_theme_stylebox_override("panel", UITheme.plate())
	_badge.position = Vector2(790, 52)
	_badge.size = Vector2(340, 60)
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(_badge)
	_badge_text = Step.TrackCard.label("", UITheme.HEAD, UITheme.INK, Rect2(0, 0, 340, 60), _badge, UITheme.FONT_TITLE, true)
	_watching = Step.TrackCard.label("WATCHING  ·  YOU DRIVE IN THE NEXT RACE", UITheme.LEAD, UITheme.INK, Rect2(460, 1020, 1000, 50), _overlay, UITheme.FONT_UI, true)
	_overlay.add_child(_waiting)
	_waiting.end_requested.connect(_ask_to_end_race)
	_dip.color = UITheme.NIGHT
	_dip.modulate.a = 0.0
	_dip.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dip.z_index = 2
	add_child(_dip)
	_confirm.z_index = 3
	add_child(_confirm)
	resized.connect(func() -> void: UIApi.fit(_overlay, size))
	visible = false
	UIApi.game().online_requested.connect(open)


## Makes the steps once there is a session for them.
func _wire() -> void:
	if _session != null or UIApi.game().online == null:
		return
	_session = UIApi.game().online
	_session.changed.connect(_on_changed)
	_session.refused.connect(func(why: String) -> void:
		if _steps.has(page):
			_steps[page].tell(why, true))
	_session.outdated.connect(_show.bind("update"))
	_session.race_ready.connect(func(_grid: Dictionary) -> void: _show("race"))
	_waiting.session = _session
	_session.race_over.connect(_on_race_over)
	_session.closed.connect(func(_why: String) -> void:
		if page != "":
			_show("join" if page == "join" else "home"))
	var home := _add("home", Home.new())
	home.create_requested.connect(_create)
	home.join_requested.connect(_show.bind("join"))
	home.name_requested.connect(_ask_name)
	_add("join", Join.new()).code_entered.connect(func(code: String) -> void:
		_session.open(_name(), [P.Msg.JOIN, {"code": code, "car": _car(), "colour": _colour(), "gems": UIApi.game().car_gems()}]))
	_add("type", RaceType.new()).picked.connect(_on_type)
	_add("tracks", TrackPick.new()).picked.connect(func(id: String) -> void:
		if await _may_end_cup():
			_session.pick(false, id)
			_after_race_choice())
	var cup := _add("cup", CupPick.new())
	cup.deal_requested.connect(func() -> void:
		if await _may_end_cup():
			_session.pick(true))
	cup.confirmed.connect(_after_race_choice)
	var lobby := _add("lobby", Lobby.new())
	lobby.car_requested.connect(_show.bind("car"))
	lobby.race_requested.connect(_show.bind("type"))
	lobby.options_requested.connect(_show.bind("options"))
	_add("options", Options.new()).confirmed.connect(_show.bind("lobby"))
	_add("update", UpdateStep.new())
	_add("next", Next.new()).picked.connect(_on_next)


func _add(name_: String, step: Step) -> Step:
	step.session = _session
	step.visible = false
	step.back_requested.connect(_back)
	_steps[name_] = step
	add_child(step)
	move_child(step, _overlay.get_index())
	return step


func open() -> void:
	_wire()
	if _session == null:
		return
	_show("home" if _session.room().is_empty() else "lobby")
	if _name() == NOBODY:
		_ask_name()


# ---------------------------------------------------------------- pages

func _show(next: String) -> void:
	if next == page:
		if _steps.has(page):
			_steps[page].refresh()
		return
	var was := page
	page = next
	if next in ["home", "join", "update", ""]:
		_settled = false
	elif next in ["lobby", "race"]:
		_settled = true
	_confirm.cancel()
	_close_entry()
	if was in ["", "race"] or next in ["", "race"]:
		_swap()
		return
	# the picture changes behind a short dip to black
	UIMotion.kill(_dip_tween)
	_dip_tween = UIMotion.tween(self)
	get_viewport().gui_release_focus()
	_dip_tween.tween_property(_dip, "modulate:a", 1.0, DIP)
	_dip_tween.tween_callback(_swap)
	_dip_tween.tween_property(_dip, "modulate:a", 0.0, DIP * 1.6)


## Takes every page but the current one away and brings that in.
func _swap() -> void:
	if page in ["", "race"]:
		UIMotion.kill(_dip_tween)
		_dip.modulate.a = 0.0
	visible = page != ""
	_shade.color = Color(UITheme.NIGHT, SHADE.get(page, 0.55))
	for name_: String in _steps:
		if name_ != page and _steps[name_].visible:
			_steps[name_].leave()
	if page != "car" and _garage != null and _garage.visible:
		_garage.leave()
		_garage.hide()
	if page != "podium" and _podium != null:
		_podium.queue_free()
		_podium = null
	UIApi.fit(_overlay, size)
	_badge.visible = page in ["type", "tracks", "cup", "car", "options", "next"]
	if page != "race":
		_waiting.close()
	if page in HOSTS or page == "car":
		_session.tell({"state": P.Seat.CHOOSING})
	match page:
		"", "race":
			get_viewport().gui_release_focus()
		"car":
			_enter_garage()
		"podium":
			_enter_podium()
		_:
			_steps[page].enter()
	_name_room()


func _enter_garage() -> void:
	if _garage == null:
		_garage = GaragePanel.new()
		_garage.picking = true
		_garage.go_text = "Continue  ›"
		add_child(_garage)
		move_child(_garage, _overlay.get_index())
		_garage.back_requested.connect(_back)
		_garage.confirmed.connect(_show.bind("lobby"))
		UIApi.game().settings_changed.connect(_tell_car)
	_garage.enter()


func _enter_podium() -> void:
	_podium = Podium.new()
	_podium.setup(_final, "Championship")
	_podium.closed.connect(_after_races)
	add_child(_podium)
	move_child(_podium, _overlay.get_index())


func _on_race_over() -> void:
	_steps["next"].after_cup = not _final.is_empty()
	if _final.is_empty():
		_after_races()
	else:
		_show("podium")


## The host says what comes next, unless a championship already does.
func _after_races() -> void:
	_show("next" if _session.hosting() and _session.room()["cup"].is_empty() else "lobby")


func _on_next(what: String) -> void:
	match what:
		"random": # the server has drawn it already
			_show("lobby")
		"track":
			_show("tracks")
		"same":
			_session.pick(false, _steps["next"].raced)
			_show("lobby")
		"cup":
			_session.pick(true)
			_show("cup")


## The room, the link or the track list has changed.
func _on_changed() -> void:
	if page == "":
		return
	_name_room()
	var room: Dictionary = _session.room()
	if not room.is_empty() and page in ["home", "join"]:
		_show("type" if _session.hosting() and room["track"] == "" else "car")
		return
	if not room.is_empty() and page in HOSTS and not _session.hosting():
		_show("lobby")
		return
	_keep_final(room)
	if _steps.has(page) and _steps[page].visible:
		_steps[page].refresh()


## The points after the last race: the server forgets them when the room is a lobby again.
func _keep_final(room: Dictionary) -> void:
	if room.is_empty() or room["phase"] != P.Phase.RESULTS:
		return
	_steps["next"].raced = room["track"]
	_final = []
	if room["round"] >= P.CUP_RACES:
		_final = room["table"].map(func(row: Dictionary) -> Dictionary:
			return {"name": row["name"], "points": row["points"], "player": row["id"] == _session.client.player_id})


func _name_room() -> void:
	var code: String = _session.room().get("code", "") if _session != null else ""
	if code != "":
		_badge_text.text = "ROOM  " + Step.spaced(code)


# ---------------------------------------------------------------- actions

func _create() -> void:
	var game := UIApi.game()
	_session.open(_name(), [P.Msg.CREATE, {"bots": int(game.get_setting("online_rivals")), "car": _car(), "colour": _colour(), "flags": P.FLAG_PICKING, "gems": game.car_gems()}])


func _on_type(cup: bool) -> void:
	if not cup:
		_show("tracks")
		return
	if _session.room().get("cup", []).is_empty():
		_session.pick(true)
	_show("cup")


## Whether the choice of another race may go through: it ends a championship that has begun.
func _may_end_cup() -> bool:
	if _session.room().get("round", 0) == 0:
		return true
	return await _confirm.ask("End this championship?", "Its points are lost.", "Keep it", "End it")


## A new room goes on to the car; from the waiting room it is back there.
func _after_race_choice() -> void:
	_show("lobby" if _settled else "car")


func _back() -> void:
	match page:
		"home":
			_session.leave()
			_show("")
			UIApi.game().online_closed.emit()
		"join", "update":
			_session.leave()
			_show("home")
		"tracks", "cup":
			_show("type")
		"options", "next":
			_show("lobby")
		"type":
			if _settled:
				_show("lobby")
			else:
				_leave_room()
		"car":
			if _settled:
				_show("lobby")
			elif _session.hosting():
				_show("tracks" if _session.room().get("cup", []).is_empty() else "cup")
			else:
				_leave_room()
		"lobby":
			_leave_room()


func _leave_room() -> void:
	var others: int = _session.room().get("members", []).size() - 1
	if others > 0 and not await _confirm.ask("Leave the room?", "The others stay in it. You can come back with the same code.", "Stay", "Leave"):
		return
	_session.leave()
	_show("home")


## Home: `after` so many seconds the others still out there are listed.
func wait_for_others(after: float) -> void:
	_waiting.open(after)


func stop_waiting() -> void:
	_waiting.close()
	if page == "race":
		_confirm.cancel()


func _ask_to_end_race() -> void:
	if await _confirm.ask("End the race?", "Those still out are placed where their pace would have taken them.", "Wait", "End race"):
		_session.end_race()


func ask_to_leave_race() -> void:
	_session.muted = true
	var from := page
	var go := await _confirm.ask("Leave the race?", "The others race on without you.", "Keep racing", "Leave")
	_session.muted = false
	if go and page == from:
		_session.leave()
		_show("")
		UIApi.game().request_menu()


func _ask_name() -> void:
	var game := UIApi.game()
	_entry = NameEntry.new()
	_entry.title = "YOUR NAME"
	_entry.most = P.NAME_MAX
	_entry.z_index = 3
	add_child(_entry)
	_entry.closed.connect(func(text: String) -> void:
		_entry = null
		if text != "":
			game.set_setting("online_name", text)
			_steps["home"].refresh()
		_steps["home"].focus())
	_entry.open(_name() if _name() != NOBODY else "")


func _close_entry() -> void:
	if _entry != null:
		_entry.queue_free()
		_entry = null


func _name() -> String:
	return str(UIApi.game().get_setting("online_name"))


func _car() -> int:
	return UIApi.game().CARS.find(UIApi.game().get_car(str(UIApi.game().get_setting("car_id"))))


func _colour() -> int:
	return clampi(int(UIApi.game().get_setting("car_color")), 0, P.COLOURS - 1)


func _tell_car() -> void:
	if page == "car":
		_session.tell({"car": _car(), "colour": _colour()})


# ---------------------------------------------------------------- frame and input

func _process(_delta: float) -> void:
	_watching.visible = page == "race" and _session.race != null and _session.race.slot < 0
	_waiting.self_modulate.a = 0.0 if _confirm.is_open else 1.0 # it would show through the question


func _unhandled_input(event: InputEvent) -> void:
	if page == "" or _confirm.is_open or _entry != null:
		return
	if page == "race":
		if event.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			ask_to_leave_race()
	elif event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if _dip.modulate.a < 0.9:
			UIApi.ui_sound(&"back")
			_back()
