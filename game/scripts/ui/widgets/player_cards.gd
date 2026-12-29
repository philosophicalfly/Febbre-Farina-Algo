extends RefCounted
## "How many play": one big card for each number of players, the same in World Tour, Championship and Quick
## Play, on the 1920x1080 design.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")

const MOST := 4
const HIGH := 520.0
const TOP := 300.0
const GAP := 40.0
const WIDE := 410.0


## Adds the cards for one to four players to `page` and links them with the Back button above.
## `picked` gets the number.
static func build(page: Control, back: Control, picked: Callable) -> Array[Button]:
	var most: int = UIApi.game().max_players()
	var left := (1920.0 - MOST * WIDE - (MOST - 1) * GAP) * 0.5
	var cards: Array[Button] = []
	for i in MOST:
		var n := i + 1
		var card := TrackCard.button(Rect2(left + i * (WIDE + GAP), TOP, WIDE, HIGH), page)
		cards.append(card)
		TrackCard.label(str(n), 240, UITheme.RED, Rect2(0, 40, WIDE, 290), card, UITheme.FONT_TITLE, true)
		TrackCard.label("PLAYER" if n == 1 else "PLAYERS", UITheme.TITLE, UITheme.INK, Rect2(0, 346, WIDE, 60), card, UITheme.FONT_TITLE, true)
		var note := "The whole screen is yours" if n == 1 else "Split screen, one controller each"
		if n > most:
			note = "Connect %d controller%s" % [n - 2, "" if n == 3 else "s"]
			card.modulate.a = 0.4
		TrackCard.label(note, UITheme.BODY, Color(UITheme.INK, 0.65),
				Rect2(0, 420, WIDE, 40), card, UITheme.FONT_UI, true)
		card.pressed.connect(func() -> void:
			if n <= UIApi.game().max_players():
				picked.call(n))
	link(cards, back)
	return cards


## Left and right between the cards of a row, up to the Back button.
static func link(cards: Array[Button], back: Control) -> void:
	for i in cards.size():
		var c := cards[i]
		c.focus_neighbor_left = cards[maxi(i - 1, 0)].get_path()
		c.focus_neighbor_right = cards[mini(i + 1, cards.size() - 1)].get_path()
		c.focus_neighbor_top = back.get_path()
		c.focus_neighbor_bottom = c.get_path()


## Puts the focus on a card, and makes it the one below the Back button.
static func focus(card: Control, back: Control) -> void:
	back.focus_neighbor_bottom = card.get_path()
	card.grab_focus.call_deferred()
