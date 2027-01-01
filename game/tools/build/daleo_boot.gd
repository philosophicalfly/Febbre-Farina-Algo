extends SceneTree
## The engine's boot picture: the first moment of the maker's logo (scripts/ui/screens/daleo.gd), which then starts to
## move out of it. Writes assets/ui/daleo/boot.png. Needs a window (headless has no pixels):
##   godot --path game -s res://tools/build/daleo_boot.gd

const SIZE := Vector2i(2560, 1440)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var daleo: CanvasLayer = load("res://scripts/ui/screens/daleo.gd").new()
	root.add_child(daleo)
	daleo.set_process(false)
	daleo._view.size = SIZE
	for f in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture: Image = daleo._view.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.save_png(ProjectSettings.globalize_path("res://assets/ui/daleo/boot.png"))
	quit()
