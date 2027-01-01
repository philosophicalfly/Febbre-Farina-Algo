extends RefCounted
## A championship of a room: five tracks, the same bots in every race, and the points. It ends after the last race.

const P := preload("res://scripts/net/protocol.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Race := preload("res://server/race.gd")

const POINTS: Array[int] = [25, 18, 15, 12, 9, 7, 5, 2] ## as Game.POINTS

var tracks: Array[String] = []
var bots: Array = [] ## as Race.draw_bots: the strongest ones fill the grid
var round_index := 0 ## races run
var _points := {} ## of a player by id, of a bot by -1 - its number


func _init(five: Array[String], dice: RandomNumberGenerator, gems: int) -> void:
	tracks = five
	bots = Race.draw_bots(dice, gems)


func track() -> String:
	return tracks[mini(round_index, tracks.size() - 1)]


func over() -> bool:
	return round_index >= tracks.size()


func score(race: Race) -> void:
	for i in mini(race.results.size(), POINTS.size()):
		var driver: Race.Driver = race.drivers[race.results[i]["slot"]]
		var who := _who(driver.id, driver.bot)
		_points[who] = _points.get(who, 0) + POINTS[i]
	round_index += 1


static func _who(id: int, bot: int) -> int:
	return id if id != 0 else -1 - bot


## The table, best first: everybody in the room, and the bots that fill the grid if there are any.
func table(members: Array, with_bots: bool) -> Array:
	var rows := members.map(func(m: RefCounted) -> Dictionary: return {"id": m.id, "bot": Bots.NONE, "name": m.name})
	for b: Dictionary in bots.slice(0, P.MAX_PLAYERS - members.size() if with_bots else 0):
		rows.append({"id": 0, "bot": b["bot"], "name": b["name"]})
	for i in rows.size():
		rows[i]["points"] = _points.get(_who(rows[i]["id"], rows[i]["bot"]), 0)
		rows[i]["came"] = i
	# players before bots, and those here longest first, when level
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return a["points"] > b["points"] if a["points"] != b["points"] else a["came"] < b["came"])
	return rows
