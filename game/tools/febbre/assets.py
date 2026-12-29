"""The reusable assets: everything the generator may stand beside a road, and what dresses the World Tour
between its landmarks. One line each: name, job, model, tags. World Tour landmarks are not in here, so
the generator cannot reach them.

job: how placer.py uses it.
  tree   grows in groves          under  low growth, in patches near the road     rock  loose stones
  house  in streets or hamlets    field  planted rows beside the road             edge  a row along the road
  prop   a thing at the roadside  life   animals and people in small groups       water afloat
  land   a big form further off   far    a backdrop                               show  one a scene, in full view
  over   spans the road
tags: words of the four axes below. A place word says where it belongs. No style or season word means it
goes with any; with one, only with that one."""
from types import SimpleNamespace

PLACES = set("forest jungle desert savanna coast harbour snow volcanic meadow swamp city village mountain canyon sky hollow "
             "fair crystal".split())
STYLES = set("japan china asia west deco nordic alpine medit latin arab africa medieval rustic modern neon future fantasy "
             "old steppe".split())
FEELINGS = set("cosy wild eerie glam holy infernal festive lonely".split())
CLIMATES = set("hot cold wet dry spring autumn night day".split())
JOBS = set("tree under rock house field edge prop life water land far show over".split())

VARIANTS = dict(tree=3, rock=3, under=2, house=2, life=2, land=2)  # how many of a kind, by job

KIT = {}


def kit(job, tags, **made):
    """Adds assets of one job: name=(tags, maker, params) or (tags, [(maker, params), ...]). `tags` of the
    call go to all of them; a call with tags enough may leave out the name's own."""
    for name, spec in made.items():
        own = ""
        if isinstance(spec[1], list):
            own, spec = spec
        elif len(spec) == 3:
            own, spec = spec[0], spec[1:]
        KIT[name] = SimpleNamespace(name=name, job=job, spec=spec, tags=frozenset((tags + " " + own).split()))


def _t(shape="broad", **k):
    return ("tree", dict(shape=shape, **k))


# ---------------------------------------------------------------- trees
kit("tree", "",
    oak=("forest meadow village cosy", *_t(h=9, r=3.6, leaf="4c7a28")),
    beech=("forest meadow", *_t(h=14, r=4.2, leaf="5a8a34", trunk="6a5c4c")),
    birch=("forest meadow snow cold", *_t(h=10, r=2.2, leaf="86a034", trunk="d8d4c8")),
    birch_gold=("forest meadow autumn cold", *_t(h=10, r=2.3, leaf="e4b234", trunk="d8d4c8")),
    oak_gold=("forest meadow village autumn cosy", *_t(h=9, r=3.7, leaf="d8902c")),
    maple_red=("forest village mountain autumn", *_t(h=7, r=3.2, leaf="c8382c", trunk="5a463c")),
    maple_orange=("forest village mountain autumn", *_t(h=7, r=3.2, leaf="e4702c", trunk="5a463c")),
    ginkgo=("city village autumn japan china", *_t("poplar", h=10, r=2.4, leaf="ecc838", trunk="6a5a48")),
    pine=("forest mountain meadow", *_t("conifer", h=11, r=2.7, leaf="2e5836")),
    pine_tall=("forest mountain wild", *_t("conifer", h=18, r=3.2, leaf="28502f")),
    spruce=("mountain forest cold", *_t("conifer", h=15, r=1.8, leaf="2c5a48")),
    larch_gold=("mountain forest autumn cold", *_t("conifer", h=13, r=2.3, leaf="d8a636")),
    snow_pine=("snow mountain cold", *_t("conifer", h=12, r=2.7, leaf="d4e2ee")),
    frost_tree=("snow cold", *_t(h=8, r=3.0, leaf="c6daec", trunk="5a5a66")),
    redwood=("forest wild", *_t("giant", h=34, r=4.5, leaf="3a6636", trunk="8a4a30")),
    stone_pine=("coast village medit", *_t("umbrella", h=9, r=4.2, leaf="3c6a34")),
    cypress=("coast meadow village medit", *_t("poplar", h=12, r=1.3, leaf="2c4e2c")),
    poplar=("meadow village", *_t("poplar", h=15, r=1.9, leaf="6a9a3a")),
    olive=("coast meadow medit dry", *_t(h=5, r=2.7, leaf="8a9a6a", trunk="7a6a54")),
    citrus=("village medit latin hot", *_t(h=4.2, r=2.0, leaf="3f7a2c")),
    willow=("swamp meadow wet", *_t("willow", h=8, r=4.0, leaf="7a9a44")),
    sakura=("village mountain meadow spring japan", *_t(h=6.5, r=3.4, leaf="f4b6ca", trunk="3c2624")),
    sakura_pale=("village mountain meadow spring japan", *_t(h=8, r=3.0, leaf="fad8e2", trunk="3c2624")),
    blossom_white=("meadow village spring", *_t(h=5.5, r=2.6, leaf="f6eee8", trunk="4a3830")),
    acacia=("savanna africa hot dry", *_t("umbrella", h=7.5, r=5.0, leaf="7a8a3c", trunk="5a4634")),
    gum=("savanna coast hot", *_t("gum", h=16, r=4.0, leaf="6a8a58", trunk="d8cfc0")),
    jungle_tree=("jungle hot wet", *_t(h=12, r=4.6, leaf="2f7a2c")),
    jungle_giant=("jungle hot wet wild", *_t("flat", h=21, r=6.5, leaf="2a6a2c", trunk="6a5a48")),
    coconut_palm=("coast jungle hot", "palm", dict(h=10, kind="coconut")),
    royal_palm=("coast city glam hot", "palm", dict(h=13, kind="royal", lean=0.0)),
    date_palm=("desert arab hot", "palm", dict(h=9, kind="date", leaf="6a8a48", lean=0.4)),
    fan_palm=("savanna swamp desert hot", "palm", dict(h=10, kind="fan", leaf="4a8a34", lean=0.3)),
    fan_leaf_palm=("jungle hot wet", "travellers_palm", {}),
    fern_tree=("jungle wet", "tree_fern", dict(n=1, h=4.5)),
    bamboo=("jungle village japan china asia", "bamboo", dict(h=11, n=6)),
    dead_tree=("desert savanna swamp lonely", "deadtree", dict(h=7, colour="6a5a4c")),
    burnt_tree=("volcanic infernal", "deadtree", dict(h=8, colour="221c1c")),
    swamp_snag=("swamp wet lonely", "deadtree", dict(h=9, colour="8a8478")),
    witch_tree=("hollow eerie", "deadtree", dict(h=11, colour="332a3a")),
    violet_tree=("forest crystal fantasy", *_t(h=9, r=3.8, leaf="7a5ad0", trunk="4a3a5a")),
    jade_tree=("forest crystal fantasy", *_t(h=11, r=4.4, leaf="3ab89c", trunk="4a4a5a")),
    rose_tree=("forest crystal sky fantasy", *_t("umbrella", h=9, r=4.6, leaf="e07ab8", trunk="5a4258")),
    gold_tree=("sky holy fantasy", *_t(h=8, r=3.4, leaf="f0d070", trunk="efe6da")),
    silver_tree=("sky holy fantasy", *_t("poplar", h=11, r=2.0, leaf="ece8f6", trunk="efe6da")))

