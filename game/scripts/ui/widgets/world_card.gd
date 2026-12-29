extends Control
## A race of the World Tour as a card: the track card of Quick Play with the best result of any player on its
## top border. While it is selected its picture turns between a drive round the track and the map.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")
const TrackTheatre := preload("res://scripts/ui/widgets/track_theatre.gd")
const TrackViews := preload("res://scripts/ui/widgets/track_views.gd")
const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const Celebration := preload("res://scripts/ui/widgets/celebration.gd")

const GROW := 1.3 ## of the Quick Play card
const DWELL := 0.3 ## s on a card before its scene is built
const LIVE := 5.0 ## s of the drive round the track
const MAP := 3.0 ## ... then s of its drawing, and round again
const FADE := 0.35
const CUP := 86.0

var button: Button
var track_id := ""
var _place := 0 ## best result, 0: not raced yet
var _gem := Trophy.NO_GEM
var _badge := Control.new()
var _picture: Control ## the card's window on the track
var _scene: TrackTheatre
var _rig: ShotRig
var _chosen := 0.0 ## s this card has been selected


func setup(map: Dictionary) -> void:
	track_id = map["id"]
	var tour: RefCounted = UIApi.game().world_tour
	_place = tour.best.get(track_id, 0)
	_gem = tour.gems.get(track_id, Trophy.NO_GEM)
	size = TrackCard.SIZE * GROW
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	button = TrackCard.make(map, Vector2.ZERO, self)
	button.scale = Vector2.ONE * GROW
	button.focus_entered.connect(func() -> void:
		_chosen = 0.0
		if FileAccess.file_exists(AlgoLib.path(track_id, ".view")):
			TrackViews.want([track_id]))
	button.focus_exited.connect(_drop_scene)
	_picture = button.get_child(0)
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_badge.position = Vector2(size.x * 0.5, 0.0)
	_badge.draw.connect(_draw_badge)
	add_child(_badge)


func _process(delta: float) -> void:
	if _gem != Trophy.NO_GEM:
		_badge.queue_redraw()
	if not button.has_focus() or not is_visible_in_tree():
		return
	var d := UIMotion.real_delta(delta)
	_chosen += d
	TrackViews.pump()
	if _scene == null:
		# (not for a card the cursor only runs across: a scene is dear to build)
		if _chosen < DWELL or not TrackViews.ready(track_id):
			return
		_open_scene()
		_chosen = 0.0 # the drive has its full time however long its view took
	_rig.advance(d)
	var live := fmod(_chosen, LIVE + MAP) < LIVE
	if live and _scene.modulate.a == 0.0:
		_rig.next()
	_scene.modulate.a = move_toward(_scene.modulate.a, 1.0 if live else 0.0, d / FADE)
	_scene.visible = _scene.modulate.a > 0.0 or live


func _open_scene() -> void:
	_rig = ShotRig.new()
	_rig.centred = true
	_scene = TrackTheatre.new()
	_scene.rig = _rig
	_scene.size = _picture.size * 2.0 # drawn at twice the card's size, so it stays sharp on it
	_scene.scale = Vector2.ONE * 0.5
	_scene.modulate.a = 0.0
	_picture.add_child(_scene)
	_scene.show_track(track_id)


func _drop_scene() -> void:
	if _scene != null:
		_scene.queue_free()
		_scene = null


## The badge stands in the middle of the top border: a cup on a dark plate for the podium, the place in
## words below it, nothing before the first race.
func _draw_badge() -> void:
	if _place == 0:
		return
	if _place <= 3:
		var back := StyleBoxFlat.new()
		back.bg_color = UITheme.PANEL
		UITheme.cut(back, 16)
		_badge.draw_style_box(back, Rect2(-CUP * 0.85, -CUP * 0.6, CUP * 1.7, CUP * 0.9))
		Trophy.paint(_badge, Vector2(0, CUP * 0.1), CUP, _place, _gem, Time.get_ticks_msec() / 1000.0)
		return
	var text := Celebration.ordinal(_place)
	var plate := StyleBoxFlat.new()
	plate.bg_color = UITheme.PANEL
	plate.border_color = UITheme.INK
	plate.set_border_width_all(3)
	UITheme.cut(plate, 16)
	var wide := UITheme.FONT_TITLE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x + 56.0
	_badge.draw_style_box(plate, Rect2(-wide * 0.5, -32, wide, 64))
	_badge.draw_string(UITheme.FONT_TITLE, Vector2(-wide * 0.5, 15), text, HORIZONTAL_ALIGNMENT_CENTER, wide, 40, UITheme.INK)
	if _gem != Trophy.NO_GEM:
		Trophy.Amethyst.paint(_badge, Vector2(wide * 0.5 + 8.0, 0), 26.0, _gem, Time.get_ticks_msec() / 1000.0)
