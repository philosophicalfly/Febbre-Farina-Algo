extends Control
## Online play: create or join a room, the lobby, and over a race the ping, the server's results
## and the question before leaving. Pad and keyboard: the buttons take focus, B / Esc steps back.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const NameEntry := preload("res://scripts/ui/widgets/name_entry.gd")
const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const PaintTabs := preload("res://scripts/ui/widgets/paint_tabs.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const P := preload("res://scripts/net/protocol.gd")

const SIZES: Array[int] = [2, 4, 6, 8, 12, 16]

var page := "" ## "" (hidden) | "menu" | "lobby" | "race" | "results" | "leave"
var _root := Control.new()
var _shade := ColorRect.new()
var _back_top: Button
var _box := VBoxContainer.new()
var _title := Label.new()
var _status := Label.new()
var _ping := Label.new()
var _session: Node
var _cars: CarSelector
var _tabs: PaintTabs ## the colours of the car on it
var _wired := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_shade)
	_root.size = Vector2(1920, 1080)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	resized.connect(_fit)
	_title.position = Vector2(560, 40)
	_title.size = Vector2(1300, 90)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_title.add_theme_font_override("font", UITheme.FONT_TITLE)
	_root.add_child(_title)
	_back_top = InkButton.new()
	_back_top.theme_type_variation = &"QuietButton"
	_back_top.position = Vector2(60, 56)
	_back_top.size = Vector2(260, 52)
	_back_top.add_theme_font_size_override("font_size", UITheme.LEAD)
	_back_top.pressed.connect(func() -> void:
		if page == "leave":
			_show("race" if _session.results.is_empty() else "results")
		else:
			_back(), CONNECT_DEFERRED)
	_root.add_child(_back_top)
	_box.position = Vector2(560, 160)
	_box.size = Vector2(800, 700)
	_box.add_theme_constant_override("separation", 10)
	_root.add_child(_box)
	_status.position = Vector2(0, 990)
	_status.size = Vector2(1920, 50)
	_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_status.add_theme_font_size_override("font_size", UITheme.HEAD)
	_status.add_theme_color_override("font_color", UITheme.RED)
	_root.add_child(_status)
	_ping.position = Vector2(560, 1036)
	_ping.size = Vector2(800, 40)
	_ping.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ping.add_theme_font_size_override("font_size", UITheme.BODY)
	_root.add_child(_ping)
	_cars = CarSelector.new()
	_cars.setup(UIApi.game().CARS, _car())
	_cars.position = Vector2(460, 981 - CarSelector.TALL)
	_cars.size = Vector2(1000, CarSelector.TALL)
	_cars.changed.connect(_on_car)
	_root.add_child(_cars)
	_tabs = PaintTabs.new()
	_tabs.size = PaintTabs.size_for(P.COLOURS)
	_tabs.position = Vector2(960 - _tabs.size.x * 0.5, _cars.position.y - _tabs.size.y)
	_tabs.changed.connect(_on_colour)
	_root.add_child(_tabs)
	_fit()
	_show("")
	UIApi.game().online_requested.connect(open)


func _fit() -> void:
	UIApi.fit(_root, size)


func open() -> void:
	_wire()
	if _session == null:
		return
	_show("menu" if _session.room().is_empty() else "lobby")


func _wire() -> void:
	_session = UIApi.game().online
	if _wired or _session == null:
		return
	_wired = true
	_session.changed.connect(_on_changed)
	_session.race_ready.connect(func(_grid: Dictionary) -> void: _show("race"))
	_session.results_in.connect(func(_rows: Array) -> void: _show("results"))
	_session.race_over.connect(func() -> void: _show("lobby"))
	_session.closed.connect(func(_why: String) -> void:
		if page != "":
			_show("menu"))


func _on_changed() -> void:
	_status.text = _session.status
	if page == "menu" and not _session.room().is_empty():
		_show("lobby")
	elif page == "lobby":
		_show("lobby")


# ---------------------------------------------------------------- pages

