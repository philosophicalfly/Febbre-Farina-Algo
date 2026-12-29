extends Node
## Draws the whole picture, 3D, menus and HUD alike, at the chosen resolution and lets the final
## copy to the screen scale it up. Fewer pixels are really drawn, so a weak GPU gains speed.
## Layout and input keep the window's coordinates: only the render target is smaller.
##
## The window resets its render target whenever its size changes, so this applies again then.

const Resolutions := preload("res://scripts/game/resolutions.gd")

var pixels := Vector2i.ZERO ## the size being rendered


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Game.settings_changed.connect(apply)
	get_window().size_changed.connect(apply)
	apply()


func apply() -> void:
	var window := get_window()
	var full := window.size
	if DisplayServer.get_name() == "headless" or full.x <= 0 or full.y <= 0:
		return
	var s := Resolutions.scale_for(str(Game.get_setting("resolution")), Vector2(full))
	pixels = Vector2i((Vector2(full) * s).round()) if s < 0.999 else full
	var rid := window.get_viewport_rid()
	RenderingServer.viewport_set_size(rid, pixels.x, pixels.y)
	RenderingServer.viewport_set_global_canvas_transform(rid,
			Transform2D().scaled(Vector2(pixels) / window.get_visible_rect().size))
	RenderingServer.viewport_attach_to_screen(rid, Rect2(Vector2.ZERO, Vector2(full)), window.get_window_id())
