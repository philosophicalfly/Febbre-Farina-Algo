extends Button
## Title hub entry. All entries are one size at one spacing; the focused one grows and opens room round
## itself, like an accordion. Focus puts the menus' panel behind it; the red outline is the global
## FocusRing's. Mouse hover grabs focus like every other control.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")

const PAD := 26.0 ## beside the title, room for the focus panel
const REST_H := 46.0
const FOCUS_H := 82.0
const REST_SCALE := 0.64 ## of the focused size

@export var press_sound: StringName = &"click"

## The title, moved by the screen's entrance and exit (the button itself is laid out by its column).
var content := Control.new()

var _title := UITheme.make_label("", UITheme.FONT_TITLE, UITheme.TITLE, UITheme.INK)
var _panel := StyleBoxFlat.new()
var _focus_t := 0.0


func setup(title: String) -> void:
	_title.text = title


func _ready() -> void:
	UITheme.cut(_panel)
	for s in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		add_theme_stylebox_override(s, _panel)
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	mouse_entered.connect(func() -> void:
		if not disabled:
			grab_focus())
	focus_entered.connect(func() -> void:
		if is_visible_in_tree():
			UIApi.ui_sound(&"hover"))
	pressed.connect(func() -> void:
		if press_sound != &"":
			UIApi.ui_sound(press_sound))
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(content)
	_title.label_settings.outline_size = 10
	_title.label_settings.outline_color = Color(0, 0, 0, 0.45)
	content.add_child(_title)
	_fit()


## Takes the size the focus asks for at once, with no easing.
func snap() -> void:
	_focus_t = 1.0 if has_focus() else 0.0
	_fit()


func _fit() -> void:
	var text := _title.get_combined_minimum_size()
	var grown := lerpf(REST_SCALE, 1.0, _focus_t)
	var high := lerpf(REST_H, FOCUS_H, _focus_t)
	_title.size = text
	_title.scale = Vector2.ONE * grown
	_title.position = Vector2(PAD, (high - text.y * grown) * 0.5)
	custom_minimum_size = Vector2(text.x * grown + PAD * 2.0, high)
	_panel.bg_color = Color(UITheme.PANEL, UITheme.PANEL.a * _focus_t * content.modulate.a)


func _process(delta: float) -> void:
	_focus_t = lerpf(_focus_t, 1.0 if has_focus() else 0.0, UIMotion.damp(18.0, minf(UIMotion.real_delta(delta), 0.05)))
	_fit()
