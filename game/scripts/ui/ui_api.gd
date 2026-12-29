extends RefCounted
## Access to the `Game` and `Sound` autoloads by node path, so UI scripts also compile when
## loaded from `-s` tool scripts (where autoload names are not identifiers).
## The UI depends on nothing else from the game (see docs/CONTRACTS.md).


static func game() -> Node:
	var tree := Engine.get_main_loop() as SceneTree
	return tree.root.get_node_or_null(^"Game") if tree != null else null


static func sound() -> Node:
	var tree := Engine.get_main_loop() as SceneTree
	return tree.root.get_node_or_null(^"Sound") if tree != null else null


## Game.State value by name ("MENU", "RACING", ...).
static func state(state_name: String) -> int:
	return int(game().State[state_name])


static func ui_sound(sound_name: StringName) -> void:
	var s := sound()
	if s != null:
		s.play_ui(sound_name)


static func stinger(sound_name: StringName) -> void:
	var s := sound()
	if s != null:
		s.play_stinger(sound_name)


## -1 or +1 for a press on a shoulder button (L1 / R1) or its key (Q / E), else 0.
static func shoulder(event: InputEvent) -> int:
	if not event.is_pressed() or event.is_echo():
		return 0
	var button := event as InputEventJoypadButton
	if button != null:
		return int(button.button_index == JOY_BUTTON_RIGHT_SHOULDER) - int(button.button_index == JOY_BUTTON_LEFT_SHOULDER)
	var key := event as InputEventKey
	if key != null:
		return int(key.physical_keycode == KEY_E) - int(key.physical_keycode == KEY_Q)
	return 0


## What to call a shoulder button: L1 / R1, or their keys while no controller is connected.
static func shoulder_name(side: int) -> String:
	if Input.get_connected_joypads().is_empty():
		return "Q" if side < 0 else "E"
	return "L1" if side < 0 else "R1"


## How far (-1 to 1) a shown car is being turned: the right stick of any controller, or Z / C.
static func look_round() -> float:
	var push := float(Input.is_physical_key_pressed(KEY_C)) - float(Input.is_physical_key_pressed(KEY_Z))
	for pad in Input.get_connected_joypads():
		var x := Input.get_joy_axis(pad, JOY_AXIS_RIGHT_X)
		if absf(x) > maxf(absf(push), 0.2):
			push = x
	return push


## Fits a page drawn at 1920x1080 into `size`, centred.
static func fit(page: Control, size: Vector2) -> void:
	var s := minf(size.x / 1920.0, size.y / 1080.0)
	page.scale = Vector2(s, s)
	page.position = (size - Vector2(1920, 1080) * s) * 0.5


static func setting(key: String) -> Variant:
	return game().get_setting(key)


static func speed_in_units(kmh: float) -> float:
	return kmh * 0.621371 if str(setting("units")) == "mph" else kmh


static func unit_label() -> String:
	return "mph" if str(setting("units")) == "mph" else "km/h"


## Numeric property of a duck-typed runtime node (car / session); `fallback` when missing.
static func num(obj: Object, prop: StringName, fallback: float = 0.0) -> float:
	if obj == null or not is_instance_valid(obj):
		return fallback
	var v: Variant = obj.get(prop)
	if v == null:
		return fallback
	return float(v)
