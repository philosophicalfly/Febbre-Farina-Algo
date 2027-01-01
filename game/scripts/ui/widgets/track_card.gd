extends RefCounted
## The one track card, the same in Quick Play and Championship: map, route, name,
## laps and length, place. `button` is also the plain menu card (the race type choice).

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const RouteOverlay := preload("res://scripts/ui/widgets/route_overlay.gd")

const SIZE := Vector2(340, 330)
const GAP := Vector2(20, 24)
const LEFT := 70.0 ## of the first of five in a row, on the 1920 design
const INSET := 10.0 ## of the picture in the card
const ROUND := 28 ## of the card's round corners


## The window of a picture at `rect` on a card (a Button or a Panel): it cuts what is put in it, round
## along the top. The card gets both top corners round to match.
static func window(rect: Rect2, card: Control) -> Panel:
	var box := StyleBoxFlat.new()
	for state: StringName in [&"normal", &"focus"] if card is Button else [&"panel"]: # button() shares these two boxes among all its states
		var edge := card.get_theme_stylebox(state) as StyleBoxFlat
		edge.corner_radius_top_right = edge.corner_radius_top_left
		box.corner_radius_top_left = maxi(edge.corner_radius_top_left - int(rect.position.y), 0)
	box.corner_radius_top_right = box.corner_radius_top_left
	box.corner_detail = 10
	box.bg_color = UITheme.NIGHT
	var holder := Panel.new()
	holder.position = rect.position
	holder.size = rect.size
	holder.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_theme_stylebox_override(&"panel", box)
	card.add_child(holder)
	return holder


## The file with the picture of a track from above; "" when it has none.
static func picture_file(id: String) -> String:
	var file := AlgoLib.path(id, "_top.png")
	return file if ResourceLoader.exists(file) or FileAccess.file_exists(file) else ""


static func picture(id: String) -> Texture2D:
	var file := picture_file(id)
	if file == "":
		return null
	if ResourceLoader.exists(file): # a World Tour track: in a player's build only the imported picture is there
		return load(file)
	var img := Image.load_from_file(ProjectSettings.globalize_path(file))
	return ImageTexture.create_from_image(img) if img != null else null


static func button(rect: Rect2, parent: Control) -> Button:
	var card := Button.new()
	card.position = rect.position
	card.size = rect.size
	var normal := UITheme.card_box(ROUND)
	var lit := UITheme.card_box(ROUND)
	lit.border_color = UITheme.RED
	lit.set_border_width_all(UITheme.FOCUS_LINE)
	for s in ["normal", "disabled"]:
		card.add_theme_stylebox_override(s, normal)
	for s in ["hover", "pressed", "hover_pressed", "focus"]:
		card.add_theme_stylebox_override(s, lit)
	card.set_meta(&"no_focus_ring", true)
	card.mouse_entered.connect(func() -> void:
		if card.focus_mode != Control.FOCUS_NONE:
			card.grab_focus())
	card.focus_entered.connect(func() -> void: UIApi.ui_sound(&"hover"))
	parent.add_child(card)
	return card


## A card that is only shown (championship).
static func still(card: Button) -> void:
	card.focus_mode = Control.FOCUS_NONE
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func label(text: String, px: int, color: Color, rect: Rect2, parent: Control,
		font: Font = UITheme.FONT_TITLE, centred := false) -> Label:
	var l := UITheme.make_label(text, font, px, color)
	l.position = rect.position
	l.size = rect.size
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centred else HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.label_settings.outline_size = 8
	l.label_settings.outline_color = Color(0, 0, 0, 0.5)
	parent.add_child(l)
	return l


## The font size, `px` at most, at which a name in the title font is no wider than `wide`.
static func fitted(text: String, px: int, wide: float) -> int:
	while px > UITheme.CAPTION and UITheme.FONT_TITLE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > wide:
		px -= 1
	return px


static func make(m: Dictionary, at: Vector2, parent: Control) -> Button:
	var id := str(m["id"])
	var card := button(Rect2(at, SIZE), parent)
	var holder := window(Rect2(INSET, INSET, SIZE.x - INSET * 2.0, 205), card)
	var tex := picture(id)
	if tex != null:
		var t := TextureRect.new()
		t.texture = tex
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.size = holder.size
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(t)
	var km := 0.0
	var route := RouteOverlay.new()
	# laid exactly on the picture, which covers the window and so runs past two of its sides
	route.size = holder.size
	if tex != null:
		route.size = tex.get_size() * maxf(holder.size.x / tex.get_width(), holder.size.y / tex.get_height())
		route.position = (holder.size - route.size) * 0.5
	if route.load_route(id):
		km = route.length_m / 1000.0
		holder.add_child(route)
	else:
		route.free()
	km = m.get("metres", km * 1000.0) / 1000.0 # an online track may not be here yet: the server tells
	var laps: int = m["laps"] if m.has("metres") else UIApi.game().laps_of(id)
	var name_text := str(m.get("name", "")).to_upper()
	var px := fitted(name_text, 30, SIZE.x - 36.0)
	label(name_text, px, UITheme.INK, Rect2(18, 220, SIZE.x - 30, 44), card)
	label("%d LAP%s  ·  %.1f KM" % [laps, "" if laps == 1 else "S", km * laps], UITheme.BODY, UITheme.RED,
			Rect2(18, 263, SIZE.x - 30, 30), card, UITheme.FONT_UI)
	label(str(m.get("chip", "")), UITheme.BODY, Color(UITheme.INK, 0.65),
			Rect2(18, 292, SIZE.x - 30, 28), card, UITheme.FONT_UI)
	return card
