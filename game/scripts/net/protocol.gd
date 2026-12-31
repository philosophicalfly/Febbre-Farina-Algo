extends RefCounted
## Message ids and limits shared by client and server (docs/multiplayer/03-protocol.md).

const VERSION := 6
## Fingerprint of everything both ends must compute alike (tests/net/test_rules.gd works it out and
## says what to write here). A number and not a hash taken at run time: an exported game has no sources.
const RULES := 0xC7546D16
const TICK_RATE := 90
const SNAPSHOT_EVERY := 3
const CH_RELIABLE := 0
const CH_FAST := 1
const CHANNELS := 2
const BASE_PORT := 7400

enum Msg {
	HELLO = 1, WELCOME, CREATE, JOIN, REJOIN, ROOM, SET, START, TRACK, TRACK_READY, GRID, RESULTS, LEAVE, ERROR,
	BUILT, GO, MOVE, TRACKS, PICK,
	INPUT = 20, SNAPSHOT, PING, PONG,
}
enum Err { VERSION = 1, BAD_CODE, ROOM_FULL, NOT_HOST, NOT_ENOUGH, SERVER_FULL, RATE_LIMITED, NO_TRACK, BAD_MESSAGE,
	BUSY, CLOSING, IDLE, TRACK_GONE }
enum Phase { LOBBY, LOADING, COUNTDOWN, RACING, RESULTS }
enum Seat { CHOOSING, WAITING, READY } ## what a member is doing in the lobby

const MIN_PLAYERS := 2
const MAX_PLAYERS := 16
const NAME_MAX := 16
const CARS := 11
const CODE_LENGTH := 6 ## digits of a room code: the server process, then five drawn ones
const CUP_RACES := 5
const COLOURS := 6 ## the "paints" of each car (autoload/game.gd)
const RESULT_HOME := 1 ## a row of RESULTS: the car finished...
const RESULT_PURPLE := 2 ## ...and its driver, no bot, holds the best time in every sector
const FLAG_BOT_FILL := 1
const FLAG_STAY := 2 ## CREATE only: sent on by another shard, do not send on again
const FLAG_PICKING := 4 ## CREATE only: the host is about to choose the track, so none is named yet
## Member bits in ROOM.
const BIT_AWAY := 1
const BIT_SPECTATING := 2

