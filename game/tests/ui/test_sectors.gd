extends RefCounted
## The sector strip over the laps, and the amethyst for purple in every sector.

const SectorStrip := preload("res://scripts/ui/widgets/sector_strip.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")


func _colours(row: Array) -> Array:
	return row.map(func(cell: Array) -> Color: return cell[1])


func test_first_lap_is_one_row_of_cards(t) -> void:
	t.ok(SectorStrip.view([], [], 5.0, false, [INF, INF, INF], [INF, INF, INF])["laps"].is_empty(), "nothing before the first sector")
	var v := SectorStrip.view([], [30.0], 30.0, false, [30.0, INF, INF], [30.0, INF, INF])
	t.ok(v["laps"].size() == 1 and v["laps"][0][0][1] == SectorStrip.PURPLE, "the first sector is up, in purple")
	t.ok(is_nan(v["laps"][0][1][0]), "the next one is empty")
	t.ok(SectorStrip.height(v) == SectorStrip.CELL.y, "and no band under it")


func test_finished_lap_stays_then_becomes_a_band(t) -> void:
	var lap := [30.0, 31.0, 32.0]
	var v := SectorStrip.view([lap], [], 7.9, false, lap, lap)
	t.ok(v["laps"].size() == 1 and v["laps"][0][2][0] == 32.0, "for eight seconds the finished lap stays")
	v = SectorStrip.view([lap], [], 8.0 + SectorStrip.TURN * 0.5, false, lap, lap)
	t.ok(v["laps"].size() == 2 and absf(v["turn"] - 0.5) < 0.01, "then it is on its way")
	t.ok(is_nan(v["laps"][1][0][0]), "with the new lap's cards empty on top")
	v = SectorStrip.view([lap], [29.0], 40.0, false, [29.0, 31.0, 32.0], [29.0, 31.0, 32.0])
	t.ok(v["turn"] == 1.0 and v["laps"][1][0][1] == SectorStrip.PURPLE, "the new lap fills in")
	t.ok(v["laps"][0][0][1] == SectorStrip.YELLOW, "and the band of the slower lap turns yellow")
	t.ok(SectorStrip.view([lap], [], 60.0, true, lap, lap)["laps"].size() == 1, "after the flag no empty lap opens")


func test_bands_follow_the_others(t) -> void:
	var lap := [30.0, 31.0, 32.0]
	var before := SectorStrip.view([lap], [], 20.0, false, lap, lap)
	t.ok(_colours(before["laps"][0]) == [SectorStrip.PURPLE, SectorStrip.PURPLE, SectorStrip.PURPLE], "a band of three purples")
	var after := SectorStrip.view([lap], [], 21.0, false, lap, [30.0, 30.5, 32.0])
	t.ok(_colours(after["laps"][0]) == [SectorStrip.PURPLE, SectorStrip.GREEN, SectorStrip.PURPLE], "a rival's better sector turns it green")


func test_every_lap_is_there_and_it_stays_small(t) -> void:
	var laps: Array = [[33.0, 33.0, 33.0], [32.0, 32.0, 32.0], [31.0, 31.0, 31.0]]
	var v := SectorStrip.view(laps, [30.0], 30.0, false, [30.0, 31.0, 31.0], [30.0, 31.0, 31.0])
	t.ok(v["laps"].size() == 4, "three bands and the lap being driven")
	t.ok(SectorStrip.height(v) < SectorStrip.CELL.y * 2.0, "less than two rows high")


func test_cuts(t) -> void:
	for cut: int in Amethyst.Cut.values():
		var shape := Amethyst.outline(cut)
		t.ok(shape.size() >= 6 and not Geometry2D.triangulate_polygon(shape).is_empty(), "cut %d is a shape that can be drawn" % cut)
	var seen := {}
	for i in 200:
		seen[Amethyst.random()] = true
	t.ok(seen.size() == Amethyst.Cut.size(), "every cut turns up")


func test_country_amethyst(t) -> void:
	var w := WorldTour.new([{"code": "br", "lat": 0.0, "lon": 0.0}])
	t.ok(w.country_gem("br") == -1, "none at the start")
	w.gems["wt_br_1"] = 0
	w.gems["wt_br_2"] = 4
	t.ok(w.country_gem("br") == -1, "two of three are not enough")
	w.gems["wt_br_3"] = 2
	t.ok(w.country_gem("br") >= 0, "all three set one into the country's trophy")
	var back := WorldTour.new([])
	back.from_dict(w.to_dict())
	t.ok(back.gems == w.gems, "they survive the save")
	back.from_dict({"gems": "x"})
	t.ok(back.gems.is_empty(), "a damaged save holds none")


func test_game_awards_it_once_everyone_is_home(t) -> void:
	var game := UIApi.game()
	var was: Array = [game.world_race, game.map_id, game.world_tour.gems, game.ai_drove]
	game.world_race = true
	game.ai_drove = false
	game.map_id = "wt_br_1"
	game.world_tour.gems = {}
	var you := {"name": "Player 1", "human": true, "purple": 0b111, "finished": true}
	var rival := {"name": "Tony", "human": false, "purple": 0, "finished": false}
	game._take_gem([you, rival])
	t.ok(game.world_tour.gems.is_empty(), "not while a car is still out")
	rival["finished"] = true
	you["purple"] = 0b011
	rival["purple"] = 0b100
	game._take_gem([you, rival])
	t.ok(game.world_tour.gems.is_empty(), "not for a player who lost a sector")
	you["purple"] = 0b001
	var mate := {"name": "Player 2", "human": true, "purple": 0b110, "finished": true}
	rival["purple"] = 0
	game._take_gem([you, rival, mate])
	t.ok(game.world_tour.gems.has("wt_br_1"), "two players win it together")
	t.ok(Amethyst.credit([you, rival, mate]) == "S1 PLAYER 1  ·  S2 PLAYER 2  ·  S3 PLAYER 2", Amethyst.credit([you, rival, mate]))
	mate["purple"] = 0b111
	t.ok(Amethyst.won([mate, rival]) and Amethyst.credit([you, mate]) == "PLAYER 2: PURPLE IN EVERY SECTOR", "or one of them alone")
	game.world_race = was[0]
	game.map_id = was[1]
	game.world_tour.gems = was[2]
	game.ai_drove = was[3]
	game._save()


func test_shoulder_keys(t) -> void:
	for pair: Array in [[KEY_Q, -1], [KEY_E, 1], [KEY_A, 0]]:
		var key := InputEventKey.new()
		key.physical_keycode = pair[0]
		key.pressed = true
		t.ok(UIApi.shoulder(key) == pair[1], "key %d steps %d" % pair)
	if Input.get_connected_joypads().is_empty():
		t.ok(UIApi.shoulder_name(-1) == "Q" and UIApi.shoulder_name(1) == "E", "without a controller the marks say Q and E")
