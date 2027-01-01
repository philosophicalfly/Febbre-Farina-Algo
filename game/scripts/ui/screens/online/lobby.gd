extends "res://scripts/ui/screens/online/step.gd"
## The waiting room: the code to give away, who is here and how far they are, and the race that comes next.

signal car_requested
signal race_requested
signal options_requested

const Bots := preload("res://scripts/sim/bots.gd")
const SeatCard := preload("res://scripts/ui/widgets/seat_card.gd")
const CODE := Rect2(EDGE, 136, 1200, 170)
const SEATS := Rect2(EDGE, 326, 1200, 570)
const SEAT_TALL := 180.0 ## at most
const NEXT := Rect2(1290, 136, 570, 760)
const PICTURE := Rect2(TrackCard.INSET, TrackCard.INSET, 550, 270)
const SPACE := 16.0 ## between two seats
const COPIED := 2.0 ## seconds the button says so

var _code: Label
var _copy: Button
var _seats: Array[SeatCard] = []
var _here := {} ## player id -> their seat's number, to see who is new
var _picture: TextureRect
var _pictured := "" ## the track in it
var _round: Label
var _name: Label
var _facts: Label
var _table := Control.new()
var _main: Button ## Start for the host, Ready for the others
var _car: Button
var _race: Button
var _options: Button
var _shown_buttons: Array = []


func _build() -> void:
	_title.text = "Waiting room"
	back.text = "‹  Leave room"
	back.size.x = 250
	var code_plate := plate(CODE)
	label("ROOM CODE", UITheme.LEAD, UITheme.INK_SOFT, Rect2(40, 14, 400, 40), code_plate, UITheme.FONT_UI)
	_code = label("", 104, UITheme.INK, Rect2(38, 46, 600, 116), code_plate)
	label("Give it to your friends:\nOnline, Join room", UITheme.BODY, UITheme.INK_SOFT, Rect2(520, 44, 330, 80), code_plate, UITheme.FONT_UI)
	_copy = button("Copy code", Rect2(CODE.end - Vector2(300, 117), Vector2(260, 64)), _copy_code)
	for i in P.MAX_PLAYERS:
		var seat := SeatCard.new()
		page.add_child(seat)
		_seats.append(seat)
	var next := plate(NEXT)
	_picture = frame(PICTURE, next)
	_round = label("", UITheme.LEAD, UITheme.RED, Rect2(26, 290, 520, 36), next, UITheme.FONT_UI)
	_name = label("", UITheme.TITLE, UITheme.INK, Rect2(26, 324, 520, 56), next)
	_facts = label("", UITheme.BODY, UITheme.INK_SOFT, Rect2(26, 382, 520, 60), next, UITheme.FONT_UI)
	_table.position = Vector2(26, 450)
	_table.mouse_filter = Control.MOUSE_FILTER_IGNORE
	next.add_child(_table)
	_note.position.y = 908
	_main = button("", Rect2(0, 972, 420, 68), _on_main, &"PrimaryButton")
	_main.press_sound = &"start"
	_car = button("Change car", Rect2(0, 972, 270, 68), func() -> void: car_requested.emit())
	_race = button("Change race", Rect2(0, 972, 270, 68), func() -> void: race_requested.emit())
	_options = button("Room options", Rect2(0, 972, 290, 68), func() -> void: options_requested.emit())
	session.pictured.connect(func(_id: String) -> void:
		if is_visible_in_tree():
			_show_race())


func enter() -> void:
	_here.clear()
	_shown_buttons = []
	session.tell({"state": maxi(session.me().get("state", 0), P.Seat.WAITING)})
	super()


func focus() -> void:
	(_main if not _main.disabled else _copy).grab_focus()


func refresh() -> void:
	var room: Dictionary = session.room()
	if room.is_empty(): # reconnecting: what is known stays on the screen
		tell(session.status, true)
		return
	_code.text = spaced(room["code"])
	_show_seats(room)
	_show_race()
	_show_buttons(room)


func _copy_code() -> void:
	DisplayServer.clipboard_set(session.room().get("code", ""))
	_copy.text = "Copied  ✓"
	get_tree().create_timer(COPIED, true, false, true).timeout.connect(func() -> void: _copy.text = "Copy code")


# ---------------------------------------------------------------- who is here

func _show_seats(room: Dictionary) -> void:
	var members: Array = room["members"]
	var places := mini(members.size() + 1, P.MAX_PLAYERS) # one more chair than there are drivers
	var columns := 2 if places <= 8 else 4
	var rows := ceili(float(places) / columns)
	var cell := Vector2((SEATS.size.x - SPACE * (columns - 1)) / columns, minf((SEATS.size.y - SPACE * (rows - 1)) / rows, SEAT_TALL))
	var came := false
	var were := _here
	_here = {}
	for i in _seats.size():
		var seat := _seats[i]
		seat.visible = i < places
		if not seat.visible:
			continue
		seat.position = SEATS.position + Vector2(i % columns, i / columns) * (cell + Vector2(SPACE, SPACE))
		seat.size = cell
		if i >= members.size():
			seat.show_member({})
			continue
		var m: Dictionary = members[i]
		seat.show_member(m, m["id"] == room["host_id"], m["id"] == session.client.player_id, room["track"] != "")
		_here[m["id"]] = i
		if not were.is_empty() and not were.has(m["id"]):
			came = true
			UIMotion.rise_in(seat)
	if came:
		UIApi.ui_sound(&"start")
	elif were.size() > _here.size():
		UIApi.ui_sound(&"back")