func _show(next: String) -> void:
	var was := page
	var held := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var keep := str(held.get_meta(&"id", "")) if held != null and _box.is_ancestor_of(held) else ""
	page = next
	visible = page != ""
	if _session != null:
		_session.muted = page == "leave"
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_shade.visible = page in ["menu", "lobby", "results", "leave"]
	_shade.color = Color(0.03, 0.03, 0.04, 0.5 if page in ["menu", "lobby"] else 0.82)
	_title.text = ""
	_back_top.visible = page in ["menu", "lobby", "leave"]
	_back_top.text = "‹  Leave room" if page == "lobby" else "‹  Back"
	_status.text = _session.status if _session != null and page != "" else ""
	_ping.visible = page in ["lobby", "race", "results"]
	_cars.visible = page in ["menu", "lobby"]
	_tabs.visible = _cars.visible
	if _cars.visible:
		_cars.set_selected(_car())
		_tabs.show_paints(_own_car()["paints"], _colour())
	var first: Control
	match page:
		"menu":
			first = _menu()
		"lobby":
			first = _lobby()
		"results":
			_results()
		"leave":
			_heading("Leave the race?")
			_text("The others race on without you.")
			first = _button("stay", "Keep racing", func() -> void: _show("race" if _session.results.is_empty() else "results"))
			_button("go", "Leave", _leave_race)
	var elsewhere := was == page and held != null and keep == "" and is_ancestor_of(held) # on the cars: leave it there
	if page in ["menu", "lobby", "leave"] and first != null and not elsewhere:
		var again: Control = null
		for c in _box.get_children():
			if str(c.get_meta(&"id", "")) == keep and keep != "" and was == page:
				again = c
		_focus.call_deferred(again if again != null else first)


## The page may have been rebuilt again before this runs.
func _focus(c: Variant) -> void:
	if is_instance_valid(c) and c.is_inside_tree():
		c.grab_focus()


func _menu() -> Control:
	var game := UIApi.game()
	_heading("Online")
	var create := _button("create", "Create room", func() -> void:
		_go([P.Msg.CREATE, {"max": int(game.get_setting("online_max")), "car": _car(), "colour": _colour(),
				"flags": P.FLAG_BOT_FILL if game.get_setting("online_bots") else 0}]), true)
	_button("join", "Join with a code", func() -> void:
		_ask("Room code", "", func(code: String) -> void:
			_go([P.Msg.JOIN, {"code": code, "car": _car(), "colour": _colour()}])))
	_button("name", "Name:  %s" % game.get_setting("online_name"), func() -> void:
		_ask("Your name", str(game.get_setting("online_name")), func(text: String) -> void:
			game.set_setting("online_name", text.left(P.NAME_MAX))
			_show("menu")))
	_button("max", "Drivers:  %d" % game.get_setting("online_max"), func() -> void:
		game.set_setting("online_max", SIZES[(SIZES.find(int(game.get_setting("online_max"))) + 1) % SIZES.size()])
		_show("menu"))
	_button("bots", "Bots fill the grid:  %s" % ("Yes" if game.get_setting("online_bots") else "No"), func() -> void:
		game.set_setting("online_bots", not game.get_setting("online_bots"))
		_show("menu"))
	return create


func _lobby() -> Control:
	var game := UIApi.game()
	var room: Dictionary = _session.room()
	if room.is_empty():
		return null
	_heading("Room  %s" % room["code"])
	_text("Give this code to the others.  %d of %d drivers." % [room["members"].size(), room["max"]])
	var lines: PackedStringArray = []
	for m: Dictionary in room["members"]:
		var tags := ("  · HOST" if m["id"] == room["host_id"] else "") + ("  · YOU" if m["id"] == _session.client.player_id else "") \
				+ ("  · AWAY" if m["bits"] & P.BIT_AWAY else "")
		lines.append("%s%s      %d ms" % [m["name"], tags, m["ping"]])
	# a full room is listed two to a line, so that it stays above the cars
	var per := 2 if lines.size() > 5 else 1
	for i in range(0, lines.size(), per):
		_text("          ".join(lines.slice(i, i + per)), 30 if per == 1 else 20, UITheme.INK)
	var copy := _button("copy", "Copy the code", func() -> void:
		DisplayServer.clipboard_set(room["code"])
		_status.text = "COPIED  %s" % room["code"])
	if room["phase"] != P.Phase.LOBBY:
		_text("A race is under way. You are in for the next one." if room["phase"] != P.Phase.LOADING else "The race is about to start.")
		return copy
	var first: Control
	if _session.hosting():
		first = _button("start", "Start the race", _session.start, true)
		_button("max", "Drivers:  %d" % room["max"], func() -> void:
			var next: int = SIZES[(SIZES.find(int(room["max"])) + 1) % SIZES.size()]
			game.set_setting("online_max", next)
			_session.set_up(_car(), _colour(), next, room["flags"]))
		_button("bots", "Bots fill the grid:  %s" % ("Yes" if room["flags"] & P.FLAG_BOT_FILL else "No"), func() -> void:
			_session.set_up(_car(), _colour(), room["max"], room["flags"] ^ P.FLAG_BOT_FILL))
	else:
		_text("The host starts the race.")
	return first if first != null else copy


