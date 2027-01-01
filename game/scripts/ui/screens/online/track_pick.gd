extends "res://scripts/ui/screens/online/step.gd"
## The host chooses the track among the server's: small cards on the right, the one in focus large on the left.

signal picked(id: String) ## "": a surprise

const RouteOverlay := preload("res://scripts/ui/widgets/route_overlay.gd")
const HERO := Rect2(EDGE, 160, 860, 800)
const HERO_PICTURE := Rect2(TrackCard.INSET, TrackCard.INSET, 840, 560)
const CELL := Vector2(213, 178)
const SPACE := 16.0 ## between the small cards
const LEFT := 960.0
const COLUMNS := 4
const MOST := 15 ## tracks: with the surprise they fill four rows
const SURPRISE := ""

var _grid := Control.new()
var _cards := {} ## track id -> its small card
var _frames := {} ## track id -> the picture on it
var _shown := "none" ## the id in the large card
var _picture: TextureRect
var _mark: Label ## in the picture's place: the surprise, or on its way
var _route: RouteOverlay
var _name: Label
var _chip: Label
var _facts: Label
var _textures := {} ## track id -> its picture


func _build() -> void:
	_title.text = "Choose the track"
	var hero := plate(HERO)
	_picture = frame(HERO_PICTURE, hero)
	_mark = label("", 300, UITheme.RED, HERO_PICTURE, hero, UITheme.FONT_TITLE, true)
	_name = label("", 58, UITheme.INK, Rect2(30, 585, 800, 76), hero)
	_chip = label("", UITheme.LEAD, UITheme.INK_SOFT, Rect2(30, 660, 800, 40), hero, UITheme.FONT_UI)
	_facts = label("", UITheme.HEAD, UITheme.RED, Rect2(30, 710, 800, 50), hero, UITheme.FONT_UI)
	_grid.position = Vector2(LEFT, HERO.position.y)
	_grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_grid)
	_note.position.y = 990
	session.pictured.connect(func(id: String) -> void:
		if is_visible_in_tree():
			_dress(id))


func enter() -> void:
	super()
	tell("The race goes to the track you press")


func refresh() -> void:
	var rows: Array = session.tracks.filter(func(row: Dictionary) -> bool: return row["offered"] == 1).slice(0, MOST)
	var ids := [SURPRISE] + rows.map(func(row: Dictionary) -> String: return row["id"])
	if ids == _cards.keys():
		return
	var held := _held()
	for card: Button in _cards.values():
		card.free()
	_cards.clear()
	for row: Dictionary in [{"id": SURPRISE, "name": "Surprise me"}] + rows:
		_add(row)
	_link()
	for id: String in ids:
		if id != SURPRISE:
			_dress(id)
	session.want_pictures(ids.filter(func(id: String) -> bool: return not _textures.has(id)))
	if held != "none":
		(_cards.get(held, _cards[SURPRISE]) as Button).grab_focus()


## The id of the card in focus, or "none".
func _held() -> String:
	for id: String in _cards:
		if _cards[id].has_focus():
			return id
	return "none"


func _add(row: Dictionary) -> void:
	var id: String = row["id"]
	var i := _cards.size()
	var card := TrackCard.button(Rect2(Vector2(i % COLUMNS * (CELL.x + SPACE), i / COLUMNS * (CELL.y + SPACE)), CELL), _grid)
	_frames[id] = frame(Rect2(8, 8, CELL.x - 16, 122), card)
	if id == SURPRISE:
		label("?", 100, UITheme.RED, Rect2(8, 8, CELL.x - 16, 122), card, UITheme.FONT_TITLE, true)
	label(row["name"], TrackCard.fitted(row["name"], UITheme.BODY, CELL.x - 20), UITheme.INK, Rect2(10, 134, CELL.x - 20, 36), card, UITheme.FONT_TITLE, true)
	card.focus_entered.connect(_show.bind(id))
	card.pressed.connect(func() -> void:
		UIApi.ui_sound(&"start")
		picked.emit(id))
	_cards[id] = card


func _link() -> void:
	var cards := _cards.values()
	for i in cards.size():
		var row := i / COLUMNS * COLUMNS
		link(cards.slice(row, row + COLUMNS))
	for i in cards.size():
		var card: Button = cards[i]
		card.focus_neighbor_top = (cards[i - COLUMNS] if i >= COLUMNS else back).get_path()
		card.focus_neighbor_bottom = cards[mini(i + COLUMNS, cards.size() - 1)].get_path()
	back.focus_neighbor_bottom = cards[0].get_path()


## Puts the picture of a track on its cards, if it is here.
func _dress(id: String) -> void:
	if not _textures.has(id):
		var picture := TrackCard.picture(id)
		if picture == null:
			return
		_textures[id] = picture
	if _cards.has(id):
		_frames[id].texture = _textures[id]
	if id == _shown:
		_show(id)


func _show(id: String) -> void:
	_shown = id
	var row: Dictionary = session.track_row(id)
	_picture.texture = _textures.get(id)
	_mark.text = "" if _picture.texture != null else "?" if id == SURPRISE else "…"
	if _route != null:
		_route.queue_free()
		_route = null
	if id == SURPRISE:
		_name.text = "SURPRISE ME"
		_chip.text = "A track this room has not raced yet"
		_facts.text = ""
		return
	_name.text = str(row["name"]).to_upper()
	_name.label_settings.font_size = TrackCard.fitted(_name.text, 58, _name.size.x)
	_chip.text = row["chip"]
	_facts.text = facts(row)
	if _picture.texture != null:
		_route = RouteOverlay.new()
		var seen := _picture.texture.get_size()
		_route.size = seen * maxf(_picture.size.x / seen.x, _picture.size.y / seen.y)
		_route.position = (_picture.size - _route.size) * 0.5
		_route.load_route(id)
		_route.emphasis = 1.0
		_picture.add_child(_route)
		UIMotion.tween(_route).tween_property(_route, "reveal", 1.0, 0.9).from(0.0).set_trans(Tween.TRANS_SINE)


func focus() -> void:
	(_cards.get(session.room().get("track", ""), _cards[SURPRISE]) as Button).grab_focus()
