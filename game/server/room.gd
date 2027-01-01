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
	var gems := 0 ## the amethysts that open cars for them, and as the host for the bots
	var away_since := 0.0
	var ping := 0
	var state := P.Seat.CHOOSING
	var loaded := 0 ## percent of the next track
	var idle := false ## in a race, their car stands still


var code := ""
var bots := 0 ## which of Bots.LEVELS fills the grid; 0: none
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
	return members.size() >= P.MAX_PLAYERS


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


func host_gems() -> int:
	return members[members.find_custom(func(m: Member) -> bool: return m.id == host_id)].gems


func snapshot_for(who: Member) -> Dictionary:
	var rows: Array = []
	for m in members:
		rows.append({"id": m.id, "name": m.name, "car": m.car, "colour": m.colour,
				"bits": (P.BIT_AWAY if m.peer == 0 else 0) | (P.BIT_IDLE if m.idle else 0), "ping": m.ping,
				"state": m.state, "loaded": m.loaded})
	return {"code": code, "bots": bots, "phase": phase, "host_id": host_id,
			"token": who.token, "members": rows, "track": track.get("id", ""),
			"round": cup.round_index if cup != null else 0,
			"cup": cup.tracks.map(func(id: String) -> Dictionary: return {"id": id}) if cup != null else [],
			"table": cup.table(members, bots > 0) if cup != null else []}


## Nobody is ready any more: another race is coming.
func unready() -> void:
	for m in members:
		m.state = mini(m.state, P.Seat.WAITING)


## The tracks this room still needs.
func track_ids() -> Array:
	return [track.get("id", "")] + (cup.tracks if cup != null else [])