# ---------------------------------------------------------------- undergrowth
kit("under", "",
    bush=("forest meadow village mountain coast", "bush", dict(r=1.1)),
    bush_dry=("savanna canyon desert dry", "bush", dict(r=0.9, leaf="8a8448")),
    bush_red=("forest mountain autumn", "bush", dict(r=1.0, leaf="b8482c")),
    bush_snow=("snow cold", "bush", dict(r=1.0, leaf="d8e4ee")),
    heather=("mountain coast meadow cold", "bush", dict(r=0.8, n=2, leaf="6a6a48", flower="b06ac0")),
    azalea=("village mountain spring japan", "bush", dict(r=1.0, n=2, leaf="4a7a38", flower="f07aa8")),
    hydrangea=("village coast wet", "bush", dict(r=0.9, n=2, leaf="3f7a3c", flower="6a8ae8")),
    bougainvillea=("village coast medit latin hot", "bush", dict(r=1.3, n=2, leaf="4c7a34", flower="e03a8c")),
    fern=("forest jungle swamp wet", "tuft", dict(r=0.8, h=0.9, colour="4c7a30", n=12)),
    reeds=("swamp coast wet", "tuft", dict(r=0.7, h=1.9, colour="8a9a48", n=12)),
    grass_gold=("savanna meadow canyon dry", "tuft", dict(r=0.6, h=0.9, colour="cca844")),
    grass_green=("meadow forest coast swamp mountain", "tuft", dict(r=0.6, h=0.7, colour="6a9434")),
    dune_grass=("coast desert", "tuft", dict(r=0.6, h=1.0, colour="a8b070")),
    pampas=("meadow savanna", "tuft", dict(r=0.9, h=2.2, colour="e8dcc0")),
    snow_grass=("snow cold", "tuft", dict(r=0.5, h=0.6, colour="b8c4c8")),
    ember_grass=("volcanic infernal", "tuft", dict(r=0.6, h=0.8, colour="8a3a20")),
    daisies=("meadow mountain day", "flowers", dict(w=5, d=3, n=20)),
    poppies=("meadow medit day", "flowers", dict(w=6, d=4, colours=("e03428", "e8442c", "d82a24"), n=22)),
    lupins=("meadow mountain cold day", "flowers", dict(w=6, d=4, colours=("7a5ac8", "9a6ad8", "c87ac8"), kind="spike", n=22, h=0.9)),
    sunflowers=("meadow rustic day", "flowers", dict(w=6, d=3, colours=("f4c428", "f0b41c"), n=20, h=1.5)),
    glow_flowers=("forest crystal sky fantasy night", "flowers", dict(w=5, d=4, colours=("40e8d8", "f07af0", "8af0ff"), kind="spike", n=20, h=1.0)),
    lilies=("sky holy fantasy", "flowers", dict(w=5, d=4, colours=("fdf6f0", "f8e0a8"), n=20, h=0.6)),
    banana=("jungle village hot wet", "banana", {}),
    agave=("desert canyon latin hot dry", "agave", {}),
    prickly_pear=("desert canyon hot dry", "cactus", dict(h=2.0, kind="prickly")),
    saguaro=("desert canyon west latin hot dry", "cactus", dict(h=6.0, kind="saguaro")),
    sagebrush=("desert canyon west dry", "sagebrush", {}),
    tumbleweed=("desert canyon west dry lonely", "tumbleweed", {}),
    small_toadstools=("forest hollow fantasy", "toadstools", dict(n=3, h=1.5, spread=1.2)),
    pumpkins=("hollow village autumn", "pumpkins", dict(n=3, spread=1.6)))