func _results() -> void:
	_heading("Results")
	_cup()
	var game := UIApi.game()
	var rows: Array = _session.results
	for k in rows.size():
		var row: Dictionary = rows[k]
		var driver: Dictionary = _session.grid["rows"][row["slot"]]
		var time: String = game.format_time(row["time_ms"] / 1000.0) if row["flags"] & P.RESULT_HOME else "did not finish"
		var ink := UITheme.RED if row["slot"] == _session.race.slot else UITheme.INK
		_text("%2d.   %-18s %s" % [k + 1, driver["name"], time], 26 if rows.size() > 10 else 32,
				Amethyst.LIT if row["flags"] & P.RESULT_PURPLE else ink)
	_text("Back to the room in a moment.", UITheme.LEAD)


## Our own cup, with the amethyst of whoever was purple in every sector.
func _cup() -> void:
	var rows: Array = _session.results
	var place := 1 + rows.find_custom(func(row: Dictionary) -> bool: return row["slot"] == _session.race.slot)
	if place == 0: # we only watched
		return
	var gem := Amethyst.random() if rows[place - 1]["flags"] & P.RESULT_PURPLE else Trophy.NO_GEM
	var cup := Control.new()
	cup.custom_minimum_size = Vector2(0, 150)
	cup.draw.connect(func() -> void:
		Trophy.paint(cup, Vector2(cup.size.x * 0.5, 144.0), 130.0, place, gem))
	_box.add_child(cup)


# ---------------------------------------------------------------- actions

func _go(message: Array, _create := false) -> void:
	_session.open(str(UIApi.game().get_setting("online_name")), message)
	_status.text = _session.status


func _back() -> void:
	if page == "lobby":
		_session.leave()
		_show("menu")
		return
	_session.leave()
	_show("")
	UIApi.game().online_closed.emit()


func _leave_race() -> void:
	_session.leave()
	_show("")
	UIApi.game().request_menu()


func _own_car() -> Dictionary:
	var game := UIApi.game()
	return game.get_car(str(game.get_setting("car_id")))


func _car() -> int:
	return maxi(UIApi.game().CARS.find(_own_car()), 0)


func _colour() -> int:
	return clampi(int(UIApi.game().get_setting("car_color")), 0, P.COLOURS - 1)


func _on_car(i: int) -> void:
	var game := UIApi.game()
	game.set_setting("car_id", game.CARS[i]["id"])
	_tabs.show_paints(_own_car()["paints"], _colour())
	_tell_room()


func _on_colour(k: int) -> void:
	UIApi.game().set_setting("car_color", k)
	_tell_room()


## Tells the room, when in one, our car and colour.
func _tell_room() -> void:
	if page == "lobby":
		var room: Dictionary = _session.room()
		_session.set_up(_car(), _colour(), room["max"], room["flags"])


func _ask(title: String, suggested: String, then: Callable) -> void:
	var entry := NameEntry.new()
	entry.title = title
	var held := get_viewport().gui_get_focus_owner()
	add_child(entry)
	entry.closed.connect(func(text: String) -> void:
		if text != "":
			then.call(text)
		elif is_instance_valid(held):
			held.grab_focus())
	entry.open(suggested)


# ---------------------------------------------------------------- parts

func _heading(text: String) -> void:
	_title.text = text
	_title.add_theme_font_size_override("font_size", UITheme.PAGE)


func _text(text: String, font_size := 24, color := UITheme.INK_SOFT) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	_box.add_child(label)
	return label


func _button(id: String, text: String, pressed: Callable, primary := false) -> Button:
	var b := InkButton.new()
	b.text = text
	b.set_meta(&"id", id)
	b.theme_type_variation = "PrimaryButton" if primary else "Button"
	b.custom_minimum_size = Vector2(800, 52)
	b.pressed.connect(pressed, CONNECT_DEFERRED)
	_box.add_child(b)
	return b


func _process(_delta: float) -> void:
	if not _ping.visible or _session == null or _session.client == null:
		return
	var rtt: float = _session.client.clock.rtt_ms
	var bad := rtt > 250.0
	var watching: bool = page == "race" and _session.race != null and _session.race.slot < 0
	_ping.text = "%s%sPING %d ms" % ["WATCHING · YOU DRIVE IN THE NEXT RACE · " if watching else "", "POOR CONNECTION · " if bad else "", int(rtt)]
	_ping.add_theme_color_override("font_color", UITheme.RED if bad else UITheme.INK_SOFT)


func _unhandled_input(event: InputEvent) -> void:
	if page == "":
		return
	if page in ["race", "results"]:
		if event.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			_show("leave")
		return
	var tint := UIApi.shoulder(event)
	if tint != 0 and page in ["menu", "lobby"]:
		get_viewport().set_input_as_handled()
		_tabs.step(tint)
	if event.is_action_pressed("ui_cancel") or (page == "leave" and event.is_action_pressed("pause")):
		get_viewport().set_input_as_handled()
		UIApi.ui_sound(&"back")
		if page == "leave":
			_show("race" if _session.results.is_empty() else "results")
		else:
			_back()
