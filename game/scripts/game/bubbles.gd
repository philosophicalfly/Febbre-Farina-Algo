class_name Bubbles
extends Node
## What the rivals shout, as in the 90s racers: one at a time, over the car that says it, when it
## goes past you, when you go past it, when you touch and off the line. BubbleView draws them.

const LINES := {
	"start": ["EAT MY DUST!", "HERE WE GO!", "SEE YOU AT THE FLAG!", "FULL GAS!", "TRY AND KEEP UP!"],
	"passing": ["TOO SLOW!", "BYE BYE, SNAIL!", "MOVE IT, GRANDPA!", "SEE YA!", "MY ROAD!", "THAT'S IT?",
			"SMELL THE BURNT RUBBER!", "OUTTA MY WAY!"],
	"passed": ["HEY!!", "LUCKY SHOT!", "NOT SO FAST!", "I'LL BE BACK!", "OH COME ON!", "YOU'RE DEAD MEAT!",
			"ENJOY IT WHILE IT LASTS!"],
	"bump": ["WATCH IT!", "MY PAINT!!", "BACK OFF!", "YOU WANT TROUBLE?", "LEARN TO DRIVE!"],
	"own_start": ["LET'S DO THIS!", "TODAY IS MY DAY!", "HOLD ON TIGHT!"],
	"own_passing": ["EXCUSE ME!", "COMING THROUGH!", "TOO EASY!", "NEXT!", "WAVE GOODBYE!"],
	"own_passed": ["HEY, THAT'S MINE!", "NOT FOR LONG!", "OK, NOW I'M ANGRY!"],
	"own_bump": ["OOPS!", "MY BABY!", "SORRY, NOT SORRY!"],
}
## How often your own car has something to say when it could.
const OWN_SAYS := 0.35
const SHOW := 2.64 ## seconds a bubble stays up
const REST := 2.5 ## quiet after one, before the next
const AGAIN := 12.0 ## before the same car speaks again
const NEAR := 14.0 ## only cars about this close to you have something to say

var speaker: Node3D
var text := ""
var age := 0.0
var said := 0 ## counts the lines, so a view can tell a new balloon from the one it is showing

var race: RaceField
var _left := 0.0
var _quiet := 0.0
var _clock := 0.0
var _spoke: Dictionary = {} ## car -> when
var _gap: Dictionary = {} ## [rival, human] -> metres it is ahead
var _last: Dictionary = {} ## kind -> the line said last
var _started := false


func say(car: Node3D, kind: String) -> void:
	if _left > 0.0 or _quiet > 0.0 or _clock - float(_spoke.get(car, -100.0)) < AGAIN:
		return
	var pool: Array = (LINES[kind] as Array).filter(func(l: String) -> bool: return l != _last.get(kind, ""))
	speaker = car
	said += 1
	text = pool.pick_random()
	_last[kind] = text
	_spoke[car] = _clock
	_left = SHOW
	age = 0.0


func _process(delta: float) -> void:
	if _left > 0.0:
		_left -= delta
		age += delta
		if _left <= 0.0 or not is_instance_valid(speaker):
			speaker = null
			_left = 0.0
			_quiet = REST
		return
	_quiet = maxf(_quiet - delta, 0.0)


func _physics_process(delta: float) -> void:
	if race == null or not is_instance_valid(race) or Game.state != Game.State.RACING:
		return
	_clock += delta
	if not _started and _clock > 1.5:
		_started = true
		var near: Array = race.entrants.filter(func(e: RaceField.Entrant) -> bool:
			return not e.car in race.humans and e.dist > _dist(race.humans[0]) and e.dist - _dist(race.humans[0]) < 40.0)
		if randf() < OWN_SAYS:
			say(race.humans[0], "own_start")
		elif not near.is_empty():
			say(near.pick_random().car, "start")
	for h: Car in race.humans:
		var mine := _dist(h)
		var lat := _lat(h)
		for e: RaceField.Entrant in race.entrants:
			if e.car in race.humans or e.finished or not is_instance_valid(e.car):
				continue
			var gap := e.dist - mine
			var key := [e.car, h]
			var was: float = _gap.get(key, gap)
			_gap[key] = gap
			if _clock < 4.0 or absf(gap) > NEAR:
				continue
			if was <= 3.0 and gap > 3.0:
				_talk(e.car, h, "passing", "own_passed")
			elif was >= -1.0 and gap < -1.0:
				# it has to be still in the picture to be seen saying it: just before it drops behind
				_talk(e.car, h, "passed", "own_passing")
			elif absf(gap) < 4.5 and absf(_lat(e.car) - lat) < 2.3:
				_talk(e.car, h, "bump", "own_bump")


## Something happened between a rival and you: usually they say it, sometimes you do.
func _talk(rival: Car, me: Car, theirs: String, mine: String) -> void:
	if _left > 0.0 or _quiet > 0.0:
		return
	if randf() < OWN_SAYS:
		say(me, mine)
	else:
		say(rival, theirs)


func _dist(car: Car) -> float:
	for e: RaceField.Entrant in race.entrants:
		if e.car == car:
			return e.dist
	return 0.0


func _lat(car: Car) -> float:
	var d := car.get_node_or_null(^"ArcadeDriver") as ArcadeDriver
	return d._lat if d != null else 0.0
