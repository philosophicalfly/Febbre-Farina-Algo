extends "res://scripts/ui/screens/online/step.gd"
## The five tracks of a championship, as the server dealt them.

signal deal_requested
signal confirmed

const ROW_Y := 330.0

var _cards := Control.new()
var _deal: Button
var _go: Button
var _drawn: Array = [] ## what the cards show: track ids, races run, pictures here


func _build() -> void:
	_title.text = "Championship"
	label("FIVE RACES, POINTS FOR THE FIRST EIGHT", UITheme.HEAD, UITheme.INK, Rect2(260, 200, 1400, 50), page, UITheme.FONT_TITLE, true)
	_cards.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_cards)
	_deal = button("Deal again", Rect2(508, 860, 380, 64), func() -> void: deal_requested.emit())
	_go = button("Continue  ›", Rect2(912, 860, 500, 64), func() -> void: confirmed.emit(), &"PrimaryButton")
	_go.press_sound = &"start"
	_note.position.y = 760
	link([_deal, _go], back)
	back.focus_neighbor_bottom = _go.get_path()
	session.pictured.connect(func(_id: String) -> void:
		if is_visible_in_tree():
			refresh())


func refresh() -> void:
	var ids: Array = session.room().get("cup", []).map(func(c: Dictionary) -> String: return c["id"])
	var came := _go.disabled and not ids.is_empty()
	_go.disabled = ids.is_empty()
	if came:
		_go.grab_focus()
	if ids.is_empty():
		tell("DRAWING FIVE TRACKS …")
		return
	tell("")
	session.want_pictures(ids.filter(func(id: String) -> bool: return TrackCard.picture_file(id) == ""))
	var now := [ids, session.room()["round"], ids.map(func(id: String) -> bool: return TrackCard.picture_file(id) != "")]
	if now == _drawn:
		return
	var dealt: bool = _drawn.is_empty() or _drawn[0] != ids
	_drawn = now
	for old in _cards.get_children():
		old.queue_free()
	for i in ids.size():
		var row: Dictionary = session.track_row(ids[i])
		if row.is_empty(): # the list is still on its way
			_drawn = []
			return
		var card := TrackCard.make(row, Vector2(TrackCard.LEFT + i * (TrackCard.SIZE.x + TrackCard.GAP.x), ROW_Y), _cards)
		TrackCard.still(card)
		label("RACE %d" % (i + 1) if i >= now[1] else "DONE", UITheme.HEAD, UITheme.RED, Rect2(card.position - Vector2(0, 54), Vector2(TrackCard.SIZE.x, 44)), _cards, UITheme.FONT_TITLE, true)
		if dealt:
			UIMotion.rise_in(card, i * 0.06)


func focus() -> void:
	(_deal if _go.disabled else _go).grab_focus()
