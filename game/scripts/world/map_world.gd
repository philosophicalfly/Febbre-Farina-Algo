class_name MapWorld
extends Node3D
## What a session needs to know of the world it drives in. `select_route(id)` loads a track and
## points these fields at it (ThemeWorld builds the tracks).

signal built

const LAYER_WORLD := 1
const LAYER_PROPS := 4 # bit 3

## The route a build selects; after that the selected route (select_route keeps them equal).
@export var map_id: String = ""

var info: Dictionary = {}
## Route id -> {id, track, closed, spawn, start_line, checkpoints, arrival, finish_stop}.
var routes: Dictionary = {}
var route_id: String = ""
var track: Track
var spawn: Transform3D
var start_line: Transform3D
var closed: bool = true
var arrival: Transform3D
var arrival_radius: float = 0.0
var arrival_progress: float = 0.0
## Where the car comes to rest after the finish.
var finish_stop: Transform3D
var checkpoints: Array[Dictionary] = []
var sun: DirectionalLight3D
## Direction toward the sun.
var sun_dir: Vector3 = Vector3.UP
var is_built: bool = false


static func _vec3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
