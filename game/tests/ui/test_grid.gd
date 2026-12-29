extends RefCounted
## Who races and who starts where: one set of rivals for a championship and for the World Tour, and the
## last race's finish turned round for the next grid.

const UIApi := preload("res://scripts/ui/ui_api.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const STATE: Array[String] = ["map_id", "mode", "championship_active", "world_race", "championship", "world_tour", "players", "state", "ai_drove"]

var _was := {}


func _begin(game: Node, count: int, tour: bool) -> void:
	for key in STATE:
		_was[key] = game.get(key)
	game.championship = game.NEW_CUP.duplicate(true)
	game.world_tour = WorldTour.new()
	game.championship_active = not tour
	game.world_race = tour
	game.players = count
	game.map_id = "wt_br_1"
	game.mode = game.MODE_RACE


func _end(game: Node) -> void:
	for key: String in _was:
		game.set(key, _was[key])


static func _rows(names: Array) -> Array:
	return names.map(func(n: String) -> Dictionary: return {"name": n, "finished": true, "human": false, "purple": false})


func test_first_grid(t) -> void:
	var game: Node = UIApi.game()
	for count in range(1, 5):
		_begin(game, count, false)
		var rivals: Array = game.rival_field()
		var place := 0.0
		for i in 40:
			var order: Array = game.starting_order(rivals)
			t.ok(order.size() == 16 and order.slice(16 - count).all(func(n: String) -> bool: return n in game.player_names(count)), "%d players at the back" % count)
			place += order.find(rivals[0]["name"]) - order.find(rivals[-1]["name"])
		t.ok(place / 40.0 > 8.0, "the best rival starts far behind the slowest: %.1f places" % (place / 40.0))
		_end(game)


func test_next_grid_is_the_finish_turned_round(t) -> void:
	var game: Node = UIApi.game()
	for tour: bool in [false, true]:
		for count in range(1, 5):
			_begin(game, count, tour)
			var finish: Array = game.starting_order(game.rival_field())
			finish.shuffle()
			game._keep_order(_rows(finish))
			var want := finish.duplicate()
			want.reverse()
			t.ok(game.starting_order(game.rival_field()) == want, "%d players, tour %s" % [count, tour])
			_end(game)


func test_other_players_next_time(t) -> void:
	var game: Node = UIApi.game()
	_begin(game, 1, true)
	var finish: Array = game.starting_order(game.rival_field())
	finish.erase("You")
	finish.push_front("You")
	game._keep_order(_rows(finish))
	game.players = 2
	var order: Array = game.starting_order(game.rival_field())
	t.ok(order.size() == 16 and order[15] == "Player 1", "the winner of the race alone starts last with a friend")
	t.ok("Player 2" in order, "and the friend starts too")
	_end(game)


func test_quick_race_has_no_last_one(t) -> void:
	var game: Node = UIApi.game()
	_begin(game, 1, true)
	game._keep_order(_rows(["You"]))
	game.world_race = false
	t.ok(game.starting_order(game.rival_field())[15] == "You", "the player starts last")
	_end(game)


func test_rivals_stay(t) -> void:
	var game: Node = UIApi.game()
	for tour: bool in [false, true]:
		_begin(game, 1, tour)
		var who := func() -> Array: return game.rival_field().map(func(r: Dictionary) -> Array: return [r["name"], r["team"], r["car"]])
		var first: Array = who.call()
		t.ok(first == who.call(), "names, teams and cars are the same in the next race")
		if tour:
			var back := WorldTour.new()
			back.from_dict(game.world_tour.to_dict())
			game.world_tour = back
			t.ok(first == who.call(), "and after the game is started again")
			game.world_tour.from_dict({"roster": "?", "last": 3})
			t.ok(game.rival_field().size() == 15 and game.starting_order(game.rival_field()).size() == 16, "a broken save starts anew")
		_end(game)


func test_order_of_a_race(t) -> void:
	var game: Node = UIApi.game()
	_begin(game, 1, true)
	var rows := _rows(game.starting_order(game.rival_field()))
	game.notify_race_classification(rows)
	t.ok(game.world_tour.last.size() == 16 and game.world_tour.last[0] == rows[0]["name"], "kept when the race is run")
	_end(game)
