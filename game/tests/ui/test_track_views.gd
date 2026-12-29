extends RefCounted
## The scene behind the track cards ends up on the chosen track, however fast the choice moves.

const TrackViews := preload("res://scripts/ui/widgets/track_views.gd")
const TrackBackdrop := preload("res://scripts/ui/widgets/track_backdrop.gd")


## A long list: every hover asks for the track and its neighbours, and more get loaded than can be kept.
func test_the_wanted_view_stays(t) -> void:
	TrackViews.clear()
	var ids := range(20).map(func(i: int) -> String: return "t%d" % i)
	for hovered: String in ["t3", "t12", "t4"]:
		TrackViews.want(TrackBackdrop.nearest(hovered, ids))
		t.ok(TrackViews._asked.is_empty() or TrackViews._asked[0] == hovered or TrackViews.ready(hovered), "%s comes first" % hovered)
		for id: String in TrackViews._asked.duplicate():
			TrackViews._store(id, {})
		TrackViews._store("late", {}) # one that was on its way when the choice moved
		t.ok(TrackViews.ready(hovered), "%s is there to be shown" % hovered)
		t.ok(TrackViews._views.size() <= TrackViews.KEEP, "no more than can be kept")
	TrackViews.clear()


func test_nearest_first(t) -> void:
	t.ok(TrackBackdrop.nearest("c", ["a", "b", "c", "d"]) == ["c", "b", "d", "a"], "the neighbours, then the rest")
	t.ok(TrackBackdrop.nearest("", ["a", "b"]).slice(1) == ["a", "b"], "nothing chosen yet: from the top")
