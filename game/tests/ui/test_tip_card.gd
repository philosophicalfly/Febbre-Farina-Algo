extends RefCounted
## The tip after a race.

const TipCard := preload("res://scripts/ui/widgets/tip_card.gd")


func test_every_tip_before_any_comes_twice(t: Object) -> void:
	TipCard._left = []
	var card := TipCard.new()
	var seen := {}
	for i in TipCard.TIPS.size():
		card.deal()
		seen[card._tip] = true
	t.ok(seen.size() == TipCard.TIPS.size(), "%d tips of %d seen" % [seen.size(), TipCard.TIPS.size()])
	card.free()
