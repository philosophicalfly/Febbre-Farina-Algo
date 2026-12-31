extends "res://scripts/ui/screens/online/step.gd"
## The order of the race, and beside it the points of a championship.

const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const TOP := 300.0
const TALL := 676.0

var _lists := Control.new()
var _go: Button ## the host need not wait for the time to run out


func _build() -> void:
	_title.text = "Results"
	back.visible = false
	_lists.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_lists)
	_note.position.y = 1000
	_go = button("Continue  ›", Rect2(710, 992, 500, 64), func() -> void: session.start(), &"PrimaryButton")
	_go.press_sound = &"start"
	link([_go])


func focus() -> void:
	if _go.visible:
		_go.grab_focus()


func refresh() -> void:
	for old in _lists.get_children():
		old.queue_free()
	var room: Dictionary = session.room()
	var table: Array = room.get("table", [])
	var cup := not table.is_empty()
	_show_race(Rect2(EDGE if cup else 460.0, TOP, 1000, TALL))
	if cup:
		_show_table(table, Rect2(1090, TOP, 770, TALL), room["round"])
	_go.visible = session.hosting()
	tell("" if _go.visible else "BACK TO THE WAITING ROOM IN A MOMENT")


func _show_race(area: Rect2) -> void:
	var game := UIApi.game()
	var rows: Array = session.results
	var mine := rows.find_custom(func(row: Dictionary) -> bool: return row["slot"] == session.race.slot)
	if mine >= 0:
		var gem := Amethyst.random() if rows[mine]["flags"] & P.RESULT_PURPLE else Trophy.NO_GEM
		var cup := Control.new()
		cup.position = Vector2(area.get_center().x, area.position.y - 20.0)
		cup.draw.connect(func() -> void: Trophy.paint(cup, Vector2.ZERO, 150.0, mine + 1, gem))
		_lists.add_child(cup)
	var lines: Array = []
	for row: Dictionary in rows:
		var home: bool = row["flags"] & P.RESULT_HOME
		var ink := Amethyst.LIT if row["flags"] & P.RESULT_PURPLE else UITheme.RED if row["slot"] == session.race.slot else UITheme.INK
		lines.append([session.grid["rows"][row["slot"]]["name"], game.format_time(row["time_ms"] / 1000.0) if home else "did not finish", ink])
	_list(area, lines)


func _show_table(table: Array, area: Rect2, raced: int) -> void:
	label("AFTER RACE %d OF %d" % [raced, P.CUP_RACES], UITheme.HEAD, UITheme.INK, Rect2(area.position - Vector2(0, 60), Vector2(area.size.x, 48)), _lists,
			UITheme.FONT_TITLE, true)
	_list(area, table.map(func(row: Dictionary) -> Array:
		return [row["name"], "%d pts" % row["points"], UITheme.RED if row["id"] == session.client.player_id else UITheme.INK]))


## Numbered lines of [name, figure, colour] on a plate.
func _list(area: Rect2, lines: Array) -> void:
	var tall := minf((area.size.y - 32.0) / maxi(lines.size(), 1), 64.0)
	var px := UITheme.HEAD if tall >= 50.0 else UITheme.LEAD
	var on := plate(Rect2(area.position, Vector2(area.size.x, tall * lines.size() + 32.0)), _lists)
	for i in lines.size():
		var y := 16.0 + i * tall
		label(str(i + 1), px, lines[i][2], Rect2(30, y, 60, tall), on)
		label(lines[i][0], px, lines[i][2], Rect2(100, y, area.size.x - 380, tall), on)
		label(lines[i][1], px, lines[i][2], Rect2(area.size.x - 290, y, 260, tall), on, UITheme.FONT_UI).horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