# ---------------------------------------------------------------- stones and ice
kit("rock", "",
    boulders=("mountain coast forest meadow canyon", "boulder", dict(r=1.8)),
    boulders_moss=("forest jungle swamp wet", "boulder", dict(r=1.8, colour="6e6c60", top="6a8440")),
    boulders_red=("canyon desert dry", "boulder", dict(r=2.0, colour="b0603a", top="c8784c")),
    boulders_sand=("desert savanna coast", "boulder", dict(r=1.8, colour="b89a70", top="ccb084")),
    boulders_black=("volcanic infernal", "boulder", dict(r=1.9, colour="38302e", top="4a403e")),
    boulders_snow=("snow mountain cold", "boulder", dict(r=1.9, colour="6e747c", top="eef4fa")),
    hoodoo=("canyon desert dry", "mushroom_rock", dict(h=6.0, colour="b86a44", cap="8a4a30")),
    slate_stacks=("mountain coast", "stacks", dict(h=9, n=3, spread=5, colour="5a5c62")),
    basalt=("volcanic coast", "hex_columns", dict(w=6, h=5)),
    obsidian=("volcanic infernal", "crystals", dict(n=6, h=4, colours=("2a262e", "3a3440", "1e1a22"), base="2a2424")),
    horn_rocks=("volcanic infernal", "horn_rocks", dict(n=4, h=8, spread=5)),
    lava_vent=("volcanic infernal night", "lava_vent", dict(h=4, r=3)),
    steam_vent=("volcanic", "steam", dict(h=7, n=2, spread=4)),
    ice_blocks=("snow cold", "icebergs", dict(n=3, h=2.6, spread=5, clear=True)),
    ice_spikes=("snow crystal cold", "crystals", dict(n=7, h=5, colours=("a8dcf4", "d0eefa", "7ac0e8"), base="c8dcea")),
    crystals_violet=("crystal hollow fantasy", "crystals", dict(n=7, h=6)),
    crystals_blue=("crystal fantasy", "crystals", dict(n=6, h=7, colours=("4a9af0", "6ad0f8", "3a6ad8"), base="4a5068")),
    crystals_rose=("crystal sky fantasy", "crystals", dict(n=6, h=5, colours=("f08ac8", "f8b8e0", "c86ad0"), base="6a5068")),
    cairns=("mountain coast nordic lonely", "cairns", dict(n=3, spread=4)),
    standing_stones=("meadow hollow medieval nordic eerie", "stones", dict(n=5, h=3.4)),
    salt_mounds=("desert latin lonely", "mounds", dict(n=8, spread=7)),
    cloud_puffs=("sky holy fantasy", "cloud_bank", dict(n=5, r=2.6, spread=5)),
    small_knoll=("sky fantasy", "knoll", dict(r=7, h=2.6)))


# ---------------------------------------------------------------- houses
def _h(**k):
    return ("house", k)


