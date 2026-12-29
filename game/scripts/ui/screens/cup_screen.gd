extends Control
## Championship page, over the menu's car scene, in two faces:
##   choose - how many play
##   build  - the five tracks of the championship, the same cards as Quick Play; drives round them
##            take turns filling the screen behind
## A championship is run in one go: coming back here starts over.
## Emits `race` when the championship should be run; the title screen takes it from there.

signal race(fresh: bool)
signal back_requested

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")
const PlayerCards := preload("res://scripts/ui/widgets/player_cards.gd")
const TrackBackdrop := preload("res://scripts/ui/widgets/track_backdrop.gd")

const ROW_Y := 610.0 ## the cards' top
const SCENE_EVERY := 5.0 ## s before the drive behind moves on to the next of the five
const AUTO_GO := 3.0 ## s between "your track is ready" and the drive, when it was being waited for

var face := "choose"
var _root := Control.new() ## the 1920x1080 design, scaled to the screen
var _title: Label
var _sub: Label
var _page := Control.new() ## what the current face shows
var _backdrop := TrackBackdrop.new()
var _slots: Array[Dictionary] = []
var _maps: Array = [] ## the five tracks, looked up now and then
var _look_in := 0.0
var _going_in := -1.0 ## counting down to an automatic start
var _scene_at := 0 ## which of the five the drive behind goes round
var _scene_left := SCENE_EVERY
var _waiting := false ## the next race of a running championship is being waited for
var _next_button: Button
var _note: Label
var _leaving: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_backdrop)
	var shade := ColorRect.new()
	shade.color = Color(UITheme.NIGHT, 0.25)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_root.size = Vector2(1920, 1080)
	add_child(_root)
	_title = _label("", UITheme.PAGE, UITheme.INK, Rect2(360, 44, 1500, 86))
	_sub = _label("", UITheme.LEAD, UITheme.INK, Rect2(258, 128, 1600, 34))
	for l: Label in [_title, _sub]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.label_settings.outline_size = 8
		l.label_settings.outline_color = Color(0, 0, 0, 0.5)
	_root.add_child(_page)
	resized.connect(_fit)
	_fit()
	visible = false
	set_process(false)


func _fit() -> void:
	UIApi.fit(_root, size)


func open(delay := 0.0) -> void:
	_appear(delay)
	var game := UIApi.game()
	if game.cup_waiting:
		game.cup_waiting = false
		_show_set(true)
		return
	_show_choose()


## Where the car screen's Back returns to.
func reopen() -> void:
	_appear(0.0)
	_show_set()


func _appear(delay: float) -> void:
	UIMotion.kill(_leaving)
	visible = true
	set_process(true)
	modulate.a = 0.0
	_root.modulate.a = 1.0
	UIMotion.tween(self).tween_property(self, "modulate:a", 1.0, 0.25).set_delay(delay)


## Gone at once (behind an ink wipe or a loading screen).
func close() -> void:
	UIMotion.kill(_leaving)
	if not visible:
		return
	visible = false
	modulate.a = 1.0
	set_process(false)
	_backdrop.clear()
	_clear("", "")


## Gone with a fade, back to the hub.
func fade_out() -> void:
	_backdrop.clear()
	UIMotion.kill(_leaving)
	_leaving = UIMotion.tween(self)
	_leaving.tween_property(self, "modulate:a", 0.0, 0.22)
	_leaving.tween_callback(close)


## One step back inside the screen; from the first face, out of it. The generator carries on.
func back() -> void:
	if face == "choose":
		back_requested.emit()
	else:
		UIMotion.page(_root, _show_choose)


# ---------------------------------------------------------------- pieces

func _label(text: String, size_px: int, color: Color, rect: Rect2, parent: Control = null,
		font: Font = UITheme.FONT_TITLE) -> Label:
	var l := UITheme.make_label(text, font, size_px, color)
	l.position = rect.position
	l.size = rect.size
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(parent if parent != null else _root).add_child(l)
	return l


