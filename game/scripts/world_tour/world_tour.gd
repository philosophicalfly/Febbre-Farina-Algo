extends RefCounted
## The World Tour's rules and progress (docs/world_tour/ENGINE.md §4). No engine state.

const GLOBE_PATH := "res://assets/world/globe.json"
const START := "br"
const RACES := 3
const MEDALS: Array[String] = ["gold", "silver", "bronze"] # by place

var countries: Array = [] ## {code, name, lat, lon}
var best: Dictionary = {} ## race id -> best finishing place
var gems: Dictionary = {} ## race id -> the cut of the amethyst won there (all three sectors purple)
var played: Array = [] ## race ids ever started, in the order first started: Quick Play offers them
var open: Array = [START] ## country codes, in the order opened
var complete: Array = []
var roster: Array = [] ## the fifteen rivals, the same in every race (Game.roster)
var last: Array = [] ## the finishing order of the last race
var all_open := false ## the setting; `open` keeps what was earned


func _init(list: Array = []) -> void:
	countries = list


static func load_countries() -> Array:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(GLOBE_PATH))
	return data["countries"] if data is Dictionary else []


func race_ids(code: String) -> Array[String]:
	var ids: Array[String] = []
	for k in RACES:
		ids.append("wt_%s_%d" % [code, k + 1])
	return ids


static func country_of(race_id: String) -> String:
	return race_id.get_slice("_", 1)


func is_open(code: String) -> bool:
	return all_open or code in open


func medal(id: String) -> String:
	var place: int = best.get(id, 0)
	return MEDALS[place - 1] if place >= 1 and place <= MEDALS.size() else ""


func all_gold(code: String) -> bool:
	return race_ids(code).all(func(id: String) -> bool: return medal(id) == "gold")


## "locked", "open", or once all three races of a complete country were finished the worst medal it holds.
func trophy(code: String) -> String:
	if not is_open(code):
		return "locked"
	if not code in complete or not best.has_all(race_ids(code)):
		return "open"
	var worst := 0
	for id in race_ids(code):
		worst = maxi(worst, MEDALS.find(medal(id)))
	return MEDALS[worst]


## The cut of the amethyst in a country's trophy, once all three races have theirs; -1 before that.
func country_gem(code: String) -> int:
	var cuts: Array = race_ids(code).map(func(id: String) -> int: return gems.get(id, -1))
	return -1 if -1 in cuts else cuts.max()


## A race of the tour was started.
func play(id: String) -> void:
	if not id in played:
		played.append(id)


## Takes a finishing place (0: not finished) and returns the countries it opened.
func record(id: String, place: int) -> Array:
	play(id)
	if place > 0 and place < int(best.get(id, place + 1)):
		best[id] = place
	var opened: Array = []
	var i := 0
	while i < open.size(): # `open` may grow: a country can already qualify when it opens
		var code: String = open[i]
		if not code in complete and _qualifies(code):
			complete.append(code)
			var next := _nearest_locked(code)
			if next != "":
				open.append(next)
				opened.append(next)
		i += 1
	return opened


## Every race raced, each with a random medal: all countries end open and complete (developer option).
func complete_all() -> void:
	var i := 0
	while i < open.size(): # grows as each country is completed
		for id in race_ids(open[i]):
			record(id, randi_range(1, MEDALS.size()))
		i += 1


## The country the next completion would open ("" when all are).
func next_to_open() -> String:
	return _nearest_locked(complete[-1] if not complete.is_empty() else START)


func to_dict() -> Dictionary:
	return {"best": best, "gems": gems, "open": open, "complete": complete, "played": played, "roster": roster, "last": last}


func from_dict(data: Dictionary) -> void:
	for key: String in to_dict():
		var empty: Variant = {} if get(key) is Dictionary else []
		var saved: Variant = data.get(key)
		set(key, saved.duplicate() if typeof(saved) == typeof(empty) else empty)
	for id: String in best: # saves from before the list kept only the results
		play(id)
	if not START in open:
		open.push_front(START)


func _qualifies(code: String) -> bool:
	var wins := 0
	var podiums := 0
	for id in race_ids(code):
		wins += int(medal(id) == "gold")
		podiums += int(medal(id) != "")
	return wins >= 2 or podiums == RACES


func _nearest_locked(from: String) -> String:
	var here := Vector3.ZERO
	for c: Dictionary in countries:
		if c["code"] == from:
			here = direction(c)
	var nearest := ""
	var angle := INF
	for c: Dictionary in countries:
		if not c["code"] in open and here.angle_to(direction(c)) < angle:
			angle = here.angle_to(direction(c))
			nearest = c["code"]
	return nearest


## The point of the unit globe at a latitude and longitude; longitude 0 faces +Z.
static func point(lat: float, lon: float) -> Vector3:
	var a := deg_to_rad(lat)
	var o := deg_to_rad(lon)
	return Vector3(cos(a) * sin(o), sin(a), cos(a) * cos(o))


static func direction(c: Dictionary) -> Vector3:
	return point(float(c["lat"]), float(c["lon"]))