kit("house", "",
    farmhouse=("meadow village rustic cosy", *_h(w=10, d=7, floors=2, wall="f0e8d8", roof="8a3c2c")),
    barn_red=("meadow rustic west", *_h(w=13, d=9, h=5.5, wall="a83428", roof="544a48", trim="f0e8dc")),
    stone_cottage=("meadow village mountain rustic medieval cosy", *_h(w=8, d=6, wall="a8a294", roof="5a5e66", style="steep")),
    log_cabin=("forest mountain cosy", *_h(w=8, d=6, wall="7c5636", roof="473630")),
    log_cabin_snow=("snow cold cosy", *_h(w=8, d=6, wall="7c5636", roof="e8f0f6")),
    chalet=("mountain meadow alpine cosy", *_h(w=10, d=8, floors=2, wall="9a6a40", roof="5a4234", trim="f0e6d8")),
    chalet_snow=("snow alpine cold cosy", *_h(w=10, d=8, floors=2, wall="8a5a34", roof="edf3f8", trim="f0e6d8")),
    nordic_red=("coast harbour village snow nordic cold", *_h(w=8, d=6, wall="b03028", roof="3c4046", trim="f4f0e8")),
    nordic_ochre=("coast harbour village snow nordic cold", *_h(w=8, d=6, floors=2, wall="d8a040", roof="3c4046", trim="f4f0e8")),
    nordic_white=("coast harbour village snow nordic cold", *_h(w=9, d=6, wall="f0f0ea", roof="4a3a3a", trim="3a5a7a")),
    turf_house=("mountain meadow coast nordic cold", *_h(w=8, d=6, wall="4a3a2c", roof="5c8a34", style="turf")),
    medit_ochre=("coast village medit", *_h(w=8, d=7, floors=3, wall="e8b878", roof="b8603c", style="hip", trim="4a7a5c")),
    medit_cream=("coast village medit", *_h(w=7, d=7, floors=2, wall="f2dcb8", roof="b8603c", style="hip", trim="3a6a9a")),
    medit_rose=("coast village medit", *_h(w=8, d=7, floors=3, wall="e09a80", roof="a8543a", style="hip", trim="f0e8d8")),
    white_cube=("coast village medit hot", *_h(w=7, d=6, floors=2, wall="f8f6ef", roof="f0ece2", style="flat", door="2a6ab4", window="2a6ab4")),
    white_dome=("coast village medit hot", *_h(w=6, d=6, wall="f8f6ef", roof="2f74c0", style="dome", door="2a6ab4")),
    latin_yellow=("village city latin hot", *_h(w=7, d=8, floors=2, wall="f0b838", roof="a8543a", trim="f8f4e8", door="2a6a8a")),
    latin_blue=("village city latin hot", *_h(w=7, d=8, floors=2, wall="4a90c0", roof="a8543a", trim="f8f4e8", door="8a3a2c")),
    latin_red=("village city latin hot", *_h(w=8, d=8, wall="c8503c", roof="8a4030", trim="f8f4e8", door="3a6a4a")),
    latin_white=("village city latin", *_h(w=8, d=8, floors=2, wall="f4efe4", roof="b0583a", trim="4a7ab0", door="4a7ab0")),
    latin_green=("village city latin hot", *_h(w=6.5, d=8, floors=2, wall="6aa878", roof="a8543a", trim="f8f4e8", door="6a4028")),
    adobe=("desert canyon village latin west dry", *_h(w=9, d=7, wall="c8906a", roof="b88260", style="flat")),
    adobe_pale=("desert village latin arab dry", *_h(w=8, d=7, wall="dcbc90", roof="ccac80", style="flat")),
    arab_house=("desert village city arab dry", *_h(w=8, d=8, floors=2, wall="e4d0ac", roof="d4c09c", style="flat", door="3a7a8a")),
    arab_house_white=("coast village city arab", *_h(w=7, d=7, floors=2, wall="f2ece0", roof="e4dccc", style="flat", door="2a7a9a")),
    earth_fort=("desert canyon arab dry", "kasbah", dict(w=11, d=9, h=7, floors=2, tower_h=9.5)),
    thatch_hut=("jungle savanna coast village africa asia hot", *_h(w=5, d=5, h=2.6, wall="b89868", roof="c8a860", style="thatch")),
    palm_shelter=("coast jungle hot cosy", "open_hut", dict(w=6, h=3.6)),
    japan_house=("village mountain forest japan", *_h(w=9, d=7, wall="e8dcc4", roof="3a3e46", style="hip", trim="5a3a28", door="8a6a48")),
    japan_house_dark=("village city japan", *_h(w=8, d=7, floors=2, wall="5a3a28", roof="3a3e46", style="hip", trim="d8c8a8", door="d8c8a8")),
    japan_house_snow=("snow village japan cold", *_h(w=9, d=7, wall="6a4a34", roof="edf3f8", style="steep", trim="d8c8a8")),
    japan_shops=("village city japan", "shop_row", dict(n=2)),
    china_house=("village city mountain china", *_h(w=9, d=7, wall="e8e0d0", roof="4a5058", style="hip", trim="8a2c22", door="a83028")),
    china_shops=("village city china", "shop_row", dict(n=1, style="china")),
    timbered=("village medieval alpine cosy", *_h(w=7, d=7, floors=2, wall="f0e6d2", roof="7a4434", style="steep", trim="5a3a24")),
    timbered_ochre=("village medieval alpine cosy", *_h(w=7, d=7, floors=3, wall="e0b46c", roof="6a4038", style="steep", trim="5a3a24")),
    gabled_brick=("village city harbour old", *_h(w=6, d=9, floors=3, wall="9a4a38", roof="54484a", style="steep", trim="f4f0e8")),
    gabled_blue=("village city harbour old", *_h(w=6, d=9, floors=3, wall="5a7a92", roof="54484a", style="steep", trim="f4f0e8")),
    gabled_cream=("village city harbour old", *_h(w=6.5, d=9, floors=3, wall="ecdcb8", roof="7a4a3c", style="steep", trim="f8f4ec")),
    saloon=("canyon desert village west", "saloon", dict(name="SALOON")),
    general_store=("canyon desert village west", "saloon", dict(name="STORE", wall="8a6a4c", trim="e8d8b8")),
    old_bank=("canyon desert village west", "saloon", dict(name="BANK", wall="b89070", trim="6a3a28", w=9)),
    ghost_saloon=("canyon desert west lonely eerie", "saloon", dict(name="HOTEL", wall="8a7c6a", trim="a89a84")),
    crooked_house=("hollow eerie", "crooked_house", {}),
    crooked_house_tall=("hollow eerie", "crooked_house", dict(wall="3a4452", roof="1e2430", seed=5)),
    shack=("swamp desert harbour savanna lonely", *_h(w=6, d=5, wall="8a7a64", roof="8a4c34", style="shed")),
    warehouse=("harbour city", *_h(w=17, d=12, h=6, wall="8a8e94", roof="66707a", style="barrel")),
    warehouse_brick=("harbour city old", *_h(w=15, d=12, h=5, floors=2, wall="8a4a3a", roof="4a4a50", trim="c8b8a0")),
    flats=("city", "block", dict(w=14, d=11, h=16, wall="c8bca8", balcony="e8e4dc", floors=4)),
    flats_brick=("city old", "block", dict(w=13, d=11, h=17, wall="9a6654", floors=4)),
    office=("city modern", "block", dict(w=15, d=13, h=30, wall="8f98a4", glass="3a5672", floors=9, ribbon=True)),
    glass_tower=("city modern glam", "block", dict(w=16, d=15, h=56, wall="5a6c80", glass="4a86a8", floors=16, ribbon=True)),
    stone_tower=("city old glam", "block", dict(w=15, d=14, h=46, wall="b8a68c", glass="3c4a5c", floors=13, crown="e0b860")),
    neon_tower=("city neon night", "block", dict(w=15, d=14, h=50, wall="38405c", glass="7a4ad0", floors=14, crown="ff4aa0", ribbon=True)),
    neon_tower_teal=("city neon night", "block", dict(w=13, d=13, h=38, wall="2e3850", glass="2ab8d0", floors=11, crown="40e8f8", ribbon=True)),
    deco_rose=("coast city deco glam hot", "deco_hotel", dict(name="CORAL", wall="f4a8b8")),
    deco_mint=("coast city deco glam hot", "deco_hotel", dict(name="MAREA", wall="9adcc8", neon="ff5aa0", second="ffd050", seed=2)),
    deco_lemon=("coast city deco glam hot", "deco_hotel", dict(name="PALMA", wall="f6dc98", neon="ff7a50", second="40e0f0", seed=3)),
    deco_lilac=("coast city deco glam hot", "deco_hotel", dict(name="LUNA", wall="c8b4ec", neon="40e0f0", second="f0a0ff", w=13, seed=4)),
    pod_homes=("city crystal future", "dome_city", dict(n=3, r=4)),
    future_block=("city future night", "block", dict(w=14, d=14, h=34, wall="d8dce8", glass="3ad0e8", floors=9, crown="40e8f8", ribbon=True)))

# ---------------------------------------------------------------- planted fields
kit("field", "day",
    vineyard=("meadow village medit", "rows", dict(w=16, d=12, colour="5c7c30", h=1.3, post="7a6448", fruit="5a2a5a", n=4)),
    lavender=("meadow medit", "rows", dict(w=16, d=12, colour="8a68c8", h=0.7, soil="9a8460", n=7)),
    tulips_red=("meadow rustic spring old", "rows", dict(w=16, d=12, colour="e03a38", h=0.55, soil="5a7a34", n=6)),
    tulips_yellow=("meadow rustic spring old", "rows", dict(w=16, d=12, colour="f4c830", h=0.55, soil="5a7a34", n=6)),
    tulips_pink=("meadow rustic spring old", "rows", dict(w=16, d=12, colour="ee7ab0", h=0.55, soil="5a7a34", n=6)),
    crops=("meadow village rustic", "rows", dict(w=16, d=12, colour="6a9434", h=0.8)),
    wheat=("meadow rustic dry", "rows", dict(w=16, d=12, colour="dcb450", h=1.0, soil="c09a48", n=6)),
    agave_rows=("canyon desert latin hot dry", "agave", dict(r=1.2, rows=3, n=11)),
    rice_steps=("mountain village asia china japan wet", "terraces", dict(w=30, levels=5, water="8ab8b0")),
    tea_rows=("mountain village asia china japan wet", "rows", dict(w=16, d=14, colour="3f7a34", h=0.9, n=7)),
    pumpkin_patch=("hollow meadow rustic autumn", "pumpkins", dict(n=6, spread=6.0)))

