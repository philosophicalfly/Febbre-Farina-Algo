extends RefCounted
## World Tour rules: what completes a country, which opens next, medals, save.

const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const Globe := preload("res://scripts/ui/widgets/globe.gd")

# a line of countries along the equator: br, then near, mid, far
const LINE := [{"code": "br", "lat": 0.0, "lon": 0.0}, {"code": "far", "lat": 0.0, "lon": 90.0},
		{"code": "near", "lat": 0.0, "lon": 10.0}, {"code": "mid", "lat": 0.0, "lon": 30.0}]
const ORDER := ["br", "bo", "ar", "aq", "na", "eg", "jo", "tr", "me", "it", "ma", "is", "no", "kg", "cn", "vn",
		"jp", "au", "nz", "mx", "us"]


func _win(w: RefCounted, code: String, places: Array) -> Array:
	var opened: Array = []
	for k in places.size():
		opened.append_array(w.record("wt_%s_%d" % [code, k + 1], places[k]))
	return opened


func test_complete_all(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	w.complete_all()
	t.ok(w.open.size() == LINE.size() and w.complete.size() == LINE.size(), "every country is open and complete")
	t.ok(LINE.all(func(c: Dictionary) -> bool:
		return w.race_ids(c["code"]).all(func(id: String) -> bool: return w.medal(id) != "")), "every race has a medal")
	w.from_dict({})
	t.ok(w.open == ["br"] and w.complete.is_empty() and w.best.is_empty(), "an empty save is a new tour")


func test_start(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	t.ok(w.is_open("br") and not w.is_open("near"), "only Brazil is open at the start")
	t.ok(w.trophy("br") == "open" and w.trophy("near") == "locked", "trophies start blue and gray")
	t.ok(w.medal("wt_br_1") == "", "no medal before a race")
	t.ok(w.next_to_open() == "near", "the nearest country is next")


func test_two_wins(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	t.ok(_win(w, "br", [1]) == [], "one win opens nothing")
	t.ok(w.record("wt_br_2", 1) == ["near"], "two wins open the nearest country")
	t.ok(w.trophy("br") == "open", "but it stays blue with a race to go")
	w.record("wt_br_3", 0)
	t.ok(w.trophy("br") == "open", "also when that race was started and not finished")
	w.record("wt_br_3", 5)
	t.ok(w.trophy("br") == "gold", "all three finished: two golds make it gold")


func test_three_podiums(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	t.ok(_win(w, "br", [3, 2]) == [], "two podiums are not enough")
	t.ok(w.record("wt_br_3", 3) == ["near"], "three top-3 places open the next")
	t.ok(w.trophy("br") == "bronze", "the trophy is the worst medal")


func test_not_enough(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	t.ok(_win(w, "br", [1, 4, 8]) == [], "one win and two places off the podium open nothing")
	t.ok(w.trophy("br") == "open", "an incomplete country stays blue")


func test_best_result_is_kept(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	w.record("wt_br_1", 2)
	w.record("wt_br_1", 7)
	w.record("wt_br_1", 0)
	t.ok(w.medal("wt_br_1") == "silver", "a worse result or a retirement changes nothing")
	w.record("wt_br_1", 1)
	t.ok(w.medal("wt_br_1") == "gold", "a better one replaces it")


func test_opens_once(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	_win(w, "br", [1, 1])
	t.ok(_win(w, "br", [1, 1, 1]) == [], "improving a complete country opens nothing")
	t.ok(w.all_gold("br"), "all three golds are seen")
	t.ok(_win(w, "near", [1, 1]) == ["mid"], "the next one opens from the country just completed")


func test_open_all(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	w.all_open = true
	t.ok(w.is_open("far") and w.trophy("far") == "open", "the setting opens everything")
	t.ok(_win(w, "mid", [1, 1]) == [], "a locked country raced meanwhile opens nothing yet")
	w.all_open = false
	t.ok(not w.is_open("mid"), "turning it off locks them again")
	t.ok(_win(w, "br", [1, 1]) == ["near"], "earned progress is as before")
	t.ok(_win(w, "near", [1, 1]) == ["mid", "far"], "an already qualified country counts when it opens")


func test_save(t: SceneTree) -> void:
	var w := WorldTour.new(LINE)
	_win(w, "br", [1, 1])
	var back := WorldTour.new(LINE)
	back.from_dict(w.to_dict())
	t.ok(back.is_open("near") and back.medal("wt_br_2") == "gold", "progress survives the save")
	t.ok(back.record("wt_br_3", 1) == [], "and Brazil does not open a second country")
	var broken := WorldTour.new(LINE)
	broken.from_dict({"open": 5, "best": "x", "complete": null})
	t.ok(broken.is_open("br") and not broken.is_open("near"), "a damaged save falls back to the start")


func test_every_country_is_reachable(t: SceneTree) -> void:
	var countries: Array = WorldTour.load_countries()
	var seen: Array = ["br"]
	var i := 0
	while i < seen.size():
		for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			var next: String = Globe.neighbour(countries, seen[i], way)
			if not next in seen:
				seen.append(next)
		i += 1
	t.ok(seen.size() == countries.size(), "the arrows reach %d of %d countries" % [seen.size(), countries.size()])
	t.ok(Globe.neighbour(countries, "br", Vector2.DOWN) in ["ar", "bo"], "down from Brazil is a southern neighbour")
	t.ok(Globe.neighbour(countries, "br", Vector2.RIGHT) in ["na", "ma", "eg"], "right from Brazil crosses to Africa")


func test_real_world(t: SceneTree) -> void:
	var countries: Array = WorldTour.load_countries()
	t.ok(countries.size() == 21, "21 countries on the globe")
	var w := WorldTour.new(countries)
	var order: Array = ["br"]
	while order.size() < countries.size():
		var opened := _win(w, order[-1], [1, 1])
		if opened.size() != 1:
			break
		order.append(opened[0])
	t.ok(order == ORDER, "the unlock order of the plan, got %s" % [order])
	for c: Dictionary in countries:
		for id: String in w.race_ids(c["code"]):
			t.ok(FileAccess.file_exists("res://assets/world/tracks/%s.json" % id), "track %s is built" % id)


func test_played_tracks(t: SceneTree) -> void:
	var tour := WorldTour.new(WorldTour.load_countries())
	tour.record("wt_br_1", 0)
	tour.play("wt_br_1")
	t.ok(tour.played == ["wt_br_1"] and tour.best.is_empty(), "raced without a finish")
	var kept := WorldTour.new()
	kept.from_dict({"best": {"wt_br_2": 2}})
	t.ok(kept.played == ["wt_br_2"], "an older save: what has a result was raced")
	kept.from_dict({})
	t.ok(kept.played.is_empty(), "a new save")
