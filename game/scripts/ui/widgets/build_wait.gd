extends Control
## The wait for World Tour tracks that are still being built: a card with how far they are and a way out.
##   wait.open([id], "Building the track", "Back"); if await wait.closed: ...
## `closed` is true once they are all built. Leaving does not stop the building.

signal closed(built: bool)

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const PaperCard := preload("res://scripts/ui/widgets/paper_card.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const Spinner := preload("res://scripts/ui/widgets/loading_spinner.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const BAR := Vector2(520, 14)

var is_open := false

var _ids: Array = []
var _title: Label
var _note: Label
var _fill := ColorRect.new()
var _away: Button
var _return_focus: Control


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var scrim := ColorRect.new()
	scrim.color = Color(0, 0, 0, 0.6)
	scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(scrim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	var card := PaperCard.new()
	card.padding = Vector4(44, 36, 44, 34)
	center.add_child(card)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 16)
	card.add_child(col)
	_title = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.HEAD, UITheme.INK)
	col.add_child(_title)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	col.add_child(row)
	row.add_child(Spinner.new())
	_note = UITheme.make_label("", UITheme.FONT_UI, UITheme.BODY, UITheme.INK_SOFT)
	_note.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_note)
	var track := ColorRect.new()
	track.color = Color(UITheme.INK, 0.15)
	track.custom_minimum_size = BAR
	col.add_child(track)
	_fill.color = UITheme.RED
	track.add_child(_fill)
	_away = InkButton.new()
	_away.theme_type_variation = &"QuietButton"
	_away.size_flags_horizontal = Control.SIZE_SHRINK_END
	_away.press_sound = &"back"
	_away.pressed.connect(_close.bind(false))
	col.add_child(_away)
	visible = false


func open(ids: Array, title: String, away: String) -> void:
	_ids = ids
	is_open = true
	_title.text = title
	_away.text = away
	_return_focus = get_viewport().gui_get_focus_owner()
	UIApi.game().forge.world.want(ids)
	_show_progress()
	visible = true
	_away.grab_focus()


func _process(_delta: float) -> void:
	if not is_open:
		return
	if _ids.all(AlgoLib.built):
		_close(true)
	else:
		_show_progress()


func _show_progress() -> void:
	var world: Node = UIApi.game().forge.world
	_fill.size = Vector2(BAR.x * world.share(_ids), BAR.y)
	if world.failed != "":
		_note.text = world.failed
	elif _ids.size() > 1:
		_note.text = "%d of %d ready" % [_ids.filter(AlgoLib.built).size(), _ids.size()]
	else:
		_note.text = "This takes a moment, once"


func _close(built: bool) -> void:
	if not is_open:
		return
	is_open = false
	visible = false
	if _return_focus != null and is_instance_valid(_return_focus) and _return_focus.is_visible_in_tree():
		_return_focus.grab_focus()
	closed.emit(built)


func _input(event: InputEvent) -> void:
	if is_open and (event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause")):
		get_viewport().set_input_as_handled()
		_close(false)
