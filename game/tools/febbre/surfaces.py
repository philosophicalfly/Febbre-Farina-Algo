"""What roads are made of: how each surface looks, sounds and drives, and how wide a road can be.

A surface is a drawn texture (build_roads.py), three colours and an edge. `feel` is the name the game
knows it by: the grip, the noise and what the tyres throw up (car_sim.gd, car_audio.gd, car_fx.gd)."""

LANES = {2: 5.4, 3: 7.5, 4: 9.5, 5: 12.0}  # half width in metres of a road as wide as so many lanes

# edge: painted (lines and kerbs), kerb (a stone kerb), ragged (frays into the land), beam (a timber or
# steel edge). second: joints, stones, puddles; rut: where the wheels run. berm: metres it heaps up at the side.
PAINTED, KERB, RAGGED, BEAM = range(4)


WIDE = ("cobbles", "brick", "slabs")  # textures of 16 metres instead of 8 (build_roads.py)


def _surface(texture, edge, base, second, rut=None, feel="tarmac", berm=0.0):
    return dict(texture=texture, edge=edge, base=base, second=second, rut=rut or base, feel=feel, berm=berm)


SURFACES = {
    "asphalt": _surface("asphalt", PAINTED, "3d3f46", "2c2e34", "33353b"),
    "wet_asphalt": _surface("wet", PAINTED, "2a303c", "5c6c84", "242a34"),
    "concrete": _surface("slabs", PAINTED, "a19d93", "716d66", "8f8b82"),
    "cobbles": _surface("cobbles", KERB, "7e756b", "3e3833", "6f675e"),
    "brick": _surface("brick", KERB, "9c523c", "5a2c22", "8a4634"),
    "stone_slab": _surface("slabs", KERB, "a39884", "665d50", "93897a"),
    "marble": _surface("marble", KERB, "d6d0c2", "9a94a0", "c6bfb0"),
    "wood": _surface("planks", BEAM, "9a6e42", "4a3018", "86603a"),
    "metal": _surface("plates", BEAM, "7a838c", "454c55", "6a737c"),
    "gravel": _surface("gravel", RAGGED, "978c80", "6a6058", "7c7268", "gravel", 0.1),
    "lava_gravel": _surface("gravel", RAGGED, "46403e", "241f1f", "322d2c", "gravel", 0.12),
    "dirt": _surface("dirt", RAGGED, "9a6e46", "6e4a2c", "7a5434", "dirt", 0.1),
    "red_dirt": _surface("dirt", RAGGED, "b25a34", "7c381e", "8e4426", "dirt", 0.1),
    "mud": _surface("mud", RAGGED, "6a5238", "8498a4", "46341f", "dirt", 0.16),
    "ash": _surface("dirt", RAGGED, "3e3839", "221e20", "2a2527", "dirt", 0.14),
    "sand": _surface("sand", RAGGED, "dcbb82", "b8925c", "bd9862", "sand", 0.18),
    "wet_sand": _surface("sand", RAGGED, "a98a60", "7f6444", "8a6e4a", "sand", 0.08),
    "salt": _surface("salt", RAGGED, "e4e2da", "b4b4b6", "ccccca", "sand", 0.04),
    "grass": _surface("grass", RAGGED, "658a38", "46682a", "80663c", "grass", 0.0),
    "snow": _surface("snow", RAGGED, "dde6f0", "a2b6d0", "b2c2d6", "snow", 0.24),
    "ice": _surface("ice", RAGGED, "a6cfe2", "e6f6fc", "8cbcd4", "ice", 0.2),
    "lava": _surface("crust", RAGGED, "2c2426", "ff7a1c", "221b1d", "gravel", 0.14),
    "cloud": _surface("cloud", RAGGED, "f2e6ee", "c2b4dc", "e0d2e4", "tarmac", 0.2),
}
# lines and kerbs of a painted road: line, middle line of a two lane road, the two colours of the kerb
MARKINGS = {
    "racing": ("eceae4", "eceae4", "e8e8e4", "c8201a"), "american": ("eceae4", "f0b818", "b8b4aa", "96928a"),
    "european": ("eceae4", "eceae4", "c4c0b6", "a29e94"), "mexican": ("eceae4", "f0b818", "f0c028", "26262a"),
    "blue": ("eceae4", "eceae4", "e8e8e4", "2458b8"), "japanese": ("eceae4", "f08a28", "d8d4ca", "8a8880"),
    "neon": ("f4f0ff", "40e8f8", "ff3ea0", "40e8f8"), "green": ("eceae4", "eceae4", "e8e8e4", "2a8a48"),
}


def lanes_of(half):
    """How many lanes a road of this half width has."""
    return min(LANES, key=lambda n: abs(LANES[n] - half))
