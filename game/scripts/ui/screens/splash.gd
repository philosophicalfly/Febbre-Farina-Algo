extends Control
## The opening, three seconds once at launch: four fast shots of the grid at full speed (splash_chase.gd), the last
## one sliding into the title picture, where the logo lands. It is made ready under the maker's logo (daleo.gd) and fades
## into the loading picture behind it, which is the same as its end. Any button skips it.

signal finished

const Chase := preload("res://scripts/ui/screens/splash_chase.gd")
const LOGO := preload("res://assets/ui/logo.png")
const PAGE := Vector2(2560.0, 1080.0) ## the loading picture
const LOGO_AT := Rect2(830.0, 24.0, 900.0, 381.0) ## on the page
const LENGTH := 3.0 ## s
const LAND_AT := 2.3 ## s, when the logo hits
const FADE := 0.25 ## s at the end, into the loading picture
const FINEST := 1200.0 ## px, the most the race is drawn high: a Retina screen has four times the pixels
const WARM_UP := 2 ## frames each shot is drawn behind the curtain, so that nothing stutters later
## [file in assets/audio, starts (s), volume (dB)]
const SOUNDS := [["fx/nitro", 0.0, -2.0], ["engine/shift_up_1", 0.55, 0.0], ["engine/shift_up_2", 1.15, 0.0],
		["car/tyre_slide_tarmac", 1.75, -4.0], ["car/impact_heavy_1", LAND_AT, 0.0]]

var curtain: Node ## hides it until leave() returns

var _chase := Chase.new()
var _view := TextureRect.new()
var _logo := TextureRect.new()
var _flash := ColorRect.new()
var _players: Array[AudioStreamPlayer] = []
var _frames := 0
var _time := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_chase)
	_view.texture = _chase.get_texture()
	_view.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_view.material = ShaderMaterial.new()
	(_view.material as ShaderMaterial).shader = load("res://shaders/motion_blur_view.gdshader")
	_logo.texture = LOGO
	_logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	for layer: Control in [_view, _flash, _logo]:
		add_child(layer)
		if layer != _logo:
			layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for sound: Array in SOUNDS:
		var player := AudioStreamPlayer.new()
		player.stream = load("res://assets/audio/%s.wav" % sound[0])
		player.volume_db = sound[2]
		player.bus = &"SFX"
		add_child(player)
		_players.append(player)
	get_viewport().disable_3d = true # the menu's world is behind it
	resized.connect(_fit)
	_fit()
	_show(0.0)
	set_process_input(curtain == null)


## What takes long to load of it, for a thread.
static func files() -> Array[String]:
	var out: Array[String] = [Pilot.MODELS, Chase.DIR + "coast.res", Chase.DIR + "backdrop.png", "res://assets/ui/splash.png"]
	for entry: Array in Chase.CARS:
		out.append(str(Game.get_car(entry[0])["scene"]))
	for sound: Array in SOUNDS:
		out.append("res://assets/audio/%s.wav" % sound[0])
	return out


func _fit() -> void:
	var window := Vector2(get_window().size)
	_chase.size = window * minf(1.0, FINEST / window.y)


func _process(delta: float) -> void:
	_frames += 1
	var warm := _frames / WARM_UP
	if warm < Chase.CUTS.size():
		_chase.show_at(Chase.CUTS[warm] + 0.3)
		return
	if curtain != null:
		set_process(false)
		_chase.render_target_update_mode = SubViewport.UPDATE_DISABLED # nobody sees it yet
		await curtain.leave()
		_chase.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		curtain = null
		set_process(true)
		set_process_input(true)
		return
	var before := _time if _time > 0.0 else -1.0
	_time += minf(delta, 0.05) # a slow frame must not swallow a shot
	for k in SOUNDS.size():
		if before < SOUNDS[k][1] and _time >= SOUNDS[k][1]:
			_players[k].play()
	_show(_time)
	if _time >= LENGTH:
		_finish()


func _input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo():
		get_viewport().set_input_as_handled()
		_finish()


func _finish() -> void:
	get_viewport().disable_3d = false
	set_process(false)
	set_process_input(false)
	finished.emit()


func _show(time: float) -> void:
	_chase.show_at(time)
	(_view.material as ShaderMaterial).set_shader_parameter("blur", Chase.blur(time))
	modulate.a = clampf((LENGTH - time) / FADE, 0.0, 1.0)
	for player in _players:
		player.volume_linear = minf(player.volume_linear, modulate.a)
	var hit := time - LAND_AT
	_flash.color = Color(1.0, 0.95, 0.82, 0.55 * (1.0 - hit / 0.2) if hit >= 0.0 and hit < 0.2 else 0.0)
	_logo.visible = hit > -0.14
	# the page covers the screen, its middle in the middle, like the loading picture
	var fit := maxf(size.x / PAGE.x, size.y / PAGE.y)
	_logo.size = LOGO_AT.size * fit
	_logo.position = size * 0.5 + (LOGO_AT.position - PAGE * 0.5) * fit
	_logo.pivot_offset = _logo.size * 0.5
	_logo.scale = Vector2.ONE * logo_size(time)
	_view.position = shake(time) * fit


static func logo_size(time: float) -> float:
	var hit := time - LAND_AT
	return 1.0 + 5.0 * pow(clampf(-hit / 0.14, 0.0, 1.0), 2.0) - 0.08 * exp(-11.0 * maxf(hit, 0.0)) * sin(maxf(hit, 0.0) * 34.0)


static func shake(time: float) -> Vector2:
	var hit := time - LAND_AT
	return Vector2(sin(hit * 71.0), cos(hit * 83.0)) * 14.0 * (1.0 - hit / 0.22) if hit >= 0.0 and hit < 0.22 else Vector2.ZERO