func _box(rect: Rect2, color: Color, parent: Control) -> ColorRect:
	var c := ColorRect.new()
	c.color = color
	c.position = rect.position
	c.size = rect.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(c)
	return c


func _button(text: String, rect: Rect2, primary: bool, pressed: Callable) -> Button:
	var b := InkButton.new()
	b.text = text
	b.theme_type_variation = &"PrimaryButton" if primary else &"QuietButton"
	b.add_theme_font_size_override("font_size", UITheme.LEAD)
	b.position = rect.position
	b.size = rect.size
	if pressed.is_valid():
		b.pressed.connect(pressed)
	_page.add_child(b)
	return b


func _clear(title: String, sub: String) -> void:
	_going_in = -1.0
	_next_button = null
	_note = null
	_title.text = title
	_sub.text = sub
	for c in _page.get_children():
		_page.remove_child(c)
		c.queue_free()
	_slots.clear()


## Left / right between neighbours of a row, nothing beyond its ends.
func _link_row(row: Array, below: Control = null, above: Control = null) -> void:
	for i in row.size():
		var c: Control = row[i]
		c.focus_neighbor_left = (row[maxi(i - 1, 0)] as Control).get_path()
		c.focus_neighbor_right = (row[mini(i + 1, row.size() - 1)] as Control).get_path()
		c.focus_neighbor_top = (above if above != null else c).get_path()
		c.focus_neighbor_bottom = (below if below != null else c).get_path()


# ---------------------------------------------------------------- choose

func _show_choose() -> void:
	face = "choose"
	_backdrop.clear()
	var game := UIApi.game()
	game.drop_cup_run()
	_clear("Championship", "FIVE RACES, ONE TRACK OF EACH STYLE")
	var back_b := _back_button()
	var cards := PlayerCards.build(_page, back_b, _on_choice)
	PlayerCards.focus(cards[int(game.championship["players"]) - 1], back_b)


func _back_button() -> Button:
	return _button("‹  Back", Rect2(60, 56, 190, 52), false, func() -> void:
		UIApi.ui_sound(&"back")
		back())


func _on_choice(count: int) -> void:
	var game := UIApi.game()
	if count != int(game.championship["players"]):
		game.new_cup(count)
	UIApi.ui_sound(&"start")
	UIMotion.page(_root, _show_set)


# ---------------------------------------------------------------- the set

## The five cards in one row. `waiting`: a championship stands here until its next track exists,
## and drives on by itself when it does.
func _show_set(waiting: bool = false) -> void:
	face = "build"
	_look_in = 0.0
	_waiting = waiting
	_scene_at = 0
	_scene_left = SCENE_EVERY
	_clear("Championship", "")
	var game := UIApi.game()
	for i in game.CUP_RACES:
		var holder := Control.new()
		holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.position = Vector2(TrackCard.LEFT + i * (TrackCard.SIZE.x + TrackCard.GAP.x), ROW_Y)
		_page.add_child(holder)
		_slots.append({"holder": holder, "shown": "?", "fill": null})
	_note = _label("", UITheme.LEAD, UITheme.RED, Rect2(560, ROW_Y - 60.0, 800, 36), _page)
	_note.label_settings.outline_size = 8
	_note.label_settings.outline_color = Color(0, 0, 0, 0.6)
	var back_b := _back_button()
	var buttons: Array = []
	if not waiting:
		var rotate := _button("Rotate tracks", Rect2(508, 1012, 380, 58), false, func() -> void:
			UIApi.ui_sound(&"start")
			UIApi.game().redraw_cup()
			UIMotion.page(_root, _show_set))
		buttons.append(rotate)
	_next_button = _button("Continue  ›" if waiting else "Start championship  ›",
			Rect2(710 if waiting else 912, 1012, 500, 58), true, func() -> void: _run(not _waiting))
	_next_button.visible = not waiting
	_next_button.disabled = true # until the first track exists there is nothing to start
	buttons.append(_next_button)
	_link_row(buttons)
	for c: Control in buttons:
		c.focus_neighbor_top = back_b.get_path()
	var first: Control = back_b if waiting else _next_button
	back_b.focus_neighbor_bottom = first.get_path()
	first.grab_focus()
	_update_set(0.0)