# ---------------------------------------------------------------- along the road
kit("edge", "",
    wood_fence=("meadow forest mountain rustic", "fence", dict(length=12, colour="8a6c4a")),
    ranch_fence=("canyon desert savanna west", "fence", dict(length=12, colour="9a7a58", h=1.3, rails=2, step=3)),
    white_fence=("meadow coast glam", "fence", dict(length=12, colour="f0f0ea", rails=3)),
    picket_fence=("village cosy rustic", "fence", dict(length=10, colour="f4f0e8", pickets=True)),
    old_fence=("hollow swamp lonely eerie", "fence", dict(length=10, colour="5a5058", rails=1)),
    dry_wall=("meadow mountain village rustic medieval medit", "wall", dict(length=12, h=1.1)),
    white_wall=("coast village medit hot", "wall", dict(length=12, h=1.0, stone="f4f0e6")),
    earth_wall=("desert village arab latin dry", "wall", dict(length=12, h=1.5, stone="c89a6c")),
    castle_wall=("village medieval", "wall", dict(length=10, h=4.0, thick=1.4, stone="9a968a", crenel=True)),
    hedge=("village meadow city cosy", "wall", dict(length=10, h=1.2, thick=1.1, stone="4c7a34", cap="5c8a3c")),
    snow_wall=("snow cold", "wall", dict(length=14, h=1.2, thick=1.6, stone="e4ecf4", cap="f8fbff")),
    iron_lamps=("city village old", "lamp", dict(h=4.4)),
    street_lamps=("city harbour modern", "lamp", dict(h=6.5, post="6a7078")),
    stone_lanterns=("village mountain forest japan", "lamp", dict(h=1.9, style="stone", post="8e8c84")),
    paper_lanterns=("village city japan china festive", "lamp", dict(h=3.2, style="lantern", n=1)),
    neon_posts=("city coast neon future", "lamp", dict(h=5.0, style="neon", glow="ff4aa8")),
    bulb_strings=("fair village festive", "string_lights", {}),
    snow_poles=("snow mountain cold", "snow_poles", dict(n=2, step=12)),
    race_flags=("meadow city coast harbour fair", "flags", dict(n=4, h=5, step=3.0)),
    prayer_flags=("mountain asia holy", "flags", dict(style="prayer", h=4)),
    long_banners=("village fair medieval japan china festive", "flags", dict(n=3, h=6, style="banner", step=4.0)),
    boardwalk=("coast swamp harbour", "boardwalk", dict(length=16, h=0.8)),
    wire_poles=("canyon desert savanna meadow west rustic", "utility_pole", dict(n=1)),
    city_poles=("city village japan", "utility_pole", dict(n=1, h=8)),
    skulls_posts=("volcanic infernal", "fence", dict(length=10, colour="2a2022", h=1.8, rails=1)),
    gold_rail=("sky holy fantasy", "fence", dict(length=12, colour="f0d080", h=1.2, rails=2, step=1.5)),
    mosaic_walk=("coast city latin", "mosaic", dict(kind="checker", length=16, w=4)))

# ---------------------------------------------------------------- roadside things
kit("prop", "",
    hay_bales=("meadow rustic autumn", [("rod", dict(a=(-0.7, 0.95, 0), b=(0.7, 0.95, 0), r0=0.95, r1=0.95, colour="d0a848", sides=12)),
                                        ("rod", dict(a=(1.2, 0.95, 1.6), b=(2.6, 0.95, 1.2), r0=0.95, r1=0.95, colour="c89c3c", sides=12))]),
    log_pile=("forest mountain rustic", [("rod", dict(a=(-2, 0.45 + 0.75 * k, -0.9 + j * 0.95 + k * 0.45), b=(2, 0.45 + 0.75 * k, -0.9 + j * 0.95 + k * 0.45),
                                                      r0=0.46, r1=0.44, colour=("7a5636", "8a6240")[(j + k) % 2], sides=7))
                                         for k in range(3) for j in range(3 - k)]),
    market=("village city latin arab medit old festive", "stall", dict(n=2)),
    fruit_stand=("village jungle asia hot", "stall", dict(n=2, cloth=("3a8a5a", "e8b030"))),
    parasols=("coast hot festive", "umbrellas", {}),
    deck_parasols=("coast medit glam hot", "umbrellas", dict(n=3, cloth=("f8f4ec", "2f74c0"))),
    surfboards=("coast hot", [("plate", dict(outline=[(x + a, y) for a, y in ((0, 0.1), (0.3, 0.7), (0.32, 1.7), (0, 2.6), (-0.32, 1.7), (-0.3, 0.7))],
                                             z=0.0, depth=0.1, colour=c)) for x, c in ((-1.6, "f04a4a"), (-0.8, "f4c430"), (0.0, "3aa0d8"), (0.8, "f8f4ec"))]
                + [("box", dict(x=-0.4, y=1.2, z=-0.15, w=3.0, h=0.12, d=0.12, colour="8a6a44"))]),
    camp=("forest mountain meadow", "tent", dict(n=2, kind="camp", colour="e08a30", spread=4)),
    nomad_tents=("desert arab dry", "tent", dict(n=2, kind="bedouin", colour="4a3a34", spread=7)),
    yurts=("meadow mountain steppe", "tent", dict(n=2, kind="yurt", spread=8)),
    ox_cart=("meadow village rustic latin asia", "car", dict(kind="cart", colour="8a6238")),
    red_tractor=("meadow rustic", "car", dict(kind="tractor", colour="c8342c")),
    rusty_wreck=("desert canyon savanna swamp lonely", "car", dict(kind="wreck", colour="9a5a38")),
    pickup=("canyon desert harbour west", "car", dict(kind="truck", colour="5a8aa0")),
    parked_car=("city village modern", "car", dict(colour="3a6ab0")),
    parked_classic=("city coast deco latin glam", "car", dict(kind="classic", colour="6ac0c8")),
    city_bus=("city modern", "car", dict(kind="bus", colour="d8a028", l=10)),
    scooters=("village city medit asia hot", "scooter", {}),
    crates=("harbour city", "barrels", dict(kind="crate", n=7)),
    drums=("harbour volcanic desert", "barrels", dict(kind="drum", n=6, wood="c86a30")),
    wine_barrels=("meadow village medit west", "barrels", {}),
    clay_pots=("village desert medit arab latin", "barrels", dict(kind="pot", n=7, wood="b8643c")),
    containers=("harbour", [("box", dict(x=x, y=y, z=z, w=6.0, h=2.5, d=2.4, colour=c)) for x, y, z, c in (
        (0, 0, 0, "b8402c"), (0, 2.5, 0, "2c6a9a"), (6.2, 0, 0.1, "3a7a4a"), (0.4, 0, -2.6, "d8a030"), (0.4, 2.5, -2.6, "8a8e94"), (0.4, 5.0, -2.5, "b8402c"))]),
    vending=("city village japan neon night", "vending", dict(n=2)),
    snowman=("snow cold festive cosy", "snowman", {}),
    graves=("hollow eerie", "gravestones", {}),
    white_crosses=("mountain meadow latin holy", "crosses", {}),
    hoarding=("city canyon desert modern west", "board", dict(w=9, h=3.6, y=3.0, text="FARINA", face="d83028", ink="f8f4ec")),
    hoarding_retro=("city coast deco west", "board", dict(w=9, h=3.6, y=3.0, text="TURBO", face="f6dca0", ink="c83060")),
    neon_board=("city coast neon night", "neon_sign", dict(text="ARCADE", h=9)),
    neon_board_teal=("city neon night", "neon_sign", dict(text="NOODLES", frame="40e8f8", ink="ff7ac0", h=8, seed=2)),
    rowing_boats=("coast harbour village", "boat", dict(kind="canoe", l=5, n=2, spread=3, hull="3a7a9a")),
    stone_lions=("village city china holy", "stone_lion", {}),
    fox_shrine=("mountain forest japan holy", "fox_statue", {}),
    broken_columns=("coast meadow medit holy lonely", "temple_ruin", dict(n=3, h=4.5)),
    pit_boards=("meadow city coast fair", "board", dict(w=5, h=1.6, y=0.5, text="FEBBRE", face="f0c030", ink="1a1a1c")))


