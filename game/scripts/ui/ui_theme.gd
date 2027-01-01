extends RefCounted
## Palette, fonts and the shared Theme for the whole UI layer.
## Every colour and type decision in scripts/ui derives from the constants here.

# ---------------------------------------------------------------- palette
const INK := Color("eef2f6")
const INK_SOFT := Color(INK, 0.66)
const PAPER := Color("0e0e0e")
const NIGHT := Color("0c0e12") ## behind a whole page, and the ink of the screen wipe
## Every panel, card and gauge: almost black, a tenth see-through, never outlined (owner's wish).
const PANEL := Color(0.055, 0.055, 0.055, 0.9)
const RED := Color("e3141c")
const GOLD := Color("ffd31a")
const GREEN := Color("5d9a4c") ## a better time
const LIVELY := Color("6fcf57") ## ready, a good connection
## Player 1 to 4, wherever players are told apart.
const PLAYERS: Array[Color] = [RED, GOLD, Color("2f7bff"), Color("2fbf4a")]

# ---------------------------------------------------------------- type
const FONT_UI := preload("res://assets/fonts/titillium_bold.ttf")
const FONT_TITLE := preload("res://assets/fonts/titillium_title.ttf")
## The sizes of all lettering on the 1920x1080 canvas.
const CAPTION := 16
const BODY := 20
const LEAD := 24
const HEAD := 32
const TITLE := 44
const PAGE := 66
const HUGE := 96

const FOCUS_LINE := 4 ## px, the selection's red outline

static var _theme: Theme


## Tracked font: letter spacing in pixels on top of the base face.
static func tracked(base: Font, spacing: int) -> FontVariation:
	var fv := FontVariation.new()
	fv.base_font = base
	fv.spacing_glyph = spacing
	return fv


## The Coupé cut, the one shape of every button and card: the obtuse corners (top left, bottom
## right) are rounded and the acute ones (top right, bottom left) stay sharp. Small items also
## lean into a parallelogram; big cards (`lean` 0) stand upright.
const LEAN := 0.26
const CUT_ROUND := 22
const CUT_SHARP := 2


static func cut(sb: StyleBoxFlat, round_px: int = CUT_ROUND, lean: float = LEAN) -> StyleBoxFlat:
	# leaning the other way (the HUD's right side), the other two corners are the obtuse ones
	var sharp := mini(CUT_SHARP, round_px)
	sb.corner_radius_top_left = sharp if lean < 0.0 else round_px
	sb.corner_radius_bottom_right = sharp if lean < 0.0 else round_px
	sb.corner_radius_top_right = round_px if lean < 0.0 else sharp
	sb.corner_radius_bottom_left = round_px if lean < 0.0 else sharp
	sb.corner_detail = 10
	sb.skew = Vector2(lean, 0.0)
	return sb


## The leaning card behind a title or a button that stands on a picture.
static func plate() -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = PANEL
	return cut(sb, 18)


## The one menu card: upright, two corners round and two sharp.
static func card_box(round_px: int = 28) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = PANEL
	cut(sb, round_px, 0.0)
	return sb


static func pill(bg: Color, shadow_alpha: float = 0.14, border: Color = Color(0, 0, 0, 0)) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	# dark backgrounds all become the one panel colour; accent fills keep their own
	sb.bg_color = PANEL if bg.a > 0.0 and bg.v < 0.25 else bg
	cut(sb)
	sb.content_margin_left = 26
	sb.content_margin_right = 26
	sb.content_margin_top = 13
	sb.content_margin_bottom = 13
	sb.anti_aliasing_size = 1.2
	if border.a > 0.0:
		sb.border_color = border
		sb.set_border_width_all(2)
	return sb


static func label_settings(font: Font, size: int, color: Color, shadow: bool = false) -> LabelSettings:
	var ls := LabelSettings.new()
	ls.font = font
	ls.font_size = size
	ls.font_color = color
	if shadow:
		ls.shadow_color = Color(INK, 0.35)
		ls.shadow_size = 10
		ls.shadow_offset = Vector2(0, 2)
	return ls


static func make_label(text: String, font: Font, size: int, color: Color, shadow: bool = false) -> Label:
	var l := Label.new()
	l.text = text
	l.label_settings = label_settings(font, size, color, shadow)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Shared Theme: paper-pill buttons, ink text, focus handled by UIFocusRing (empty focus box).
static func get_theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = FONT_UI
	t.default_font_size = BODY
	t.set_color("font_color", "Label", INK)

	var normal := pill(Color(PAPER, 0.86))
	var hover := pill(Color("333b49"), 0.3)
	var pressed := pill(Color(PAPER, 0.97), 0.08)
	var disabled := pill(Color(PAPER, 0.45), 0.0)
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", hover)
	t.set_stylebox("pressed", "Button", pressed)
	t.set_stylebox("hover_pressed", "Button", pressed)
	t.set_stylebox("disabled", "Button", disabled)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_hover_pressed_color", "font_pressed_color"]:
		t.set_color(c, "Button", INK)
	t.set_color("font_disabled_color", "Button", INK_SOFT)
	t.set_font("font", "Button", FONT_UI)
	t.set_font_size("font_size", "Button", LEAD)
	t.set_constant("h_separation", "Button", 12)

	# Primary button variation: red, white text (Retry / Resume / Start).
	t.set_type_variation("PrimaryButton", "Button")
	t.set_stylebox("normal", "PrimaryButton", pill(RED, 0.3))
	t.set_stylebox("hover", "PrimaryButton", pill(RED.lightened(0.08), 0.36))
	t.set_stylebox("pressed", "PrimaryButton", pill(RED.darkened(0.08), 0.18))
	t.set_stylebox("hover_pressed", "PrimaryButton", pill(RED.darkened(0.08), 0.18))
	t.set_stylebox("focus", "PrimaryButton", StyleBoxEmpty.new())
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_hover_pressed_color", "font_pressed_color"]:
		t.set_color(c, "PrimaryButton", INK)

	# Quiet text button (Quit, Back): no fill until hovered.
	t.set_type_variation("QuietButton", "Button")
	t.set_stylebox("normal", "QuietButton", pill(Color(PAPER, 0.0), 0.0))
	t.set_stylebox("hover", "QuietButton", pill(Color(PAPER, 0.8), 0.1))
	t.set_stylebox("pressed", "QuietButton", pill(Color(PAPER, 0.9), 0.0))
	t.set_stylebox("hover_pressed", "QuietButton", pill(Color(PAPER, 0.9), 0.0))
	t.set_stylebox("focus", "QuietButton", StyleBoxEmpty.new())
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_hover_pressed_color", "font_pressed_color"]:
		t.set_color(c, "QuietButton", INK)
	_theme = t
	return t