# ---------------------------------------------------------------- the next race

func _show_race() -> void:
	var room: Dictionary = session.room()
	if room.is_empty():
		return
	var id: String = room["track"]
	var row: Dictionary = session.track_row(id)
	var cup: bool = not room["cup"].is_empty()
	_round.text = "CHAMPIONSHIP  ·  RACE %d OF %d" % [mini(room["round"] + 1, P.CUP_RACES), P.CUP_RACES] if cup else "SINGLE RACE"
	_round.text += "  ·  BOTS: " + Bots.LEVELS[room["bots"]].to_upper() if room["bots"] > 0 else ""
	if row.is_empty():
		_name.text = "NO TRACK YET"
		_facts.text = "The host is choosing" if not session.hosting() else "Choose one with Change race"
		_picture.texture = null
		_pictured = ""
	else:
		_name.text = str(row["name"]).to_upper()
		_name.label_settings.font_size = TrackCard.fitted(_name.text, UITheme.TITLE, _name.size.x)
		_facts.text = "%s\n%s" % [row["chip"], facts(row)]
		if _pictured != id:
			_picture.texture = TrackCard.picture(id)
			_pictured = id if _picture.texture != null else ""
			if _pictured == "":
				session.want_pictures([id])
	for old in _table.get_children():
		old.queue_free()
	if cup:
		_fill_table(room["table"])


## The best of the table, and us wherever we are.
func _fill_table(table: Array) -> void:
	const LINES := 7
	const TALL := 40.0
	var mine := table.find_custom(func(row: Dictionary) -> bool: return row["id"] == session.client.player_id)
	var places := range(mini(LINES, table.size()))
	if mine >= LINES:
		places[-1] = mine
	for k in places.size():
		var row: Dictionary = table[places[k]]
		var ink := UITheme.RED if places[k] == mine else UITheme.INK
		label("%d" % (places[k] + 1), UITheme.LEAD, ink, Rect2(0, k * TALL, 40, TALL), _table, UITheme.FONT_UI)
		label(row["name"], UITheme.LEAD, ink, Rect2(50, k * TALL, 360, TALL), _table, UITheme.FONT_UI)
		var points := label("%d pts" % row["points"], UITheme.LEAD, ink, Rect2(400, k * TALL, 118, TALL), _table, UITheme.FONT_UI)
		points.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT


# ---------------------------------------------------------------- what to do

func _show_buttons(room: Dictionary) -> void:
	var hosting: bool = session.hosting()
	var here: Array = room["members"].filter(func(m: Dictionary) -> bool: return not m["bits"] & P.BIT_AWAY)
	var guests := here.filter(func(m: Dictionary) -> bool: return m["id"] != room["host_id"])
	var ready := guests.filter(func(m: Dictionary) -> bool: return m["state"] == P.Seat.READY).size()
	var mine: int = session.me()["state"]
	var open: bool = room["phase"] == P.Phase.LOBBY
	if hosting:
		_main.text = "Start race" if room["round"] == 0 else "Start race %d" % (room["round"] + 1)
		_main.disabled = guests.is_empty() or not open
	else:
		_main.text = "Ready  ✓" if mine == P.Seat.READY else "I'm ready"
		_main.disabled = false
	if room["phase"] == P.Phase.LOADING:
		tell("THE RACE IS ABOUT TO START  ·  %s" % session.status)
	elif not open:
		tell("A RACE IS UNDER WAY. YOU ARE IN FOR THE NEXT ONE")
	elif not hosting and _host_chooses(room):
		tell("THE HOST IS CHOOSING WHAT COMES NEXT")
	elif guests.is_empty():
		tell("GIVE A FRIEND THE CODE: YOU NEED ONE MORE DRIVER TO START")
	elif hosting:
		tell("EVERYBODY IS READY" if ready == guests.size() else "%d OF %d READY  ·  YOU CAN START WITHOUT WAITING" % [ready, guests.size()])
	elif mine == P.Seat.READY:
		tell("WAITING FOR THE HOST TO START THE RACE")
	else:
		tell("PRESS READY WHEN YOU ARE")
	var row: Array = [_main, _car, _race, _options] if hosting else [_main, _car]
	if row != _shown_buttons:
		_lay_buttons(row)
	elif _main.disabled and _main.has_focus():
		_copy.grab_focus()


func _host_chooses(room: Dictionary) -> bool:
	return room["members"].any(func(m: Dictionary) -> bool: return m["id"] == room["host_id"] and m["state"] == P.Seat.CHOOSING)


func _lay_buttons(row: Array) -> void:
	var held := get_viewport().gui_get_focus_owner() if is_visible_in_tree() else null
	_shown_buttons = row
	var wide := GAP * (row.size() - 1)
	for b: Button in row:
		wide += b.size.x
	var x := 960.0 - wide * 0.5
	for b: Button in [_main, _car, _race, _options]:
		b.visible = b in row
		if b.visible:
			b.position.x = x
			x += b.size.x + GAP
	link(row, _copy)
	link([_copy], back, _main)
	back.focus_neighbor_bottom = _copy.get_path()
	if held != null and not held.is_visible_in_tree():
		focus()


func _on_main() -> void:
	if session.hosting():
		session.start()
	else:
		var ready: bool = session.me().get("state", 0) == P.Seat.READY
		session.tell({"state": P.Seat.WAITING if ready else P.Seat.READY})
