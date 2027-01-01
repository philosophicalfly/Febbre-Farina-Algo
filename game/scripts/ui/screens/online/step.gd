extends Control
## One step of the online screens, drawn at 1920x1080: a title, Back, and what the step is for.
## online_screen.gd shows one step at a time and listens to its signals.

signal back_requested

const P := preload("res://scripts/net/protocol.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")

const EDGE := 60.0 ## the margin on either side
const BIG := Vector2(620, 460) ## see big_card
const GAP := 48.0 ## between two buttons: room for their lean and for the ring

var session: Node
var page := Control.new()
var back: Button
var _title: Label
var _note: Label ## what is going on, or went wrong


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.size = Vector2(1920, 1080)
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(page)
	resized.connect(func() -> void: UIApi.fit(page, size))
	_title = label("", UITheme.PAGE, UITheme.INK, Rect2(1000, 40, 860, 90))
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	back = button("‹  Back", Rect2(EDGE, 56, 190, 52), func() -> void: back_requested.emit(), &"QuietButton")
	back.press_sound = &"back"
	back.add_theme_stylebox_override("normal", UITheme.plate())
	_note = label("", UITheme.LEAD, UITheme.INK, Rect2(), page, UITheme.FONT_UI)
	var box := UITheme.plate()
	box.content_margin_left = 28.0
	box.content_margin_right = 28.0
	box.content_margin_top = 6.0
	box.content_margin_bottom = 6.0
	_note.add_theme_stylebox_override("normal", box)
	_note.visible = false
	_build()


## Makes the step's own parts, once.
func _build() -> void:
	pass


## Shows the step. `focus()` follows once it is laid out.
func enter() -> void:
	visible = true
	UIApi.fit(page, size)
	refresh()
	focus.call_deferred()


func leave() -> void:
	visible = false


## The room, the connection or the track list has changed.
func refresh() -> void:
	pass


func focus() -> void:
	back.grab_focus()


## Says `text` in the step's own place for it, centred on a plate; an error in red.
func tell(text: String, bad := false) -> void:
	_note.visible = text != ""
	_note.text = text
	_note.size = _note.get_combined_minimum_size()
	_note.position.x = 960.0 - _note.size.x * 0.5
	_note.label_settings.font_color = UITheme.RED if bad else UITheme.INK


func label(text: String, px: int, color: Color, rect: Rect2, parent: Control = page, font: Font = UITheme.FONT_TITLE,
		centred := false) -> Label:
	return TrackCard.label(text, px, color, rect, parent, font, centred)


func button(text: String, rect: Rect2, pressed: Callable, kind: StringName = &"Button") -> Button:
	var b := InkButton.new()
	b.text = text
	b.theme_type_variation = kind
	b.position = rect.position
	b.size = rect.size
	b.pressed.connect(pressed)
	page.add_child(b)
	return b


## A frame for a track's picture, which fills it, on a card.
func frame(rect: Rect2, card: Control) -> TextureRect:
	var picture := TextureRect.new()
	picture.size = rect.size
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	TrackCard.window(rect, card).add_child(picture)
	return picture


## One of the two cards of a page that asks "this or that".
func big_card(title: String, text: String, x: float, pressed: Callable) -> Button:
	var card := TrackCard.button(Rect2(Vector2(x, 290), BIG), page)
	card.pressed.connect(func() -> void:
		UIApi.ui_sound(&"start")
		pressed.call())
	label(title.to_upper(), 58, UITheme.INK, Rect2(0, 260, BIG.x, 70), card, UITheme.FONT_TITLE, true)
	label(text, UITheme.LEAD, UITheme.INK_SOFT, Rect2(0, 335, BIG.x, 80), card, UITheme.FONT_UI, true)
	return card


## A dark plate behind what stands on the picture.
func plate(rect: Rect2, parent: Control = page) -> Panel:
	var p := Panel.new()
	p.add_theme_stylebox_override("panel", UITheme.card_box(20))
	p.position = rect.position
	p.size = rect.size
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(p)
	return p


## Left and right through `row`, which stops at its ends; up and down to the given ones.
static func link(row: Array, above: Control = null, below: Control = null) -> void:
	for i in row.size():
		var c: Control = row[i]
		c.focus_neighbor_left = (row[maxi(i - 1, 0)] as Control).get_path()
		c.focus_neighbor_right = (row[mini(i + 1, row.size() - 1)] as Control).get_path()
		c.focus_neighbor_top = (above if above != null else c).get_path()
		c.focus_neighbor_bottom = (below if below != null else c).get_path()


## "2 LAPS  ·  5.4 KM  ·  FLOWING", of a row of TRACKS.
static func facts(row: Dictionary) -> String:
	var parts := ["%d LAP%s" % [row["laps"], "" if row["laps"] == 1 else "S"], "%.1f KM" % (row["laps"] * row["metres"] / 1000.0), str(row["style"]).to_upper()]
	return "  ·  ".join(parts.filter(func(part: String) -> bool: return part != ""))


## "482 915": easier to read out than six digits in a row.
static func spaced(code: String) -> String:
	return code.left(3) + " " + code.substr(3)