# ---------------------------------------------------------------- animals and people
def _q(**k):
    return ("quadruped", k)


kit("life", "",
    cows=("meadow mountain rustic alpine day", *_q(colour="8a5a38", h=1.4, belly="e8e0d4", patch="f0ece4", horns="e8e0c8", n=3, spread=5)),
    dairy_cows=("meadow rustic day", *_q(colour="f0ece4", h=1.4, patch="26262a", n=3, spread=5)),
    sheep=("meadow mountain coast day", *_q(colour="f0ece0", h=0.8, wool=True, n=5, spread=5)),
    goats=("mountain village medit dry day", *_q(colour="d8ccb8", h=0.75, horns="6a5a4a", patch="8a5a3a", n=3, spread=3)),
    horses=("meadow savanna steppe west day", *_q(colour="7a4a2c", h=1.6, neck=0.7, mane="2a1c14", n=4, spread=8)),
    deer=("forest meadow", *_q(colour="a8703c", h=1.2, neck=0.6, belly="e0ccb0", horns="d8c8a8", n=3, spread=5)),
    reindeer=("snow cold", *_q(colour="8a7a6a", h=1.2, neck=0.5, belly="e0dcd4", horns="c8b8a0", n=3, spread=5)),
    llamas=("mountain desert latin day", *_q(colour="ece4d4", h=1.1, neck=0.9, patch="9a6a40", ears=0.06, n=3, spread=5)),
    camels=("desert arab hot day", *_q(colour="c89a64", h=1.9, neck=0.9, hump=1, n=3, spread=7)),
    antelopes=("savanna africa hot day", *_q(colour="c08a50", h=1.1, neck=0.5, belly="f4ece0", horns="2a2420", n=3, spread=6)),
    zebras=("savanna africa hot day", *_q(colour="f0ece4", h=1.3, neck=0.5, stripes="26262a", n=2, spread=4)),
    foxes=("forest snow meadow", *_q(colour="d0702c", h=0.45, neck=0.25, belly="f4ece0", tail="up", snout=1.2, ears=0.12, n=2, spread=2)),
    flamingos=("swamp savanna coast hot", "bird", dict(n=9, spread=5)),
    herons=("swamp jungle wet", "bird", dict(colour="e8ecee", n=4, spread=6, h=1.1, beak="e0b030")),
    gulls=("coast harbour", "bird", dict(colour="f4f4f2", kind="flyer", n=7, spread=14, y=9, wing="b8c0c8")),
    crows=("hollow eerie", "bird", dict(colour="1e1c24", kind="flyer", n=8, spread=14, y=9, beak="3a3a40")),
    parrots=("jungle hot", "bird", dict(colour="d8342c", kind="flyer", n=5, spread=10, y=8, wing="2a6ac8")),
    doves=("sky village holy", "bird", dict(colour="fbf8f4", kind="flyer", n=7, spread=12, y=8)),
    penguins=("snow cold", "bird", dict(colour="24262c", kind="penguin", n=8, spread=4, h=0.8, beak="e88a28")),
    strollers=("village city coast day", "people", {}),
    bathers=("coast hot day", "people", dict(n=5, spread=6, shirts=("f0c030", "e04a6a", "3aa8c8", "f4f4f0"), pose="sit")),
    crowd=("fair city village festive", "people", dict(n=6, spread=4, pose="wave")),
    robed_walkers=("desert village arab", "people", dict(n=4, robe=True, shirts=("f4f0e6", "3a6a9a", "b8643c"))),
    field_hands=("meadow village asia china wet day", "people", dict(n=4, spread=5, hat="d8b868", brim=0.55)),
    pilgrims=("mountain japan holy", "people", dict(n=4, robe=True, hat="d8c088", brim=0.5, shirts=("f4f0e6", "e8e0d0"))),
    cowhands=("canyon desert west day", "rider", dict(n=2, spread=5)))

