"""The light and the horizon of a track: the time of day, the clouds and the mountains far away. World
Tour recipes and the generator choose from the same lists; the game draws them (painted_sky.gd)."""

# sun: towards it (the light); sun_col, amb: the light and the shade; top, horizon: the sky; fog: where the
# land starts to fade and where it is gone (m). body: what stands in the sky; stars and aurora: 0 to 1;
# lit: lamps and windows are on; dark: a night, with everything the game does then (glow, lamps on cars).


def _sky(sun, sun_col, amb, top, horizon, fog, body="sun", stars=0.0, aurora=0.0, lit=False, dark=False):
    return dict(sun=sun, sun_col=sun_col, amb=amb, top=top, horizon=horizon, fog=fog, body=body, stars=stars,
                aurora=aurora, lit=lit, dark=dark)


SKIES = {
    "dawn": _sky((0.8, 0.34, 0.3), "ffd2a4", "8e90ba", "4668b0", "ffc6a6", (150, 760)),
    "morning": _sky((0.7, 0.45, 0.35), "ffe4c4", "98a4c0", "4c8fd6", "f8dcc4", (170, 800)),
    "noon": _sky((0.4, 0.8, 0.3), "fff2d4", "8a9cb4", "1f78d0", "b4dcec", (190, 850)),
    "afternoon": _sky((-0.45, 0.65, 0.4), "ffeac0", "9098b0", "2a7ac4", "d8e2d8", (190, 850)),
    "golden": _sky((-0.7, 0.42, 0.35), "ffb464", "a48aa0", "6474b4", "ffa35c", (170, 800)),
    "sunset": _sky((-0.8, 0.32, 0.3), "ff9c54", "9c7ca2", "4c3e94", "ff824c", (160, 780)),
    "dusk": _sky((-0.6, 0.5, 0.3), "c09cc8", "7c78ac", "1e2660", "d0688a", (160, 760), stars=0.45, lit=True),
    "night": _sky((0.2, 0.9, 0.2), "4a5478", "69719a", "04050d", "2a1a3c", (160, 700), "moon", 1.0, lit=True, dark=True),
    "neon": _sky((0.2, 0.9, 0.2), "6a5498", "7a6cae", "140a38", "8e2c74", (170, 760), "moon", 0.7, lit=True, dark=True),
    "starry": _sky((0.3, 0.85, 0.3), "5a6a9c", "6c78a8", "040a24", "24386c", (180, 800), "moon", 1.6, lit=True, dark=True),
    "aurora": _sky((0.3, 0.85, 0.3), "5a8a94", "6484a0", "031020", "1a4454", (170, 760), "none", 1.2, 1.0, lit=True, dark=True),
    "overcast": _sky((0.3, 0.6, 0.4), "c8ccd4", "9aa4b4", "5a6c84", "b4bcc6", (140, 700), "none"),
    "storm": _sky((0.3, 0.6, 0.4), "a2aebc", "7c8698", "2c3848", "7c8894", (110, 600), "none", lit=True),
    "mist": _sky((0.5, 0.6, 0.4), "dcdcd4", "a4acb4", "8c9cac", "ccd2d2", (55, 420), "none"),
    "snow": _sky((0.3, 0.6, 0.6), "f4f6ff", "687c9c", "1f4f8f", "b8cade", (130, 720)),
    "inferno": _sky((-0.5, 0.6, 0.3), "ff9c58", "94504a", "1c0708", "c8441c", (130, 680), "none", lit=True),
    "heaven": _sky((0.4, 0.8, 0.3), "fff8e0", "b6b4d2", "6cacf0", "fff0e2", (170, 820)),
}
CLOUDS = ("clear", "few", "broken", "overcast", "storm", "none")  # tools/build/sky_bake.gd paints them

# the strips of build_sky.py: the sunlit rock of the near and of the far range
HORIZONS = {
    "hills": ("5f8560", "7291ab"), "alps": ("5e7a86", "7f98b4"), "mesa": ("b8693f", "c98d68"), "cones": ("6e3528", "8a4636"),
    "low": ("6c8074", "8294a8"), "sea": ("6f9c98", "9cb8cc"), "islands": ("5c8a68", "88aabc"), "karst": ("4e7a5a", "7c9ea4"),
    "dunes": ("d8ac6c", "e4c08c"), "forest": ("3c5e44", "5e8078"), "skyline": ("5a6478", "7c889c"), "fjord": ("5a6c70", "8296a6"),
    "temples": ("5a7850", "86a090"), "castles": ("6a7a68", "8a98ac"), "sky_islands": ("649a62", "8cb4ac"), "spires": ("7a6c88", "a498c0"),
}


def theme(sky, clouds, horizon, rock=None, snow="e2eaf2"):
    """What a track's file says about its light and sky. rock: other colours than the horizon's own."""
    s = SKIES[sky]
    near, far = rock or HORIZONS[horizon]
    assert clouds in CLOUDS, clouds
    return dict(sun=s["sun"], sun_col=s["sun_col"], amb=s["amb"], top=s["top"], horizon=s["horizon"], fog=s["fog"],
                sky=dict(time=sky, clouds=clouds, range=horizon, near=near, far=far, snow=snow, body=s["body"],
                         stars=s["stars"], aurora=s["aurora"]))
