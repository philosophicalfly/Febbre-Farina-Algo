class_name Quality
extends RefCounted
## Render quality presets (Game setting "quality": "low" | "medium" | "high").
## Main applies them on every map load and whenever the settings change. The ink lines
## and the cel look stay on every preset; lower presets trade shadow resolution and
## reach, edge smoothing and the extra dressing.

const PRESETS := {
	"high": {
		"msaa": Viewport.MSAA_4X, "ssaa": Viewport.SCREEN_SPACE_AA_SMAA, "scale": 1.0,
		"shadow_atlas": 4096, "shadow_splits": 4, "shadow_distance": 140.0,
	},
	"medium": {
		"msaa": Viewport.MSAA_2X, "ssaa": Viewport.SCREEN_SPACE_AA_FXAA, "scale": 1.0,
		"shadow_atlas": 2048, "shadow_splits": 2, "shadow_distance": 90.0,
	},
	"low": {
		"msaa": Viewport.MSAA_2X, "ssaa": Viewport.SCREEN_SPACE_AA_DISABLED, "scale": 1.0,
		"shadow_atlas": 2048, "shadow_splits": 2, "shadow_distance": 160.0,
	},
}


## A graphics chip built into an ordinary processor. It has no room for edge smoothing, shadows and
## lamps at 1080p; an Apple chip or a card of its own has plenty, at 4K too.
static func small_chip() -> bool:
	return RenderingServer.get_video_adapter_type() != RenderingDevice.DEVICE_TYPE_DISCRETE_GPU \
			and RenderingServer.get_video_adapter_vendor() != "Apple"


## More pixels than a small chip can dress up at 60 fps (1080p).
static func big_for_chip(window: Window) -> bool:
	return window.size.y > 900 and small_chip()


## Four views of sixteen cars: the lighter world keeps Medium at 60 fps.
static func for_players(q: String, players: int) -> String:
	return "low" if players > 2 and q == "medium" else q


## Medium there goes without edge smoothing and shadows. The ink stays; it is the look.
static func big_medium(q: String, window: Window) -> bool:
	return q == "medium" and big_for_chip(window)


static func apply(q: String, window: Window, map: MapWorld) -> void:
	var p: Dictionary = PRESETS.get(q, PRESETS["high"])
	window.msaa_3d = Viewport.MSAA_DISABLED if big_medium(q, window) else p["msaa"]
	# the ink lines are drawn after the edges are smoothed: a second pass takes care of them
	window.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED if small_chip() else p["ssaa"]
	apply_render_scale(q, window)
	RenderingServer.directional_shadow_atlas_set_size(p["shadow_atlas"], true)
	if map == null or not map.is_built:
		return
	var sun := map.sun
	window.mesh_lod_threshold = 0.0 if q == "high" else (1.0 if q == "medium" else 3.0)
	if map is ThemeWorld:
		(map as ThemeWorld).set_quality(q)
	# Low: no sun shadows (they redraw the scene, including what is behind the camera).
	sun.shadow_enabled = q != "low" and not big_medium(q, window)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if p["shadow_splits"] == 4 \
			else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = p["shadow_distance"]


## The preset's 3D render scale. The chosen resolution shrinks the whole render target
## (scripts/game/render_size.gd), so it takes no part here.
static func apply_render_scale(q: String, window: Window) -> void:
	var p: Dictionary = PRESETS.get(q, PRESETS["high"])
	var s: float = p["scale"]
	window.scaling_3d_scale = s
	# the Compatibility renderer has no FSR
	var fsr := s < 1.0 and RenderingServer.get_current_rendering_method() != "gl_compatibility"
	window.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if fsr else Viewport.SCALING_3D_MODE_BILINEAR