# ---------------------------------------------------------------- afloat
kit("water", "",
    fishing_boats=("coast harbour", "boat", dict(n=2, spread=12)),
    white_sails=("coast harbour medit deco glam day", "boat", dict(kind="sail", n=2, spread=14, hull="f4f4f0", l=9)),
    yacht=("coast harbour deco glam medit", "boat", dict(kind="yacht", l=18, hull="f8f8f6")),
    canoes=("jungle swamp forest", "boat", dict(kind="canoe", l=5, n=2, spread=8)),
    junks=("coast harbour china asia", "boat", dict(kind="junk", l=14, sail="b8642c")),
    longtails=("coast jungle asia hot", "boat", dict(kind="longtail", l=9, n=2, spread=9)),
    dhows=("coast desert arab", "boat", dict(kind="felucca", l=10)),
    longship=("coast nordic cold", "boat", dict(kind="longship", l=16, sail="b83028")),
    cargo_ship=("harbour modern", "boat", dict(kind="ship", l=44, hull="8a3428")),
    icebergs=("snow cold", "icebergs", dict(n=4, h=5)),
    swans=("meadow swamp forest", "bird", dict(colour="f8f8f6", kind="swan", n=4, spread=8, beak="e87a28")),
    sea_rocks=("coast wild", "stacks", dict(h=10, n=3, spread=9, colour="6a665e")))

# ---------------------------------------------------------------- big forms and backdrops
kit("land", "",
    dune=("desert coast hot dry", "dune", dict(r=36, h=11)),
    red_dune=("desert canyon hot dry", "dune", dict(r=40, h=14, colour="d8804a")),
    snow_drift=("snow cold", "dune", dict(r=24, h=6, colour="eef4fa", shade="c8d8ea")),
    butte=("canyon desert west dry", "mountain", dict(kind="mesa", r=20, h=30, bands=("a8543a", "c06a48", "d08a60"))),
    striped_ridge=("canyon desert dry", "stripes", dict(r=34, h=18)),
    ash_cone=("volcanic infernal", "mountain", dict(kind="volcano", r=34, h=26, bands=("2e2826", "3e3430", "221e1e"), smoke="6e6668")),
    crag=("mountain coast", "mountain", dict(kind="ridge", r=28, h=24)),
    snow_crag=("snow mountain cold", "mountain", dict(kind="cone", r=30, h=30, cap="f4f8fc", snow=0.35)),
    green_karst=("jungle coast mountain asia china hot wet", "karst", dict(n=2, h=38, spread=22)),
    tree_knoll=("sky fantasy", "knoll", dict(r=32, h=11)),
    cloud_wall=("sky holy fantasy", "cloud_bank", dict(n=8, r=8, spread=18)),
    crystal_hill=("crystal fantasy", "crystals", dict(n=9, h=17, spread=9)))
kit("far", "",
    snow_peaks=("mountain snow meadow alpine", "peaks", {}),
    lone_volcano=("volcanic jungle savanna", "mountain", dict(kind="volcano", r=110, h=75, smoke="b8b0b0")),
    snow_volcano=("mountain japan latin", "mountain", dict(kind="cone", r=130, h=85, cap="f4f8fc", snow=0.6, bands=("5a6a88", "6a7a98"))),
    mesas=("canyon desert west", "mountain", dict(kind="mesa", r=70, h=55, bands=("a04a30", "b8603c", "cc8054"))),
    far_city=("city coast harbour modern neon", "skyline", {}),
    balloons=("meadow canyon fair festive day", "balloon", {}))

