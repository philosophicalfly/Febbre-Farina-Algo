extends SceneTree
## Draws one caption of the films with the game's own plates and letters, moving, on a transparent ground:
## godot --path game --disable-vsync -s "$PWD/site/scripts/captions.gd" -- JOB
##
## JOB, as JSON: {"out", "width", "height", "seconds", "side", "edge", "logo", "here", "stay", "lines": [{"text", "size", "red"}]}.
## Logo and lines stand under each other, "edge" pixels from the left (side -1) or the right (side 1), or in the middle
## (no side); "logo" is the width of the logo. No line gets wider than the room between the edges.
## "here": it stands there from the first frame on; "stay": it does not leave at the end.
## Writes a .mov file with premultiplied alpha (video.mjs runs this).
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const FPS := 60
const BLUR := 6 ## pictures mixed into each frame: fast movement smears as a camera's would


func _initialize() -> void:
	root.size = Vector2i(64, 64)
	RenderingServer.render_loop_enabled = false # drawn by hand: macOS would skip a window that others cover
	_draw.call_deferred(JSON.parse_string(OS.get_cmdline_user_args()[0]))


func _draw(job: Dictionary) -> void:
	var view := SubViewport.new()
	view.size = Vector2i(int(job["width"]), int(job["height"]))
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var words := Words.new()
	words.setup(job)
	view.add_child(words)
	var encoder := OS.execute_with_pipe("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % [view.size.x, view.size.y],
			"-r", str(FPS * BLUR), "-i", "-", "-vf", "tmix=frames=%d,framestep=%d" % [BLUR, BLUR], "-c:v", "qtrle", "-pix_fmt", "argb", job["out"]])
	var picture := PackedByteArray()
	for frame in ceili(job["seconds"] * FPS) * BLUR:
		words.time = float(frame) / (FPS * BLUR)
		if frame % BLUR == 0 or words.is_fast():
			words.queue_redraw()
			await process_frame
			RenderingServer.force_draw()
			picture = view.get_texture().get_image().get_data()
		(encoder["stdio"] as FileAccess).store_buffer(picture)
	(encoder["stdio"] as FileAccess).close()
	while OS.is_process_running(encoder["pid"]):
		OS.delay_msec(10)
	quit()


class Words extends Node2D:
	const FONT := UITheme.FONT_TITLE
	const LOGO := preload("res://assets/ui/logo.png")
	const ENTER := 0.34
	const LEAVE := 0.24
	const STAGGER := 0.07 ## seconds from one line to the next
	const DRIFT := 0.006 ## of the width, a second, while it is read
	const PLATE_HEIGHT := 1.16 ## of the letters' size
	const GAP := 0.1
	var time := 0.0
	var job: Dictionary
	var side := 0.0 ## where it stands and comes from: -1 left, 1 right; 0 in the middle, from the left
	var lines: Array = []

	func setup(what: Dictionary) -> void:
		job = what
		side = job.get("side", 0.0)
		for line: Dictionary in job["lines"]:
			var size := float(line["size"])
			var wide := _width(line["text"], size) + _padding(size) * 2.0
			size = floorf(size * minf(1.0, (job["width"] - job["edge"] * 2.0) / wide))
			lines.append({"text": line["text"], "size": size, "red": line.get("red", false), "width": _width(line["text"], size) + _padding(size) * 2.0})

	## The left edge of something so wide on its side.
	func _left(width: float) -> float:
		return lerpf(job["edge"], job["width"] - job["edge"] - width, (side + 1.0) / 2.0)

	## Coming or going; in between it only drifts.
	func is_fast() -> bool:
		return time < 1.2 or time > job["seconds"] - 0.6

	func _width(text: String, size: float) -> float:
		return FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(size)).x

	func _padding(size: float) -> float:
		return size * 0.42

	func _draw() -> void:
		var logo_width := float(job.get("logo", 0))
		var logo_height := logo_width * LOGO.get_height() / LOGO.get_width()
		var tall := logo_height
		for line: Dictionary in lines:
			tall += line["size"] * (PLATE_HEIGHT + GAP)
		var y: float = (job["height"] - tall) / 2.0
		if logo_width > 0.0:
			var grown := lerpf(1.7, 1.0, _back(time / ENTER))
			var box := Vector2(logo_width, logo_height) * grown
			var middle := Vector2(_left(logo_width) + logo_width / 2.0, y + logo_height / 2.0)
			draw_texture_rect(LOGO, Rect2(middle - box / 2.0, box), false, Color(1, 1, 1, clampf(time / 0.12, 0.0, 1.0)))
			y += logo_height
		for i in lines.size():
			_draw_line(lines[i], i, y)
			y += lines[i]["size"] * (PLATE_HEIGHT + GAP)

	func _draw_line(line: Dictionary, i: int, y: float) -> void:
		var size: float = line["size"]
		var box := Vector2(line["width"], size * PLATE_HEIGHT)
		var since := time - i * STAGGER - (0.25 if job.has("logo") else 0.0) + (1.0 if job.get("here", false) else 0.0)
		var left := INF if job.get("stay", false) else float(job["seconds"]) - LEAVE - (lines.size() - 1 - i) * STAGGER / 2.0 - time
		var way := 1.0 if side <= 0.0 else -1.0 # it comes and goes
		# the lower line stands a little to the left: the whole block leans as its plates do
		var rest: float = _left(box.x) - (i - (lines.size() - 1) / 2.0) * box.y * UITheme.LEAN + (since - job["seconds"] / 2.0) * DRIFT * job["width"] * way
		var x := lerpf(-box.x * 1.2 if way > 0.0 else job["width"] + box.x * 0.2, rest, _back(since / ENTER))
		if left < 0.0:
			x += pow(-left / LEAVE, 2.0) * (job["width"] + box.x) / 1.2 * (way if side == 0.0 else -way) # from a side, back to it
		_streaks(since, x, y, box, way)
		_streaks(-left, x, y, box, -way if side == 0.0 else way)
		var plate := UITheme.plate()
		UITheme.cut(plate, int(size * 0.2))
		plate.bg_color = UITheme.RED
		draw_style_box(plate, Rect2(Vector2(x - size * 0.1, y + size * 0.06), box))
		plate.bg_color = UITheme.RED if line["red"] else Color(UITheme.PANEL, 1.0)
		draw_style_box(plate, Rect2(Vector2(x, y), box))
		var base := y + (box.y + FONT.get_ascent(int(size)) - FONT.get_descent(int(size))) / 2.0
		draw_string(FONT, Vector2(x + _padding(size), base), line["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, int(size), UITheme.INK)

	## Speed lines that chase the plate in and out.
	func _streaks(since: float, x: float, y: float, box: Vector2, way: float) -> void:
		var life := since / 0.45
		if life <= 0.0 or life >= 1.0:
			return
		for k in 4:
			var long := box.x * (0.55 - k * 0.09) * sin(life * PI)
			var high := box.y * 0.07
			var at := Vector2(x - long - box.y * 0.3 if way > 0.0 else x - long * 1.2, y + box.y * (0.14 + 0.24 * k))
			var lean := high * UITheme.LEAN
			draw_colored_polygon([at + Vector2(lean, 0), at + Vector2(long + lean, 0), at + Vector2(long, high), at + Vector2(0, high)],
					Color(UITheme.RED if k % 2 == 0 else UITheme.INK, 1.0 - life))

	## 0 to 1, a little past it and back.
	func _back(t: float) -> float:
		t = clampf(t, 0.0, 1.0) - 1.0
		return 1.0 + 2.4 * t * t * t + 1.4 * t * t
