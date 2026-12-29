extends Control
## The scene behind the track cards: a drive round whichever track is selected, changing to the
## next one with a short cross-fade. Two theatres take turns; both are kept while the page is up.

const TrackTheatre := preload("res://scripts/ui/widgets/track_theatre.gd")
const TrackViews := preload("res://scripts/ui/widgets/track_views.gd")
const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const FADE := 0.1
const DWELL := 0.35 ## s a track must stay wanted before its scene starts

var _want := ""
var _ahead: Array = [] ## the tracks on offer: the nearest to the wanted one are loaded in waiting
var _now: TrackTheatre ## on screen
var _next: TrackTheatre ## loading or fading in
var _spare: TrackTheatre
var _rig := ShotRig.new()
var _off := false ## this has switched the menu's own 3D off
var _held := 0.0 ## s the wanted track has been the same


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	offset_left = -48.0 # the menu layer drifts a few pixels
	offset_top = -48.0
	offset_right = 48.0
	offset_bottom = 48.0
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## "" keeps whatever is showing.
func show_track(id: String) -> void:
	if id == "" or id == _want:
		return
	_want = id
	_held = 0.0
	_ask()


## Another camera on the same track.
func next_shot() -> void:
	_rig.next()


## The tracks the player may move to next.
func prefetch(ids: Array) -> void:
	if ids == _ahead:
		return
	_ahead = ids.duplicate()
	_ask()


func _ask() -> void:
	TrackViews.want(nearest(_want, _ahead))


## `id` and then the others of the list, the nearest to it first.
static func nearest(id: String, list: Array) -> Array:
	var at := list.find(id)
	var rest := range(list.size()).filter(func(i: int) -> bool: return i != at)
	rest.sort_custom(func(a: int, b: int) -> bool: return absi(a - at) < absi(b - at))
	return [id] + rest.map(func(i: int) -> String: return list[i])


## Back to the menu's car scene.
func clear() -> void:
	_want = ""
	for t: TrackTheatre in [_now, _next, _spare]:
		if t != null:
			remove_child(t)
			t.queue_free()
	_now = null
	_next = null
	_spare = null
	_switch(false)


## The track whose scene is fully on screen ("" while none is).
func showing() -> String:
	return _now.track_id() if _now != null else ""


func _switch(off: bool) -> void:
	if off != _off:
		_off = off
		get_viewport().disable_3d = off


func _exit_tree() -> void:
	_switch(false)


func _theatre() -> TrackTheatre:
	var t := _spare
	_spare = null
	if t == null:
		t = TrackTheatre.new()
		t.rig = _rig
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(t)
	move_child(t, -1)
	t.modulate.a = 0.001 # drawn, not yet seen
	t.visible = true
	return t


func _process(delta: float) -> void:
	var d := delta / maxf(Engine.time_scale, 0.001)
	TrackViews.pump()
	_rig.advance(d)
	var shown := _now.track_id() if _now != null else ""
	_held += d
	if _want != "" and _held >= DWELL and TrackViews.ready(_want):
		if _next == null and _want != shown:
			if _now != null:
				_rig.next()
			_next = _theatre()
			_next.show_track(_want)
		elif _next != null and _next.track_id() != _want:
			_next.show_track(_want) # the selection moved on during the fade
	if _next != null and _next.live():
		_next.modulate.a = move_toward(_next.modulate.a, 1.0, d / FADE)
		if _next.modulate.a >= 1.0:
			if _now != null:
				_now.visible = false
				_spare = _now
			_now = _next
			_next = null
	# the two take turns through the fade: never two full screen pictures in one frame
	var both := _now != null and _next != null and _next.live()
	if _now != null:
		_now.easy = both
		_now.turn = 0
	if _next != null:
		_next.easy = both
		_next.turn = 1
	# the menu's 3D is not drawn while a track covers all of it
	var page := get_parent() as CanvasItem
	_switch(_now != null and is_visible_in_tree() and page.modulate.a >= 0.999)