# ---------------------------------------------------------------- showpieces
kit("show", "",
    windmill=("meadow rustic old", "dutch_mill", {}),
    white_mill=("coast medit", "dutch_mill", dict(h=12, body="f4f0e6", cap="8a6a4a", brick="e8e0d0")),
    lighthouse=("coast harbour", "tower", dict(h=26, r=3.0, wall="f4f4f0", top="lantern", roof="c83028", band="c83028")),
    lighthouse_stone=("coast wild lonely", "tower", dict(h=22, r=3.0, wall="b0aa9c", top="lantern", roof="30343a")),
    castle=("mountain meadow village medieval", "keep", {}),
    dark_castle=("hollow volcanic eerie infernal", "keep", dict(h=26, stone="4a4652", roof="2a2438", flag="7a2ad0")),
    ice_castle=("snow crystal fantasy cold", "keep", dict(h=26, stone="bcdcf0", roof="6aaade", flag="f8fbff")),
    village_church=("meadow village mountain alpine rustic", "church", {}),
    snow_church=("snow village alpine nordic cold", "church", dict(wall="f0ece0", roof="e8f0f6", top="spire")),
    mission=("desert canyon village latin west", "church", dict(wall="f0dcc0", roof="b0583a", towers=2, tower_h=13, top="dome")),
    domed_chapel=("coast village medit holy hot", "church", dict(w=7, d=9, h=5, wall="f8f6ef", roof="2f74c0", towers=1, tower_h=9, top="dome")),
    red_pagoda=("mountain village forest japan", "pagoda", {}),
    dark_pagoda=("village city japan", "pagoda", dict(wall="5a3a28", tiers=5, w=8)),
    jade_pagoda=("mountain village coast china", "pagoda", dict(wall="c03a28", roof="2f7a5c", tiers=7, w=9)),
    tiled_temple=("mountain village china holy", "temple", dict(w=18, d=10, h=6, stone="a83028", pediment=False)),
    sunken_temple=("jungle wild", "pyramid", dict(base=34, h=20, stepped=6, stairs=True, stone="8a8a74", temple_top="9a9a80")),
    old_columns=("coast meadow medit holy", "temple_ruin", dict(n=7, h=9)),
    white_temple=("coast mountain medit holy", "temple", dict(w=20, d=12, h=8, stone="ece2cc")),
    stone_circle=("meadow hollow medieval nordic eerie", "stones", dict(n=9, ring=True, lintel=True, h=5, spread=9)),
    mosque=("desert city village arab holy", "mosque", dict(w=18, h=11, minarets=2, minaret_h=24, domes=1)),
    great_kasbah=("desert canyon arab dry", "kasbah", dict(w=20, d=14, h=11, tower_h=16)),
    carousel=("fair festive", "carousel", {}),
    big_top=("fair festive", "big_top", {}),
    big_wheel=("fair coast city festive", "ferris_wheel", dict(h=34)),
    neon_palace=("city coast neon glam night", "neon_sign", dict(text="PALACE", h=15)),
    neon_motel=("canyon desert west neon night", "motel_sign", dict(text="DESERT", sub="OPEN")),
    winged_statue=("sky holy", "winged_statue", {}),
    great_knoll=("sky fantasy", "knoll", dict(r=25, h=8.5, leaf="3fa08a")),
    giant_toadstools=("forest fantasy", "toadstools", dict(n=6, h=10, spread=7)),
    toadstools_blue=("forest crystal hollow fantasy", "toadstools", dict(n=5, h=9, spread=6, cap="4a6ae0", spots="a8f0ff")),
    great_crystal=("crystal fantasy", "crystals", dict(n=9, h=20, spread=6)),
    great_vent=("volcanic infernal", "lava_vent", dict(h=13, r=9)),
    great_horns=("volcanic infernal", "horn_rocks", dict(n=7, h=20, spread=12)),
    waterfall=("jungle forest mountain wet", "waterfall", dict(h=26, w=7)),
    old_steamer=("canyon desert savanna west", "train", dict(kind="steam", cars=3, colour="2a2c30", trim="c83028")),
    water_tank=("canyon desert savanna west", "water_tank", {}),
    wind_pump=("savanna desert canyon west", "wind_pump", {}),
    wind_turbine=("coast meadow mountain modern", "turbine", {}),
    observatory=("mountain snow", "star_domes", {}),
    rocket=("city crystal desert future", [("rings", dict(x=0, z=0, rings=[(3, 1.4), (6, 2.3), (13, 2.4), (18, 1.7), (22, 0.0)], sides=12,
                                                          colours=["d8dce4", "e8ecf0", "e8ecf0", "d83a3a"]))]
            + [("plate", dict(outline=[(1.6, 2.5), (4.6, 0), (4.6, 2.5), (2.0, 8.0)], z=0.0, depth=0.35, colour="d83a3a", yaw=a)) for a in (0.0, 2.094, 4.189)]
            + [("rings", dict(x=0, z=0, rings=[(1.6, 1.2), (3.2, 0.8)], sides=10, colours="5a6068"))]),
    dome_colony=("city crystal desert future", "dome_city", dict(n=6, r=7)),
    harbour_crane=("harbour", [("box", dict(x=x, y=0, z=z, w=0.8, h=20, d=0.8, colour="d8902c")) for x in (-4, 4) for z in (-3, 3)]
                   + [("box", dict(x=x, y=9.6, z=0, w=0.7, h=0.8, d=6.8, colour="c47e22")) for x in (-4, 4)]
                   + [("box", dict(x=0, y=20, z=0, w=9.6, h=1.4, d=7.4, colour="d8902c")), ("box", dict(x=0, y=21.4, z=-1, w=3.4, h=3, d=4, colour="e8e8e4")),
                      ("rod", dict(a=(0, 24.5, -2), b=(0, 25, 19), r0=0.8, r1=0.5, colour="d8902c")), ("rod", dict(a=(0, 31, 0), b=(0, 25, 18), r0=0.12, r1=0.12, colour="30343a")),
                      ("rod", dict(a=(0, 21.4, 0), b=(0, 31, 0), r0=0.5, r1=0.4, colour="c47e22")), ("rod", dict(a=(0, 25, 17), b=(0, 13, 17), r0=0.08, r1=0.08, colour="30343a")),
                      ("box", dict(x=0, y=10.5, z=17, w=5.5, h=2.5, d=2.4, colour="2c6a9a"))]),
    great_statue=("coast mountain jungle latin holy", "figure", dict(h=16)),
    colossus=("desert arab holy", "obelisk", dict(h=22, stone="d8b080", tip="e8c050")),
    great_tree=("forest meadow fantasy", "tree", dict(shape="flat", h=26, r=11, leaf="4a9a4c", trunk="6a5444")),
    longship_ashore=("coast nordic cold", "boat", dict(kind="longship", l=16, sail="b83028")),
    space_port=("desert mountain city future", "star_domes", dict(n=4, spread=16, white="dce4f0")))

# ---------------------------------------------------------------- over the road
kit("over", "",
    torii=("mountain village forest coast japan holy", "gate", dict(style="torii")),
    paifang=("village city mountain china", "gate", dict(style="paifang", colour="b83428")),
    timber_gate=("forest mountain canyon west rustic alpine", "gate", dict(style="timber", colour="7a5434")),
    stone_gate=("village meadow medieval medit old", "gate", dict(style="stone", colour="a8a294")),
    sand_gate=("desert village arab", "gate", dict(style="arch", colour="d8a874")),
    race_gantry=("city meadow coast harbour fair modern", "gate", dict(style="beam", colour="c83020")),
    paper_flags=("village city latin festive", "papel", {}),
    bunting=("village fair meadow festive", "papel", dict(colours=("e03a3a", "f8f4ec", "2f74c0"), post="8a8e94")),
    neon_arch=("city coast neon future night", "light_arch", {}),
    pearl_gate=("sky holy fantasy", "pearl_gate", {}),
    rock_arch=("canyon desert coast", "rock_arch", dict(span=42, h=15, thick=6, depth=7)),
    ice_arch=("snow crystal cold", "rock_arch", dict(span=42, h=15, thick=5, depth=6, colour="a8d4ee", cap="eef6fc")),
    lava_arch=("volcanic infernal", "rock_arch", dict(span=42, h=15, thick=6, depth=7, colour="322a2a", cap="4a3a36")),
    bulb_arch=("fair city festive night", "light_arch", dict(colours=("ffd860", "ff5a4a"))))
