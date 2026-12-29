extends Control
## The shared board of the diagonal split: the track's name, a line for each player and the whole
## field in running order with times and gaps. Redrawn a few times a second (queue_redraw()).

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const SplitLayout := preload("res://scripts/game/split_layout.gd")

var _race: Object
var _cars: Array = []
var _title := ""


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## `cars`: the two players' cars; `title`: the track's name.
func setup(race: Object, cars: Array, title: String) -> void:
	_race = race
	_cars = cars
	_title = title.to_upper()
	queue_redraw()


## `align`: 0 from `at`, 0.5 centred on it, 1 ending at it.
func _text(at: Vector2, text: String, size_px: int, color: Color = UITheme.INK, align: float = 0.0) -> void:
	var f: Font = UITheme.FONT_TITLE
	if align > 0.0:
		at.x -= f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x * align
	draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, color)


func _draw() -> void:
	var areas := SplitLayout.info_areas(maxi(_cars.size(), 2))
	draw_set_transform_matrix(SplitLayout.info_transform(Rect2(Vector2.ZERO, size)))
	var title: Rect2 = areas["title"]
	_text(Vector2(title.get_center().x, title.position.y + 36.0), _title, UITheme.HEAD, UITheme.INK, 0.5)
	if _race == null or not is_instance_valid(_race):
		return
	var order: Array = _race.order
	if order.is_empty():
		return
	var col: Dictionary = areas["columns"]
	var lines: Array = areas["players"]
	var rows: Array = areas["rows"]
	for k in mini(order.size(), rows.size()):
		var e: Object = order[k]
		var who := _cars.find(e.car) if is_instance_valid(e.car) else -1
		var r: Rect2 = rows[k]
		var y := r.position.y + 20.0
		var ink := UITheme.INK
		if who >= 0:
			draw_rect(Rect2(r.position.x, r.position.y + 1.0, r.size.x, r.size.y - 2.0), Color(UITheme.PLAYERS[who], 0.85))
			ink = Color.BLACK if who == 1 else Color.WHITE
		_text(Vector2(r.position.x + 30.0, y), str(k + 1), UITheme.BODY, ink, 1.0)
		_text(Vector2(r.position.x + 40.0, y), str(e.info.get("name", "")), UITheme.BODY, ink)
		_text(Vector2(r.end.x - 8.0, y), _gap_text(order[0], e), UITheme.BODY, ink, 1.0)
	for e: Object in order:
		var who := _cars.find(e.car) if is_instance_valid(e.car) else -1
		if who < 0 or who >= lines.size():
			continue
		var line: Rect2 = lines[who]
		var y := line.position.y + 24.0
		var x := line.position.x
		draw_rect(Rect2(x, line.position.y + 4.0, 4.0, line.size.y - 8.0), UITheme.PLAYERS[who])
		var best := INF
		for lap_time: float in e.lap_times:
			best = minf(best, lap_time)
		var time: float = e.time if e.finished else float(_race.elapsed)
		_text(Vector2(x + col["name"] + 4.0, y), "PLAYER %d" % (who + 1), 20, UITheme.PLAYERS[who])
		_text(Vector2(x + col["place"], y), "P%d/%d" % [e.position, order.size()], UITheme.BODY)
		_text(Vector2(x + col["lap"], y), ("LAP %d/%d" % [mini(e.laps_done + 1, _race.laps), _race.laps]) if _race.track.closed else ("%d%%" % clampi(int(100.0 * e.dist / _race.track.length), 0, 100)), UITheme.BODY)
		_text(Vector2(x + col["time"], y), "TIME %s" % _clock(time), UITheme.BODY)
		_text(Vector2(x + col["best"], y), "BEST %s" % _clock(best), UITheme.BODY)


static func _clock(t: float) -> String:
	if is_inf(t) or is_nan(t):
		return "--"
	var total := int(round(t * 100.0))
	return "%d:%02d.%02d" % [total / 6000, (total / 100) % 60, total % 100]


## The leader's race time; everyone else's gap to the leader.
func _gap_text(leader: Object, e: Object) -> String:
	if e == leader:
		return _clock(e.time if e.finished else float(_race.elapsed))
	var g: float = _race.gap(leader, e)
	return "--" if is_nan(g) else "+%.2f" % g
