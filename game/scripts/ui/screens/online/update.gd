extends "res://scripts/ui/screens/online/step.gd"
## The server races a newer version: the game brings itself up to date, or says what is in the way.

const Updater := preload("res://scripts/net/updater.gd")
const CARD := Rect2(460, 330, 1000, 380)
const BAR := Rect2(60, 250, 880, 26)

var _updater := Updater.new()
var _head: Label
var _text: Label
var _bar: Control
var _go: Button


func _build() -> void:
	_title.text = "Update"
	var card := plate(CARD)
	_head = label("", 58, UITheme.INK, Rect2(0, 60, CARD.size.x, 76), card, UITheme.FONT_TITLE, true)
	_text = label("", UITheme.LEAD, UITheme.INK_SOFT, Rect2(60, 150, CARD.size.x - 120, 90), card, UITheme.FONT_UI, true)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_bar = Control.new()
	_bar.position = BAR.position
	_bar.size = BAR.size
	_bar.draw.connect(func() -> void:
		_bar.draw_rect(Rect2(Vector2.ZERO, BAR.size), Color(UITheme.INK, 0.15))
		_bar.draw_rect(Rect2(Vector2.ZERO, BAR.size * Vector2(_updater.share, 1.0)), UITheme.RED))
	card.add_child(_bar)
	_go = button("", Rect2(760, 770, 400, 72), _press)
	link([_go], back)
	back.focus_neighbor_bottom = _go.get_path()
	add_child(_updater)
	_updater.changed.connect(refresh)


func enter() -> void:
	super()
	_updater.look()


func refresh() -> void:
	var state := _updater.state
	var S := Updater.State
	_head.text = {S.LOOKING: "Looking for the new version", S.NOTHING: "The server is being updated", S.WORKING: "Updating",
			S.FAILED: "The update did not work"}.get(state, "A new version is out")
	var all_alike := "Online, everybody races the same one."
	_text.text = {S.LOOKING: "", S.NOTHING: "You have the newest version. Try again in a few minutes.",
			S.READY: all_alike + (" %d MB, then the game restarts." % _updater.megabytes if _updater.megabytes > 0 else " The game restarts after it."),
			S.BY_HAND: "This one is a whole new build. Download it once from the page, and put it in place of this one.",
			S.WORKING: "The game restarts by itself.", S.FAILED: _updater.why + "."}[state]
	_go.text = {S.READY: "Update", S.BY_HAND: "Open the page", S.FAILED: "Try again"}.get(state, "")
	var had := _go.has_focus() or back.has_focus()
	_go.visible = _go.text != ""
	back.visible = state != S.WORKING
	_bar.visible = state == S.WORKING and _updater.megabytes > 0
	if had:
		focus()


func focus() -> void:
	(_go if _go.visible else back).grab_focus()


func _press() -> void:
	match _updater.state:
		Updater.State.READY:
			_updater.start()
		Updater.State.BY_HAND:
			OS.shell_open(Updater.PAGE)
		_:
			_updater.look()


func _process(_delta: float) -> void:
	_bar.queue_redraw()
