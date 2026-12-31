extends "res://scripts/ui/screens/online/step.gd"
## After a race or a championship, in the same room: the host chooses what comes next with one press.

signal picked(what: String) ## "random" | "track" | "same" | "cup"

const CARD := Vector2(424, 560)
const PICTURE := Rect2(TrackCard.INSET, TrackCard.INSET, 404, 270)
const CHOICES := {
	"random": ["Next race", ""], ## its text is the track the server has drawn
	"track": ["Choose track", "Pick it from the list"],
	"same": ["Rematch", ""], ## its text is the track just raced
	"cup": ["Championship", "Five new tracks,\npoints in every race"],
}

var raced := "" ## the track of the race before
var after_cup := false ## a championship has just ended: another is the first thing offered
var _cards := {} ## what -> its card
var _texts := {} ## what -> the line under its name
var _pictures := {} ## what -> its picture
var _shown := {} ## what -> the track in its picture


func _build() -> void:
	_title.text = "What next?"
	label("EVERYBODY STAYS IN THE ROOM", UITheme.HEAD, UITheme.INK, Rect2(260, 180, 1400, 50), page, UITheme.FONT_TITLE, true)
	back.text = "‹  Waiting room"
	back.size.x = 290
	for what: String in CHOICES:
		_add(what)
	link(_cards.values(), back)
	back.focus_neighbor_bottom = _cards["random"].get_path()
	_note.position.y = 880
	session.pictured.connect(func(_id: String) -> void:
		if is_visible_in_tree():
			refresh())


func _add(what: String) -> void:
	var card := TrackCard.button(Rect2(Vector2(EDGE + _cards.size() * (CARD.x + 34.0), 270), CARD), page)
	card.pressed.connect(func() -> void:
		UIApi.ui_sound(&"start")
		picked.emit(what))
	_pictures[what] = frame(PICTURE, card)
	if what in ["track", "cup"]:
		label("5" if what == "cup" else "?", 230, UITheme.RED, PICTURE, card, UITheme.FONT_TITLE, true)
	label(CHOICES[what][0].to_upper(), UITheme.TITLE, UITheme.INK, Rect2(0, 310, CARD.x, 70), card, UITheme.FONT_TITLE, true)
	_texts[what] = label(CHOICES[what][1], UITheme.LEAD, UITheme.INK_SOFT, Rect2(10, 385, CARD.x - 20, 100), card, UITheme.FONT_UI, true)
	_cards[what] = card


func refresh() -> void:
	_show_track("random", session.room().get("track", ""))
	_show_track("same", raced)
	_cards["same"].disabled = session.track_row(raced).get("offered", 0) == 0 # it has left the server
	_cards["same"].modulate.a = 0.4 if _cards["same"].disabled else 1.0


func _show_track(what: String, id: String) -> void:
	_texts[what].text = str(session.track_row(id).get("name", "The track has left the server" if what == "same" else "A new track"))
	if _shown.get(what) == id:
		return
	_pictures[what].texture = TrackCard.picture(id) if id != "" else null
	if _pictures[what].texture != null:
		_shown[what] = id
	elif id != "":
		session.want_pictures([id])


func focus() -> void:
	(_cards["cup" if after_cup else "random"] as Button).grab_focus()
