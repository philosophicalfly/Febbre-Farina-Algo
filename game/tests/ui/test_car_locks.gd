extends RefCounted
## The cars that amethysts open: what may be chosen, what the bots drive, what a reset takes back.

const UIApi := preload("res://scripts/ui/ui_api.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const GaragePanel := preload("res://scripts/ui/screens/garage_panel.gd")


func _with_gems(count: int) -> Node:
	var game := UIApi.game()
	game.set_setting("cars_open_all", false)
	game.world_tour.gems = {}
	for i in count:
		game.world_tour.gems["race_%d" % i] = 0
	return game


## A save from before the tracks were remade keeps its settings and nothing else.
func test_an_old_save_starts_over(t) -> void:
	for old: bool in [true, false]:
		var game: Node = load("res://scripts/autoload/game.gd").new()
		var cfg := ConfigFile.new()
		cfg.set_value("settings", "difficulty", "hard")
		cfg.set_value("records", "wt_it_1", {"best": 61.0})
		cfg.set_value("world_tour", "gems", {"wt_it_1_0": 0})
		cfg.set_value("championship", "round", 2)
		if not old:
			cfg.set_value("save", "format", game.SAVE_FORMAT)
		game._read(cfg)
		t.ok(game.settings["difficulty"] == "hard", "the settings stay")
		t.ok(game.records.is_empty() == old and game.world_tour.gems.is_empty() == old and (game.championship["round"] == 0) == old, "what was won goes: %s" % old)
		game.free()


func test_missing_amethysts(t) -> void:
	var game := _with_gems(4)
	t.ok(game.gems_missing(game.get_car("fido_cupola")) == 0 and game.gems_missing(game.get_car("mascherati_catorode")) == 0, "the older cars and the first two V8s are open")
	t.ok(game.gems_missing(game.get_car("cavallari_256")) == 0 and game.gems_missing(game.get_car("lataura_devil")) == 14, "of the biggest engines only the first is open")
	t.ok(game.gems_missing(game.get_car("mascherati_nordi")) == 0, "three amethysts open the first")
	t.ok(game.gems_missing(game.get_car("tomatti_tiger")) == 2, "two more for the second")
	game.set_setting("cars_open_all", true)
	t.ok(game.gems_missing(game.get_car("cavallari_f04")) == 0, "the setting opens them all")


func test_a_chosen_car_that_locks_is_swapped(t) -> void:
	var game := _with_gems(3)
	game.set_setting("cars_open_all", true)
	game.set_setting("car_id", "cavallari_f04")
	game.set_setting("car2_id", "elfa_zs")
	game.set_setting("cars_open_all", false)
	t.ok(game.get_setting("car_id") == "cavallari_256", "the fastest open car takes its place")
	t.ok(game.get_setting("car2_id") == "elfa_zs", "an open one stays")
	game.set_setting("car_id", "mascherati_nordi")
	game.redo_world_tour(false)
	t.ok(game.world_tour.gems.is_empty() and game.get_setting("car_id") == "cavallari_256", "a new tour locks the cars again")
	game.set_setting("car_id", "fido_cupola")
	game.set_setting("car2_id", "elfa_zs")


func test_bots_are_one_car_ahead(t) -> void:
	for gems: int in [0, 2, 3, 15, 30]:
		var game := _with_gems(gems)
		var allowed := Specs.bot_cars(gems).map(func(i: int) -> String: return Specs.CARS[i][0])
		for race in 20:
			t.ok(game.rival_field().all(func(r: Dictionary) -> bool: return r["car"] in allowed), "%d amethysts: a bot's car is not open to it" % gems)


func test_the_third_amethyst_names_the_car_it_opens(t) -> void:
	var game := _with_gems(1)
	var was: Array = [game.world_race, game.map_id, game.ai_drove]
	game.world_race = true
	game.ai_drove = false
	var rows := [{"name": "You", "human": true, "purple": 0b111, "finished": true}]
	for id: String in ["wt_br_1", "wt_br_2"]:
		game.map_id = id
		game.new_car = {}
		game._take_gem(rows)
		t.ok(game.new_car.get("id", "") == ("mascherati_nordi" if id == "wt_br_2" else ""), "after %s: %s" % [id, game.new_car.get("id", "none")])
	game.world_race = was[0]
	game.map_id = was[1]
	game.ai_drove = was[2]
	game.new_car = {}
	game.redo_world_tour(false)


## A locked car is a black shape without a name; it is neither kept nor raced.
func test_the_garage_shows_but_does_not_give_a_locked_car(t) -> void:
	var game := _with_gems(0)
	game.set_setting("car_id", "mascherati_catorode")
	var garage := GaragePanel.new()
	garage.picking = true
	t.root.add_child(garage)
	garage.enter()
	var gone := [0]
	garage.confirmed.connect(func() -> void: gone[0] += 1)
	garage.car_selector.step(1)
	t.ok(game.CARS[garage.car_selector.selected]["id"] == "mascherati_nordi", "it is in view")
	t.ok(game.get_setting("car_id") == "mascherati_catorode", "and not chosen")
	garage.paint_tabs.step(1)
	t.ok(game.CARS[garage.car_selector.selected]["id"] == "mascherati_nordi", "its colours do not change it")
	t.ok(not garage.paint_tabs.visible and garage.car_info._name.text == "???" and garage.car_info._spec.text == "", "nothing is told of it")
	t.ok(Array(garage.car_info._targets).max() == 0.0, "nor how good it is")
	t.ok(_all_black(garage._room) and garage._room._missing == 3, "only its shape and its price are seen")
	garage._confirm()
	t.ok(gone[0] == 0, "no race with it")
	garage.car_selector.step(-1)
	t.ok(not _all_black(garage._room) and garage._room._missing == 0 and garage.paint_tabs.visible, "an open car is seen")
	garage._confirm()
	t.ok(gone[0] == 1, "one with an open car")
	garage.free()
	t.root.disable_3d = false
	game.set_setting("car_id", "fido_cupola")
	game.set_setting("car_color", 0)
	_with_gems(3)
	game.set_setting("car_id", "mascherati_nordi")
	garage = GaragePanel.new()
	t.root.add_child(garage)
	garage.enter()
	t.ok(not _all_black(garage._room) and garage.car_info._name.text != "???", "its amethysts show it")
	garage.free()
	t.root.disable_3d = false
	game.redo_world_tour(false)
	game.set_setting("car_id", "fido_cupola")


func _all_black(room: Control) -> bool:
	return room.car.get_child(0).find_children("*", "GeometryInstance3D", true, false).all(func(part: GeometryInstance3D) -> bool:
		return not part.visible or part.material_override == room._black)
