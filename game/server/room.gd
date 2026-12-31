extends RefCounted
## One room: its members and their seats (docs/multiplayer/05-server.md). No network in here.

const P := preload("res://scripts/net/protocol.gd")


class Member:
	var id := 0 ## player id, kept across a rejoin
	var peer := 0 ## transport peer, 0 while away
	var token := 0
	var name := ""
	var car := 0
	var colour := 0
	var away_since := 0.0
	var ping := 0
	var state := P.Seat.CHOOSING
	var loaded := 0 ## percent of the next track


var code := ""
var max_players := P.MAX_PLAYERS
var flags := 0
var phase := P.Phase.LOBBY
var host_id := 0
var members: Array[Member] = [] ## in the order they came
var empty_since := -1.0
var touched := 0.0
var track: Dictionary = {} ## the TRACK message of this race, or in the lobby of the next
var race: RefCounted ## server/race.gd while one runs
var cup: RefCounted ## server/cup.gd in a championship
var ready := {} ## player id -> whether they could load the track; those not in it are at it still
var awaited := {} ## player ids: those here at the start, for whom the loading waits
var started_by := "" ## the network of the host who started the race
var raced: Array[String] = [] ## the last tracks this room has had
var phase_until := 0 ## server tick
var changed := false ## the members have not been told yet
var told_at := -1.0


func full() -> bool:
	return members.size() >= max_players


func by_peer(peer: int) -> Member:
	for m in members:
		if m.peer == peer:
			return m
	return null


func by_token(token: int) -> Member:
	for m in members:
		if m.token == token:
			return m
	return null


func connected() -> int:
	return members.filter(func(m: Member) -> bool: return m.peer != 0).size()


## The host is the member who has been here longest among those connected.
func elect_host() -> void:
	var current: Member = null
	for m in members:
		if m.id == host_id:
			current = m
	if current != null and current.peer != 0:
		return
	for m in members:
		if m.peer != 0:
			host_id = m.id
			return


func snapshot_for(who: Member) -> Dictionary:
	var rows: Array = []
	for m in members:
		rows.append({"id": m.id, "name": m.name, "car": m.car, "colour": m.colour,
				"bits": P.BIT_AWAY if m.peer == 0 else 0, "ping": m.ping,
				"state": m.state, "loaded": m.loaded})
	return {"code": code, "max": max_players, "flags": flags, "phase": phase, "host_id": host_id,
			"token": who.token, "members": rows, "track": track.get("id", ""),
			"round": cup.round_index if cup != null else 0,
			"cup": cup.tracks.map(func(id: String) -> Dictionary: return {"id": id}) if cup != null else [],
			"table": cup.table(members, bot_fill()) if cup != null else []}


## How many cars bots fill the grid up to; 0: no bots.
func bot_fill() -> int:
	return max_players if flags & P.FLAG_BOT_FILL else 0


## Nobody is ready any more: another race is coming.
func unready() -> void:
	for m in members:
		m.state = mini(m.state, P.Seat.WAITING)


## The tracks this room still needs.
func track_ids() -> Array:
	return [track.get("id", "")] + (cup.tracks if cup != null else [])