func _process(delta: float) -> void:
	if face == "build" and visible:
		_update_set(delta / maxf(Engine.time_scale, 0.001))


## Fills the cards as their tracks exist, and starts the drive when it was being waited for.
func _update_set(delta: float) -> void:
	var game := UIApi.game()
	var forge: Node = game.forge
	_look_in -= delta
	if _look_in <= 0.0: # reads the tracks folder: not every frame
		_look_in = 0.25
		_maps = game.cup_maps()
	var maps := _maps
	if maps.size() != game.CUP_RACES or _slots.size() != game.CUP_RACES:
		return
	var round_index := int(game.championship["round"]) if _waiting else 0
	var building := false
	var ids: Array = []
	for i in game.CUP_RACES:
		var slot: Dictionary = _slots[i]
		var m: Dictionary = maps[i]
		var id := str(m["id"])
		var raced := m.has("raced")
		building = building or m.has("pending")
		if id != "":
			ids.append(id)
		var showing := "raced" if raced else id
		if showing != slot["shown"]:
			slot["shown"] = showing
			var holder := slot["holder"] as Control
			if holder.get_child_count() > 0:
				holder.get_child(0).free()
			var card: Button
			if id != "":
				card = TrackCard.make(m, Vector2.ZERO, holder)
				slot["fill"] = null
			else:
				card = TrackCard.button(Rect2(Vector2.ZERO, TrackCard.SIZE), holder)
				_label("DONE" if raced else "?", UITheme.PAGE if raced else 130, Color(UITheme.INK if raced else UITheme.RED, 0.4),
						Rect2(0, 20, TrackCard.SIZE.x, 180), card)
				_label(str(m["style"]).to_upper(), UITheme.LEAD, UITheme.INK, Rect2(0, 218, TrackCard.SIZE.x, 44), card)
				if not raced:
					_label("BEING BUILT", UITheme.BODY, UITheme.RED, Rect2(0, 262, TrackCard.SIZE.x, 30), card, UITheme.FONT_UI)
					_box(Rect2(20, 306, TrackCard.SIZE.x - 40, 8), UITheme.NIGHT, card)
					slot["fill"] = _box(Rect2(20, 306, 0, 8), UITheme.RED, card)
			TrackCard.still(card)
		if slot["fill"] != null:
			(slot["fill"] as ColorRect).size.x = (TrackCard.SIZE.x - 40) * float(forge.style_share(str(m["style"])))
	_turn_scene(ids, delta)
	var next := str((maps[round_index] as Dictionary)["id"])
	var who := "" if int(game.championship["players"]) == 1 else "%d PLAYERS  ·  " % game.championship["players"]
	_sub.text = who + "FIVE RACES, ONE OF EACH STYLE"
	if forge.failed != "" and building:
		_note.text = forge.failed
		return
	if next != "" and _next_button != null and _next_button.disabled:
		_next_button.disabled = false
		UIApi.ui_sound(&"start")
		if _waiting:
			_next_button.visible = true
			_next_button.grab_focus()
			_going_in = AUTO_GO
	if _going_in >= 0.0:
		_going_in -= delta
		_note.text = "Next race is ready  ·  %d" % maxi(ceili(_going_in), 0)
		if _going_in < 0.0:
			_run(false)
	elif _waiting and next == "":
		_note.text = "Next race is being built"


## The drive behind: round each of the five in turn, from another camera every time.
func _turn_scene(ids: Array, delta: float) -> void:
	if ids.is_empty():
		return
	_scene_left -= delta
	if _scene_left <= 0.0:
		_scene_left = SCENE_EVERY
		_scene_at += 1
		if ids.size() == 1:
			_backdrop.next_shot()
	_backdrop.show_track(str(ids[_scene_at % ids.size()]))
	_backdrop.prefetch([ids[(_scene_at + 1) % ids.size()]])


func _run(fresh: bool) -> void:
	UIApi.ui_sound(&"start")
	race.emit(fresh)
