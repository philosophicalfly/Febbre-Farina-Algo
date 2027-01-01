"""Brazil, Bolivia, Argentina, United States, Mexico, Italy, Norway, Iceland, Montenegro, Egypt."""
from recipe import A, F, M, P, R, S, sector as sec, track, x

# ---------------------------------------------------------------- Brazil
track("1.1", [
    sec("asphalt", "sand", [
        ("Copacabana wave promenade", x("mosaic", kind="wave"), P("L", 9)),
        ("Copacabana lifeguard post", x("lifeguard_post"), R(160, 17, "L")),
        ("Coconut palm kiosk", [("house", dict(w=5, d=3, h=2.6, wall="a8d8e0", roof="30586a", style="flat", awning="f0c030")),
          ("palm", dict(at=(4, 0, 0))), ("palm", dict(at=(-4, 0, 1), lean=-1, seed=3))], R(120, 15, "L")),
    ], "sea|", 2,
        "coconut_palm*2 royal_palm bush latin_white latin_yellow flats office town parasols bathers surfboards strollers white_sails yacht iron_lamps"),
    sec("cobbles", "paved", [
        ("Lapa Arches", x("arches", n=9, span=7, h=18, tiers=2, stone="f2eee2", depth=4), M(0.5, 34, "L")),
        ("Selaron Steps", x("steps", w=9, n=18, mixed=True), M(0.75, 12, "R")),
        ("Santa Teresa yellow tram", x("open_tram"), M(0.2, 13, "R")),
    ], "|", 14,
        "town latin_yellow latin_blue latin_red latin_green coconut_palm bougainvillea market strollers fruit_stand iron_lamps doves"),
    sec("asphalt", "jungle", [
        ("Christ the Redeemer", x("figure", h=30, stone="c8ccc0", plinth=8, pose="open"), F(190, "L", 0.3, height=55)),
        ("Sugarloaf cable car", x("cable_car", h=34, span=90, cabin="d8dce0"), M(0.6, 45, "R")),
        ("Sugarloaf granite dome", x("sugarloaf", h=120), F(300, "R", 0.7)),
    ], "|sea", 22,
        "jungle_tree*2 coconut_palm jungle_giant fern banana latin_red latin_yellow boulders_moss crag parrots yacht"),
], "regular", (
    "s380 sweeperR s100",
    "squareR s190 chicaneR s170 squareL s250",
    "hairpinR s110 mediumL s140 hairpinR s30",
), "sunset", "few", "islands", lanes=(4, 3, 3), hills=6, heights=(0, 14, 34, 0), tunnels=(0, 1, 0), gorges=((), (), ("concrete",)), marks="american")

track("1.2", [
    sec("asphalt", "grass", [
        ("Araucaria pine", "stone_pine", S(40, 11, 70)),
        ("Brazilian wooden farmhouse", x("house", w=9, d=7, wall="4a90a0", roof="8a3a2c", trim="f4f4f0"), S(8, 18, 55, own=False)),
        ("Santa Catarina highland cattle fence", x("wall", length=14, h=1.5, stone="7a8a64"), R(16, 9, "B")),
    ], "hill|", 26,
        "stone_pine*2 jungle_tree fern latin_white farmhouse cows wood_fence hay_bales bush field_hands"),
    sec("asphalt", "rock", [
        ("Serra road hairpins", x("switchbacks"), F(150, "L", 0.55)),
        ("Road waterfall", x("waterfall", h=34, w=4, seed=2), M(0.55, 26, "L")),
        ("Coati", x("quadruped", colour="7a4a2c", h=0.5, neck=0.3, tail="up", snout=1.3, n=4, spread=2), S(6, 9, 14)),
    ], "cliff|drop", 40,
        "jungle_tree*2 fern_tree fern banana boulders_moss iron_lamps", strata=("4a4a44", "5a5a50", "3c4a30"), cliff=(20, 46)),
    sec("wet_asphalt", "moss", [
        ("Rio do Rastro lookout", x("viewing_deck", rust="8a7a68"), M(0.35, 16, "R")),
        ("Plateau wind turbines", x("turbine", h=60), F(130, "L", 0.5, every=3)),
        ("Curitiba-style roadside chapel", x("church", w=5, d=8, h=4, towers=1, tower_h=7, top="spire"), M(0.75, 17, "R")),
    ], "|drop", 18,
        "grass_green bush boulders latin_white dry_wall wood_fence cows wind_turbine"),
], "sprint", (
    "s500 sweeperR s130 closingR s260 mediumL s280 kinkL s420",
    "stack8R s390 squareR s160",
    "hairpinL s800 omegaR s270 mediumR s220 hairpinL s500",
), "night", "broken", "forest", lanes=(3, 2, 3), hills=8, heights=(0, 40, 270, 330), gorges=(("concrete",), ("concrete",), ("stone",)), marks="american", effect="fireflies", season="autumn")

track("1.3", [
    sec("sand", "sand", [
        ("Preguicas lighthouse", x("tower", h=35, r=3.2, wall="f4f4f0", top="lantern", roof="20242a", band="20242a"), M(0.6, 34, "L")),
        ("Buriti palm", x("palm", h=16, kind="fan", leaf="4a8a34"), S(40, 11, 60, "R")),
        ("Palm-thatched hut", x("open_hut"), R(70, 15, "R")),
    ], "lake|", 3,
        "fan_palm*2 coconut_palm reeds dune_grass palm_shelter thatch_hut rowing_boats canoes goats herons", water=("2c7a6a", "6aa890")),
    sec("sand", "white", [
        ("White dune field", x("dune", r=55, h=22, colour="f6f2e6"), S(9, 60, 200)),
        ("Rain lagoon", x("pool", w=40, d=24, water="18b0b8", rim="f0e8d0"), S(8, 14, 60)),
        ("Toyota sand truck", x("bench_truck"), M(0.4, 11, "R")),
    ], "|lake", 5,
        "dune*2 dune_grass coconut_palm pickup strollers boulders_sand palm_shelter"),
    sec("wet_sand", "sand", [
        ("Kite surfer", x("kite"), S(12, 16, 50, "L")),
        ("Jangada fishing boat", x("boat", l=7, kind="raft", hull="c89058", sail="f4f0e0"), S(10, 12, 26, "L")),
        ("Beach goat", x("quadruped", colour="f0e8dc", h=0.65, neck=0.35, horns="6a5a4a", patch="8a5a3a", n=5), S(8, 11, 24, "R")),
    ], "sea|", 4,
        "coconut_palm*2 fan_palm dune_grass palm_shelter fishing_boats goats gulls parasols thatch_hut"),
], "sprint", (
    "s700 sweeperL s740 kinkL s730",
    "s180 sweeperR s160 closingL s900 mediumR s450",
    "hairpinL s1100 kinkR s130 sweeperR s810",
), "noon", "few", "dunes", lanes=(4, 5, 4), hills=3, gorges=(("wood",), (), ()))

# ---------------------------------------------------------------- Bolivia
track("2.1", [
    sec("dirt", "dry", [
        ("Rusted steam locomotive", x("dead_locomotive"), R(150, 14, "B", own=True)),
        ("Colchani salt brick house", x("salt_house"), R(45, 18, "R", own=True)),
        ("Llama", x("quadruped", colour="ece4d4", h=1.1, neck=0.8, patch="8a5a30", ears=0.05, n=5), S(9, 11, 40)),
    ], "|", 3,
        "grass_gold bush_dry boulders adobe adobe_pale llamas rusty_wreck drums camp race_flags wire_poles"),
    sec("salt", "salt", [
        ("Dakar salt monument", x("salt_monument"), M(0.3, 15, "R")),
        ("Flags plaza", x("flag_island"), M(0.55, 13, "L")),
        ("Tunupa volcano", x("mountain", r=130, h=75, kind="volcano", bands=("8a5038", "a86038", "7a4430"), cap="c89870"), F(360, "R", 0.6)),
    ], "|", 0,
        "salt_mounds*2 pickup race_flags camp strollers cairns", high="c8c0b8"),
    sec("salt", "salt", [
        ("Giant cardon cactus", x("cactus", h=8, kind="cardon", green="4a7440"), S(30, 12, 40, "R")),
        ("Incahuasi rock island", x("cactus_hill"), F(110, "R", 0.5)),
        ("Salt hexagons and mounds", x("mounds", n=14, r=0.9, h=0.9, spread=16), R(50, 11, "L")),
    ], "|", 0,
        "salt_mounds*2 saguaro boulders camp pickup"),
], "long", (
    "s1100 hairpinR s110",
    "s600 kinkL s430 mediumR s60",
    "s500 carouselR s110 squareL s30",
), "dawn", "clear", "cones", lanes=(4, 5, 5), hills=1)

track("2.2", [
    sec("asphalt", "rock", [
        ("Andean market stall", x("stall", n=3, cloth=("2060c0",)), R(130, 12)),
        ("Andean alpaca", x("quadruped", colour="f0e8dc", h=0.95, neck=0.75, body=1.1, ears=0.04, n=4), S(8, 11, 35)),
        ("La Cumbre Christ statue", x("figure", h=8, stone="f4f4f0", plinth=4, pose="open"), M(0.5, 20, "R")),
    ], "cliff|lake", 24,
        "boulders*2 grass_gold bush_dry adobe llamas snow_drift market", strata=("4a4a4c", "e8eef4", "5a5a5c"), water=("2c4a6a", "5a7a8a")),
    sec("gravel", "lush", [
        ("Roadside memorial crosses", x("crosses", n=4), R(75, 8, "R", own=True)),
        ("Waterfall over the road", x("waterfall", h=40, w=5, seed=3), M(0.6, 17, "L")),
        ("Death Road ledge", x("cliff_road"), F(120, "L", 0.4)),
    ], "cliff|drop", 40,
        "jungle_tree*2 fern_tree fern banana boulders_moss white_crosses"),
    sec("mud", "jungle", [
        ("Banana plants", x("banana"), S(60, 10, 40)),
        ("Rope suspension bridge", x("span_bridge", length=44, h=12, style="rope", colour="8a6a44", deck="7a5a38"), M(0.5, 34, "R")),
        ("Coroico village houses", x("hill_village"), F(110, "L", 0.5)),
    ], "|drop", 20,
        "jungle_tree banana*2 fan_leaf_palm fern latin_yellow latin_green thatch_hut goats field_hands", water=("5a7a50", "8a9a6a")),
], "sprint", (
    "s350 closingL s100 mediumR s590 hairpinL s370 doubleR s340",
    "squareL s330 mediumL s130 chicaneR s140 doubleR s330 hairpinL s240 squareR s210 mediumL s370",
    "stack4R s160 omegaR s170 mediumR s50 closingL s280",
), "mist", "overcast", "alps", lanes=(3, 2, 2), hills=6, heights=(330, 230, 90, 0), tunnels=(1, 0, 0), gorges=(("concrete",), ("wood",), ("wood",)))

track("2.3", [
    sec("gravel", "tan", [
        ("Arbol de Piedra", x("stone_tree", h=7), M(0.4, 16, "R")),
        ("Vicuna", x("quadruped", colour="c89858", h=0.95, neck=0.85, belly="f4ece0", body=0.85, ears=0.04, n=5), S(10, 12, 50)),
        ("Paja brava grass tufts", x("tuft", r=0.55, h=0.7, colour="d8b848", n=14), S(150, 9.5, 60)),
    ], "|", 8,
        "grass_gold*2 bush_dry boulders_red hoodoo llamas slate_stacks"),
    sec("gravel", "redearth", [
        ("James flamingo", x("bird", colour="f4a8b0", h=1.1, n=14, spread=6), S(14, 14, 40, "L")),
        ("Laguna Colorada borax islands", x("mounds", n=7, r=5, h=1.2, colour="f4f2ee", spread=22), S(10, 26, 90, "L")),
        ("Altiplano volcano", x("mountain", r=120, h=80, kind="cone", bands=("8a5a40", "7a5040"), cap="f0f4f8"), F(340, "R", 0.5)),
    ], "lake|", 6,
        "grass_gold*2 salt_mounds boulders_red llamas flamingos pickup", water=("b03828", "d8684c")),
    sec("dirt", "ochre", [
        ("Sol de Manana geysers", x("steam", h=14, r=1.1, vent="c89838", n=4, spread=9), S(10, 14, 55)),
        ("Adobe refuge", x("house", w=10, d=6, h=2.6, wall="b08058", roof="a8a090", style="gable"), M(0.5, 20, "R")),
        ("Thermal pool", x("pool", w=12, d=9, water="70c0b0", rim="8a7a6a"), M(0.75, 14, "R")),
    ], "|", 10,
        "boulders_sand*2 grass_gold steam_vent adobe pickup hoodoo"),
], "regular", (
    "s350 sweeperR s130",
    "carouselR s120 squareL s120 kinkL s30",
    "closingR s50 mediumR s80",
), "golden", "few", "cones", lanes=(3, 4, 3), hills=9, heights=(0, 20, 10, 0))

# ---------------------------------------------------------------- Argentina
track("3.1", [
    sec("cobbles", "tan", [
        ("Hill of Seven Colours", x("stripes", r=130, h=60), F(230, "L", 0.5)),
        ("Purmamarca adobe church", x("church", w=7, d=12, h=5, towers=1, tower_h=10, wall="f8f4ea", roof="a86a40"), M(0.5, 15, "R")),
        ("Textile market stall", x("stall", n=4, cloth=("c02860", "e88020", "208060", "d0b030"), goods=("c02860", "e88020", "3060a0")), R(70, 11)),
    ], "|", 10,
        "town adobe adobe_pale latin_white saguaro poplar market llamas earth_wall strollers striped_ridge"),
    sec("asphalt", "redsand", [
        ("Pucara de Tilcara", x("pucara"), M(0.5, 30, "L")),
        ("Cardon cactus", x("cactus", h=6.5, kind="cardon"), S(70, 11, 70)),
        ("Painter's Palette mountains", x("mountain", r=110, h=48, kind="mesa", bands=("a84830", "e8d0b0", "b85838", "e0c098")), F(250, "R", 0.4, every=2)),
    ], "|", 14,
        "saguaro*2 prickly_pear bush_dry boulders_red adobe striped_ridge goats dry_wall"),
    sec("cobbles", "tan", [
        ("Independence Monument", x("victory_stairs"), M(0.45, 14, "L")),
        ("Hornocal mountain", x("stripes", r=150, h=85, colours=("c05a3c", "e8b850", "8a9a5a", "f0e0c0", "8a4a7a", "d87838")), F(290, "R", 0.5)),
        ("Humahuaca bell tower", x("tower", h=15, r=2.2, wall="f0e8d8", top="clock", roof="b08040", sides=4), M(0.7, 14, "R")),
    ], "|", 12,
        "town adobe adobe_pale saguaro poplar clay_pots strollers striped_ridge earth_wall"),
], "regular", (
    "s200 squareR s140 squareR s150 chicaneR s120",
    "s350 sweeperR s130",
    "squareR s70 doubleR s140 squareL s100",
), "morning", "few", "mesa", lanes=(2, 3, 2), hills=7, heights=(0, 24, 46, 0))

track("3.2", [
    sec("asphalt", "steppe", [
        ("Gaucho estancia house", x("house", w=12, d=7, wall="f4f2ea", roof="b03028", trim="6a3028"), M(0.4, 24, "R")),
        ("Guanaco", x("quadruped", colour="c08850", h=1.1, neck=0.8, belly="f0e8dc", head="6a6460", ears=0.05, n=6), S(10, 12, 60)),
        ("Lago Argentino shore", x("tuft", r=0.7, h=0.8, colour="d8b858", n=16), S(140, 9.5, 60)),
    ], "|lake", 8,
        "grass_gold*2 poplar bush_dry ranch_fence horses farmhouse boulders sheep", water=("3aa8b0", "88d0d0")),
    sec("gravel", "autumn", [
        ("Lenga beech tree", x("tree", h=14, r=3.4, leaf="d05a20", trunk="6a5a50"), S(90, 10.5, 70)),
        ("Andean condor", x("bird", kind="flyer", colour="20201e", wing="20201e", h=2.6, y=14, n=3, spread=14), S(4, 14, 40)),
        ("Glacier tour catamaran", x("boat", l=24, kind="yacht", hull="f0f0f0", water="3a90a0"), M(0.6, 44, "R")),
    ], "|lake", 14,
        "maple_orange*2 maple_red beech bush_red fern crows wood_fence boulders_moss", water=("2a8aa0", "70c0cc")),
    sec("wet_asphalt", "rock", [
        ("Perito Moreno ice wall", x("glacier_wall"), F(120, "R", 0.5, every=4)),
        ("Steel viewing walkways", x("boardwalk", length=22, w=2.4, h=2.4, wood="8a9298", rail="6a7278"), R(27, 13, "R", own=True)),
        ("Floating icebergs", x("icebergs", n=5, clear=True, ash=None), S(20, 24, 70, "R")),
    ], "|lake", 12,
        "beech*2 maple_red fern bush boulders strollers white_fence", water=("5a8a98", "b0d8e0")),
], "sprint", (
    "s900 kinkR s700 sweeperR s570",
    "essesR s340 closingL s190 mediumR s500 openingR s300",
    "carouselL s190 hairpinR s150 sweeperR s250 closingL s690",
), "overcast", "broken", "alps", lanes=(3, 3, 2), hills=8, heights=(0, 40, 90, 50), gorges=(("steel",), ("wood",), ("stone",)), season="autumn")

track("3.3", [
    sec("cobbles", "grass", [
        ("Bariloche Civic Centre", [("house", dict(w=18, d=9, h=7, floors=2, wall="7a756c", roof="4a3424", style="steep")),
          ("tower", dict(h=12, r=2.4, wall="5a3a24", top="pyramid", roof="3a2a1c", sides=4, at=(10, 0, 0)))], M(0.45, 18, "L")),
        ("San Bernardo dog", x("quadruped", colour="a85a28", h=0.85, neck=0.3, patch="f4f0e8", body=1.2, n=2), S(6, 10, 20)),
        ("Bariloche Cathedral", x("church", w=10, d=18, h=10, towers=1, tower_h=22, top="spire", wall="d8d0c0", roof="6a7078"), M(0.75, 26, "R")),
    ], "|lake", 8,
        "chalet*2 log_cabin spruce maple_red iron_lamps market strollers lupins town"),
    sec("asphalt", "pine", [
        ("Llao Llao Hotel", [("block", dict(w=28, d=11, h=12, wall="8a6848", roof="3a6a4a", floors=3)),
          ("house", dict(w=12, d=10, h=12, floors=3, wall="7a7468", roof="3a6a4a", style="steep", at=(-16, 0, 1)))], M(0.5, 34, "L")),
        ("San Eduardo chapel", x("church", w=5, d=8, h=4, towers=0, wall="7a5434", roof="4a2c1c"), M(0.75, 16, "R")),
        ("Patagonian cypress", x("tree", shape="conifer", h=20, r=2.8, leaf="1c4a32"), S(70, 11, 70)),
    ], "hill|lake", 20,
        "pine_tall*2 spruce maple_orange fern chalet boulders_moss log_pile rowing_boats", water=("103a70", "2a68a0")),
    sec("gravel", "snow", [
        ("Cerro Catedral ski lift", x("cable_car", chairs=True), R(70, 20, "R", own=True)),
        ("Alpine wooden chalet", x("house", w=9, d=8, h=3, floors=1, wall="7a4a28", roof="eef2f6", style="steep"), S(9, 14, 50, "L", own=False)),
        ("Cerro Tronador peak", x("mountain", r=190, h=130, kind="ridge", bands=("5a5650", "787470", "e8eef4"), cap="ffffff"), F(360, "R", 0.5)),
    ], "cliff|", 26,
        "snow_pine*2 maple_red bush_snow boulders_snow chalet_snow snow_wall log_pile snow_crag", strata=("5a5a60", "e8eef4", "68686e"), snow="eef4fa"),
], "regular", (
    "s250 squareL s70 squareR s80 kinkR s210",
    "omegaR s170 mediumL s90",
    "hairpinR s50 mediumL s160 hairpinR s70",
), "morning", "broken", "alps", lanes=(3, 3, 2), hills=9, heights=(0, 30, 60, 0), tunnels=(0, 1, 0), season="winter")

# ---------------------------------------------------------------- United States
track("4.1", [
    sec("asphalt", "sand", [
        ("Art Deco hotel", x("deco_hotel"), R(34, 20, "L", own=True)),
        ("Lifeguard tower", x("lifeguard_hut"), R(130, 15, "R", own=True)),
        ("Royal palm", "royal_palm", R(11, 9.5, "B")),
    ], "|sea", 1,
        "royal_palm*2 coconut_palm deco_rose deco_mint deco_lemon deco_lilac town parasols surfboards parked_classic neon_posts bathers yacht"),
    sec("asphalt", "grass", [
        ("Cruise ship", x("boat", l=110, kind="cruise", hull="f4f4f8", trim="f4f4f8"), F(210, "R", 0.5)),
        ("Luxury yacht", x("boat", l=20, kind="yacht", hull="f4f4f4", n=3, spread=14), S(8, 20, 60, "R")),
        ("MacArthur Causeway", x("causeway"), M(0.5, 60, "L")),
    ], "lake|lake", 1,
        "royal_palm*2 coconut_palm bush yacht white_sails gulls street_lamps", water=("1aa8b8", "70d8d8")),
    sec("asphalt", "city", [
        ("Freedom Tower", x("freedom_tower"), M(0.4, 26, "R")),
        ("Miami Metromover", x("raised_tram"), M(0.6, 16, "L")),
        ("Miami skyline", x("skyline"), F(150, "R", 0.6, own=False)),
    ], "|", 1,
        "town glass_tower stone_tower neon_tower neon_tower_teal office royal_palm hoarding_retro neon_posts parked_car strollers bulb_arch"),
], "regular", (
    "s450 squareR s60 squareR s210",
    "s650 kinkL s140",
    "squareR s100 squareR s80 chicaneR s230",
), "neon", "few", "skyline", lanes=(4, 5, 4), hills=1, gorges=((), ("concrete",), ()), marks="neon")

track("4.2", [
    sec("asphalt", "redsand", [
        ("Old gas station", x("gas_station"), M(0.3, 16, "R")),
        ("Water tower", x("water_tank"), M(0.55, 19, "L")),
        ("Freight train", x("train", cars=7, kind="diesel", colour="d86820", trim="e8a040"), M(0.75, 48, "R")),
    ], "|", 3,
        "saguaro sagebrush*2 bush_dry general_store shack hoarding_retro parked_classic rusty_wreck wire_poles boulders_red butte"),
    sec("red_dirt", "redsand", [
        ("West and East Mitten Buttes", x("buttes"), F(230, "L", 0.45)),
        ("Merrick Butte", x("buttes", kind="merrick"), F(260, "R", 0.6)),
        ("Sagebrush", "sagebrush", S(170, 9.5, 70)),
    ], "|", 4,
        "sagebrush*2 grass_gold boulders_red*2 butte hoodoo horses ranch_fence"),
    sec("asphalt", "redsand", [
        ("Forrest Gump Point road", x("buttes", kind="mittens", h=50), F(380, "R", 0.5)),
        ("Roadside motel sign", x("motel_sign"), M(0.35, 12, "R")),
        ("Tumbleweed", "tumbleweed", S(50, 9, 26)),
    ], "|", 2,
        "sagebrush*2 bush_dry tumbleweed butte mesas wire_poles hoarding_retro shack crows"),
], "long", (
    "s800 sweeperR s130",
    "closingR s140 mediumR s100 carouselL s80",
    "s600 kinkR s160 hairpinR s150",
), "golden", "few", "mesa", lanes=(3, 4, 4), hills=4, marks="american")

track("4.3", [
    sec("asphalt", "pine", [
        ("Coast redwood", "redwood", S(90, 11, 60)),
        ("Roadside diner", [("house", dict(w=12, d=7, wall="8a6440", roof="4a5a40", window="c8e0e8", style="shed")),
          ("umbrellas", dict(n=3, spread=4, at=(0, 0, 6)))], M(0.55, 20, "R")),
        ("Wooden split-rail fence", x("fence", length=14, h=1.0, colour="8a7458"), R(15, 9, "B")),
    ], "|drop", 16,
        "redwood*2 pine_tall fern*2 log_cabin log_pile camp deer wood_fence boulders_moss"),
    sec("asphalt", "dry", [
        ("Bixby Creek Bridge", x("arch_bridge", n=1), M(0.35, 62, "R")),
        ("McWay Falls", x("waterfall", h=24, w=2.5, rock="8a7a60", seed=4), M(0.65, 40, "R")),
        ("Humpback whale", x("whale", length=15, kind="breach"), S(3, 55, 100, "R")),
    ], "cliff|sea", 24,
        "pine bush*2 pampas poppies boulders ranch_fence gulls parked_classic sea_rocks", strata=("8a7a5a", "9a8a68", "6a7a40")),
    sec("asphalt", "steppe", [
        ("Point Sur lighthouse", [("boulder", dict(r=22, colour="8a806c", squash=0.55, n=1)),
          ("tower", dict(h=12, r=2.6, wall="c8bca8", top="lantern", roof="a03028", at=(0, 20, 0)))], M(0.5, 70, "R")),
        ("California condor", x("bird", kind="flyer", colour="181816", wing="181816", beak="d86a6a", h=3, y=12, n=4, spread=12), S(4, 12, 40)),
        ("Monterey cypress", x("tree", shape="flat", h=10, r=5, leaf="2c5034", trunk="5a4a3a"), S(24, 12, 40, "R")),
    ], "hill|sea", 14,
        "cypress pine grass_gold*2 pampas cows wood_fence boulders sea_rocks farmhouse"),
], "sprint", (
    "s250 mediumR s180 omegaL s160 essesL s320 closingR s320",
    "sweeperL s600 closingL s270 sweeperR s180 mediumR s220",
    "sweeperR s280 carouselL s170 closingR s280 sweeperL s260",
), "mist", "broken", "sea", lanes=(3, 3, 3), hills=13, heights=(40, 70, 20, 50), gorges=(("concrete",), ("concrete",), ("concrete",)), marks="american")

# ---------------------------------------------------------------- Mexico
track("5.1", [
    sec("cobbles", "paved", [
        ("Guanajuato road tunnel", x("road_tunnel"), A(0.45)),
        ("Alley of the Kiss", x("kiss_alley"), M(0.7, 14, "R")),
        ("Coloured hillside houses", x("hill_village"), F(90, "L", 0.45, every=2)),
    ], "|", 14,
        "town latin_yellow latin_red latin_blue latin_green citrus bougainvillea market iron_lamps strollers bunting"),
    sec("cobbles", "paved", [
        ("Basilica of Guanajuato", x("basilica"), M(0.3, 24, "R")),
        ("Juarez Theatre", x("theatre"), M(0.55, 17, "L")),
        ("University of Guanajuato stairway", x("university"), M(0.8, 14, "R")),
    ], "|", 10,
        "town latin_yellow latin_red latin_white latin_green citrus fruit_stand iron_lamps crowd paper_flags doves"),
    sec("asphalt", "dry", [
        ("El Pipila statue", x("torch_giant"), M(0.6, 45, "L")),
        ("Papel picado banners", x("papel"), A(0.3, every=4, own=False)),
        ("Mariachi band", x("mariachi"), M(0.45, 10, "R", own=False)),
    ], "|drop", 22,
        "prickly_pear saguaro bush_dry latin_yellow latin_blue latin_red dry_wall bougainvillea clay_pots"),
], "short", (
    "s260 squareR s30 mediumR s150",
    "squareL s80 hairpinR s200 squareL s80",
    "doubleR s50 squareR s130",
), "dusk", "few", "hills", lanes=(2, 3, 2), hills=7, heights=(0, 18, 40, 0), tunnels=(1, 1, 0), marks="mexican")

track("5.2", [
    sec("cobbles", "paved", [
        ("Santo Domingo church", x("church", w=14, d=22, h=11, towers=2, tower_h=20, top="dome", wall="d8c49a", roof="c8a060"), M(0.3, 24, "R")),
        ("Monte Alban pyramids", [("pyramid", dict(base=34, h=12, stepped=4, stone="b0a084", stairs=True)),
          ("pyramid", dict(base=18, h=7, stepped=3, stone="b0a084", at=(30, 0, 6)))], F(90, "L", 0.65)),
        ("Oaxaca painted house", "latin_red", R(16, 13, "B", own=False)),
    ], "|", 8,
        "town latin_red latin_blue latin_yellow latin_green citrus agave bougainvillea market strollers paper_flags iron_lamps"),
    sec("red_dirt", "redearth", [
        ("Blue agave field", "agave_rows", R(14, 10, "B")),
        ("Mezcal distillery oven", x("mezcal_yard"), M(0.5, 15, "R")),
        ("Organ pipe cactus", x("organ_pipe"), S(60, 14, 60)),
    ], "|", 16,
        "agave_rows*2 agave prickly_pear bush_dry adobe field_hands dry_wall boulders_red wine_barrels"),
    sec("gravel", "tan", [
        ("Petrified waterfall", x("petrified_falls"), M(0.5, 40, "R")),
        ("Cliff-edge pool", x("edge_pool"), S(6, 11, 26, "R", own=True)),
        ("Mexican burro", x("quadruped", colour="8a847c", h=1.0, neck=0.45, ears=0.14, belly="d8d0c4", packs="a05030", n=2), S(6, 10, 22, "L")),
    ], "cliff|drop", 22,
        "prickly_pear*2 saguaro agave bush_dry boulders_sand goats dry_wall", strata=("b8946a", "a8845c", "c8a87c")),
], "regular", (
    "s200 squareR s40 chicaneR s170 squareL s190",
    "stack3R s220",
    "sweeperR s120 mediumR s30",
), "golden", "few", "hills", lanes=(3, 3, 2), hills=9, heights=(0, 20, 80, 0))

track("5.3", [
    sec("dirt", "pine", [
        ("Creel railway station", x("house", w=12, d=6, wall="d8b060", roof="8a2c20", trim="f4f0e0"), M(0.35, 16, "R")),
        ("Balancing rock", x("knob_stones"), M(0.65, 20, "L")),
        ("Mexican pine", "pine_tall", S(90, 11, 70)),
    ], "|", 14,
        "pine_tall*2 oak fern log_cabin hoodoo log_pile horses wood_fence boulders_red"),
    sec("gravel", "dry", [
        ("El Chepe train", x("train", cars=5, kind="diesel", colour="2c6a4a", trim="c83028"), M(0.3, 28, "R")),
        ("Chepe railway bridge", x("arches", n=6, span=12, h=22, thick=2.4, depth=4, stone="b0a89c", deck="6a6058"), M(0.55, 46, "R")),
        ("Divisadero lookout", x("boardwalk", length=12, w=5, h=1.0, wood="b08a60", rail="30343a"), M(0.8, 12, "R")),
    ], "cliff|drop", 26,
        "pine*2 oak bush_dry boulders_red ranch_fence market goats"),
    sec("lava_gravel", "earth", [
        ("Copper Canyon walls", x("canyon_vista"), F(120, "L", 0.5)),
        ("ZipRider cable car", x("cable_car", h=26, span=80, cabin="d03028", cabins=1), M(0.5, 40, "R")),
        ("Urique mission church", x("church", w=7, d=11, h=6, towers=1, tower_h=12, top="dome", wall="b06a48", roof="8a4a30"), M(0.75, 17, "R")),
    ], "cliff|lake", 24,
        "fan_palm prickly_pear*2 saguaro bush_dry adobe boulders_red goats citrus dry_wall", strata=("7a6a48", "a88a58", "5a6a38"), water=("2a6a60", "60a090"), cliff=(18, 44)),
], "sprint", (
    "s600 sweeperR s220 kinkR s500 essesR s160 squareR s200",
    "closingL s420 mediumR s190 closingL s200 hairpinR s730",
    "stack6R s140 squareR s390 mediumL s420",
), "noon", "few", "mesa", lanes=(3, 3, 2), hills=8, heights=(330, 300, 200, 0), tunnels=(0, 1, 0), gorges=((), ("wood",), ("stone",)))

# ---------------------------------------------------------------- Italy
track("6.1", [
    sec("asphalt", "grass", [
        ("Positano houses", x("hill_village"), F(80, "L", 0.45, every=3)),
        ("Santa Maria Assunta dome", x("tiled_dome"), M(0.55, 22, "R")),
        ("Vespa scooter", x("scooter"), M(0.25, 10, "R", own=False, turn=1.57)),
    ], "hill|sea", 24,
        "medit_rose medit_cream medit_ochre town stone_pine citrus bougainvillea*2 scooters market yacht white_sails iron_lamps"),
    sec("asphalt", "rock", [
        ("Saracen watchtower", x("tower", h=15, r=4, wall="b8a078", top="battlement", sides=10), M(0.4, 18, "R")),
        ("Lemon pergola", x("lemon_pergola"), R(30, 12, "L")),
        ("Gozzo fishing boat", x("boat", l=6, kind="fishing", hull="2a6ab0", trim="f4f4f4", n=3, spread=8), S(10, 26, 70, "R")),
    ], "cliff|sea", 20,
        "citrus*2 cypress stone_pine bougainvillea dry_wall white_wall medit_cream boulders fishing_boats", strata=("c8bca8", "b8ac98", "d8ccb8")),
    sec("cobbles", "paved", [
        ("Amalfi Cathedral", x("striped_cathedral"), M(0.45, 14, "L")),
        ("Majolica bell tower", x("majolica_tower"), M(0.6, 13, "L")),
        ("Ceramic shop stall", x("ceramics"), R(55, 11, "R", own=False)),
    ], "|sea", 4,
        "medit_cream medit_ochre medit_rose town stone_pine citrus deck_parasols strollers fruit_stand fishing_boats iron_lamps doves"),
], "regular", (
    "s150 hairpinR s40 squareL s100 mediumR s230",
    "closingR s150 doubleL s100",
    "squareR s190 hairpinR s50 chicaneR s120",
), "noon", "few", "sea", lanes=(2, 2, 3), hills=8, heights=(0, 60, 20, 0), tunnels=(0, 1, 0), gorges=((), ("stone",), ()), marks="european")

track("6.2", [
    sec("asphalt", "pine", [
        ("European larch", "larch_gold", S(90, 11, 70)),
        ("Alpine wooden barn", x("house", w=10, d=7, h=4, wall="6a4428", roof="4a3020", stilts=1.0, window="2a2018"), S(8, 18, 50, own=False)),
        ("Trafoi village church", x("church", w=8, d=12, h=6, towers=1, tower_h=16, top="spire", wall="f8f6f0", roof="6a3428"), M(0.6, 20, "R")),
    ], "hill|lake", 26,
        "larch_gold*2 spruce fern chalet barn_red cows wood_fence hay_bales boulders", water=("6aa8b0", "b0d8d8")),
    sec("asphalt", "rock", [
        ("Stelvio hairpins", x("switchbacks"), F(140, "L", 0.5)),
        ("Hairpin number sign", x("number_sign"), R(120, 8.4, "R", own=True)),
        ("Road cyclist", x("cyclist", n=2), S(7, 8.4, 9, "R")),
    ], "cliff|drop", 46,
        "larch_gold spruce boulders*2 grass_green dry_wall snow_crag pickup", strata=("6a645c", "7a746a", "5a564e"), cliff=(14, 34)),
    sec("asphalt", "snow", [
        ("Summit hotels and stalls", [("block", dict(w=16, d=9, h=14, wall="e8e0d0", roof="6a5a50", floors=4)),
          ("block", dict(w=12, d=9, h=11, wall="c88a60", roof="6a5a50", floors=3, at=(17, 0, 1))),
          ("stall", dict(n=3, at=(4, 0, 9)))], M(0.5, 22, "L")),
        ("Ortler peak", x("peaks"), F(380, "R", 0.4)),
        ("Brown Swiss cow", "dairy_cows", S(8, 12, 35)),
    ], "|", 18,
        "snow_pine bush_snow*2 boulders_snow*2 snow_poles snow_wall chalet_snow snow_crag snow_peaks", snow="eef4fa"),
], "sprint", (
    "s400 closingL s520 sweeperR s140 stack2R s370",
    "stack9R s360",
    "stack2L s490 mediumL s500 hairpinL s200 closingR s380",
), "afternoon", "few", "alps", lanes=(3, 2, 3), hills=6, heights=(0, 90, 310, 420), gorges=(("stone",), ("stone",), ()), marks="european")

track("6.3", [
    sec("gravel", "dry", [
        ("Gravina suspension bridge", x("span_bridge", length=60, h=14, style="rope", colour="9aa0a6", deck="8a9096"), M(0.35, 34, "R")),
        ("Rock cave church", x("rock_facade"), M(0.6, 20, "L")),
        ("Prickly pear cactus", x("cactus", h=2.2, kind="prickly", green="5a8a4a"), S(80, 9.5, 45)),
    ], "|drop", 22,
        "olive*2 cypress prickly_pear bush_dry poppies dry_wall goats boulders_sand"),
    sec("cobbles", "tan", [
        ("Sassi houses", x("hill_village"), F(80, "L", 0.45, every=3)),
        ("Santa Maria de Idris", [("boulder", dict(r=9, colour="c8a874", squash=1.1, n=1)),
          ("house", dict(w=5, d=3, h=3.4, wall="d8bc8a", roof="b89460", at=(0, 0, 8))),
          ("crosses", dict(n=1, h=2.4, colour="3a342c", at=(0, 18, 0)))], M(0.5, 30, "R")),
        ("Ape three-wheeler", x("three_wheeler"), M(0.75, 11, "R", own=False, turn=1.57)),
    ], "|", 16,
        "town medit_cream medit_ochre white_cube olive prickly_pear clay_pots iron_lamps strollers scooters dry_wall"),
    sec("stone_slab", "paved", [
        ("Matera Cathedral", x("rose_cathedral"), M(0.4, 24, "L")),
        ("Stone fountain", x("wall_fountain"), M(0.65, 12, "R")),
        ("Iron street lantern", x("wall_lantern"), R(16, 9.2, "B")),
    ], "|drop", 8,
        "town medit_cream medit_ochre olive cypress bougainvillea fruit_stand strollers iron_lamps deck_parasols"),
], "short", (
    "s200 mediumR s210 squareR s30",
    "squareR s80 chicaneR s100 hairpinL s150",
    "squareR s140 doubleR s50",
), "golden", "few", "low", lanes=(2, 2, 2), hills=7, heights=(0, 40, 75, 0), tunnels=(0, 1, 0), marks="european")

# ---------------------------------------------------------------- Norway
track("7.1", [
    sec("wet_asphalt", "rock", [
        ("Red rorbu cabin", x("house", w=6, d=5, wall="b02c24", roof="3a3c40", stilts=1.8, trim="f4f4f0", window="e8e8f0"), R(17, 15, "R", own=True)),
        ("Cod drying rack", x("cod_rack"), R(45, 14, "L", own=True)),
        ("Fishing boat", x("boat", l=11, kind="fishing", hull="2a4a7a", n=2, spread=7), S(9, 30, 60, "R")),
    ], "|sea", 3,
        "nordic_red*2 nordic_white birch grass_green boulders rowing_boats fishing_boats sea_rocks drums street_lamps"),
    sec("asphalt", "moss", [
        ("Fredvang bridge", x("hump_bridge"), M(0.3, 50, "L")),
        ("Reinebringen peaks", x("peaks"), F(240, "R", 0.55)),
        ("White-tailed eagle", x("bird", kind="flyer", colour="5a3c28", wing="4a3020", beak="e8c020", h=2.4, y=11, n=3, spread=12), S(4, 12, 40)),
    ], "sea|cliff", 14,
        "birch grass_green*2 heather boulders*2 nordic_red crag gulls sea_rocks", strata=("4a4a4c", "5a5a5c", "3a4438")),
    sec("snow", "snow", [
        ("Flakstad church", x("church", w=9, d=14, h=7, towers=1, tower_h=14, top="onion", wall="a02c24", roof="2c3036"), M(0.45, 20, "L")),
        ("Lofoten lighthouse", x("tower", h=10, r=1.8, wall="f4f4f0", top="lantern", roof="c03028", band="c03028"), M(0.65, 16, "R")),
        ("Aurora borealis", x("aurora", w=280, h=70, y=90, colour="48f0a8"), F(280, "L", 0.5, every=2)),
    ], "hill|sea", 10,
        "snow_pine frost_tree bush_snow*2 boulders_snow nordic_red nordic_ochre snow_drift snow_poles", snow="e8f0f8"),
], "regular", (
    "s250 sweeperR s30 squareR s110",
    "kinkR s380 mediumL s260",
    "hairpinR s320 mediumR s100",
), "aurora", "none", "fjord", lanes=(3, 3, 3), hills=5, heights=(0, 16, 24, 0), tunnels=(0, 0, 1), gorges=((), ("concrete",), ()), season="winter")

track("7.2", [
    sec("asphalt", "moss", [
        ("Norwegian boathouse", x("boathouse"), R(110, 16, "R")),
        ("Kvernes stave church", x("stave_church", h=20, wall="6a2c1c"), M(0.55, 24, "L")),
        ("Grey seal", x("seals"), S(8, 14, 34, "R")),
    ], "|sea", 5,
        "nordic_red nordic_white birch heather*2 boulders_moss*2 fishing_boats sea_rocks sheep wood_fence"),
    sec("wet_asphalt", "rock", [
        ("Storseisundet Bridge", x("hump_bridge"), M(0.5, 44, "R")),
        ("Storm waves", x("breaker"), S(16, 14, 34)),
        ("Fishing walkway", x("boardwalk", length=20, w=2.2, h=1.0, wood="8a9298", rail="6a7278"), R(30, 11, "L")),
    ], "sea|sea", 4,
        "heather*2 grass_green boulders*2 sea_rocks*2 gulls cargo_ship", water=("1c3c54", "6a8a9a")),
    sec("asphalt", "moss", [
        ("Eldhusoya viewpoint path", x("walkway_loop"), M(0.4, 16, "R")),
        ("Sea navigation marker", x("sea_beacon"), R(150, 18, "L")),
        ("Herring gull", "gulls", S(10, 10, 40)),
    ], "sea|sea", 4,
        "heather*2 grass_green boulders_moss*2 sea_rocks gulls nordic_ochre lighthouse_stone"),
], "sprint", (
    "s500 sweeperR s560 doubleR s140 sweeperL s450",
    "s300 mediumR s350 sweeperR s180 kinkL s300 squareL s810",
    "kinkR s200 sweeperR s520 essesR s450 squareL s510",
), "storm", "storm", "fjord", lanes=(3, 3, 3), hills=8, heights=(0, 8, 2, 0), gorges=(("concrete",), ("concrete", "concrete"), ("concrete",)), effect="rain")

track("7.3", [
    sec("asphalt", "lush", [
        ("Turf-roof cabin", x("house", w=8, d=6, wall="7a5434", roof="5a8a34", style="turf", trim="f4f0e0"), S(10, 16, 50)),
        ("Troll warning sign", x("troll_sign"), R(220, 9.5, "R", own=True)),
        ("Norwegian goat", "goats", S(10, 10, 30)),
    ], "cliff|", 14,
        "birch*2 spruce fern turf_house nordic_red boulders_moss goats wood_fence camp", strata=("5a5c58", "6a6c66", "4a5c3c"), cliff=(30, 70)),
    sec("wet_asphalt", "rock", [
        ("Stigfossen waterfall", x("waterfall", h=70, w=10, rock="4a4e48", seed=5), M(0.45, 36, "L")),
        ("Stigfoss stone bridge", x("span_bridge", length=24, h=9, style="stone", colour="8a847a", deck="9a948a"), M(0.6, 26, "L")),
        ("Stone guard blocks", x("guard_stones"), R(21, 8.2, "R", own=True)),
    ], "cliff|drop", 44,
        "birch fern*2 grass_green boulders*2 boulders_moss waterfall", strata=("4a4c48", "5a5c56", "3c4a34"), cliff=(30, 76)),
    sec("gravel", "rock", [
        ("Trollstigen viewing platform", x("viewing_deck"), M(0.4, 18, "R")),
        ("Trollstigen visitor centre", x("angular_centre"), M(0.65, 26, "L")),
        ("Stone cairns", x("cairns"), R(24, 10, "B")),
    ], "|drop", 20,
        "heather grass_green*2 boulders*2 cairns snow_drift snow_crag", snow="eef4fa"),
], "sprint", (
    "s900 sweeperR s700 kinkR s570",
    "stack8R s640",
    "stack3R s390 sweeperL s660 mediumL s400",
), "overcast", "overcast", "fjord", lanes=(3, 2, 3), hills=7, heights=(0, 30, 230, 290), gorges=((), ("stone",), ()), effect="rain")

# ---------------------------------------------------------------- Iceland
track("8.1", [
    sec("asphalt", "lush", [
        ("Skogafoss", x("waterfall", h=55, w=18, rock="4a5440", seed=6), M(0.5, 30, "R")),
        ("Icelandic turf house", x("turf_houses"), M(0.75, 22, "R")),
        ("Icelandic horse", x("quadruped", colour="8a5028", h=1.25, neck=0.45, body=1.05, ears=0.02, mane="e8d8b0", patch="e8e0d0", n=4), S(8, 12, 40)),
    ], "cliff|", 14,
        "grass_green*2 heather boulders_moss ranch_fence turf_house sheep hay_bales nordic_white waterfall", strata=("3c5a30", "4a6a38", "56524a"), cliff=(24, 50)),
    sec("asphalt", "grass", [
        ("Vik church", x("church", w=6, d=9, h=4.5, towers=1, tower_h=9, top="spire", wall="f8f8f4", roof="c02c24"), M(0.5, 34, "L", height=9)),
        ("Nootka lupin field", "lupins", S(60, 9, 24)),
        ("Atlantic puffin", x("bird", kind="penguin", colour="202024", beak="e87020", h=0.55, n=8, spread=3), S(8, 10, 22)),
    ], "|", 20,
        "lupins*2 grass_green birch nordic_white nordic_red ranch_fence horses boulders_moss"),
    sec("ash", "black", [
        ("Basalt column cliff", x("hex_columns", w=16, h=14), R(18, 16, "L", own=True)),
        ("Reynisdrangar sea stacks", x("sea_needles"), F(150, "R", 0.55)),
        ("Sneaker waves", x("shore"), R(30, 17, "R")),
    ], "cliff|sea", 3,
        "dune_grass*2 basalt*2 boulders_black sea_rocks gulls", strata=("2e2c30", "3a383c", "242226"), water=("1c3448", "8aa8b8")),
], "sprint", (
    "s1000 sweeperR s800 kinkR s370",
    "closingR s300 squareL s410 mediumR s490 squareL s90 sweeperL s240",
    "s1300 sweeperR s470 kinkL s400",
), "overcast", "broken", "cones", lanes=(3, 3, 4), hills=8, heights=(0, 40, 0, 0), gorges=(("steel",), (), ()))

track("8.2", [
    sec("gravel", "dark", [
        ("Moss lava field", x("boulder", r=2.0, colour="7a9050", n=4, squash=0.6), S(120, 9.5, 60)),
        ("Icelandic sheep", "sheep", S(8, 10, 30)),
        ("Hof turf church", x("turf_church"), M(0.6, 16, "R")),
    ], "|", 6,
        "grass_green heather*2 boulders_moss*2 turf_house sheep cairns ranch_fence"),
    sec("asphalt", "dark", [
        ("Jokulsarlon suspension bridge", x("span_bridge", length=60, h=18, style="suspension", colour="6a8aa0", deck="5a6068"), M(0.35, 40, "L")),
        ("Lagoon icebergs", x("icebergs"), S(26, 22, 90, "R", own=True)),
        ("Amphibious tour boat", x("amphibious"), M(0.6, 15, "R", turn=1.57)),
    ], "|lake", 4,
        "grass_gold heather boulders_black*2 icebergs parked_car cairns", water=("4a7888", "a8d0dc")),
    sec("ice", "black", [
        ("Diamond Beach ice", x("icebergs", n=4, h=1.6, spread=6, ash=None, clear=True), S(70, 10, 34)),
        ("Harbour seal", x("seals", n=3, pale="c8c4bc"), S(6, 14, 30, "R")),
        ("Glacier tongue", x("glacier_wall", ash="3a3c40"), F(230, "L", 0.5, every=3)),
    ], "|sea", 8,
        "ice_blocks*2 boulders_black dune_grass icebergs sea_rocks gulls"),
], "regular", (
    "s500 squareR s40 kinkR s30 squareR s50",
    "s450 sweeperL s30",
    "hairpinR s80 sweeperR s80",
), "afternoon", "broken", "alps", lanes=(4, 3, 4), hills=4, gorges=((), ("steel",), ()))

track("8.3", [
    sec("lava_gravel", "black", [
        ("Hekla volcano", x("mountain", r=240, h=80, kind="ridge", bands=("2a2624", "4a3c34", "8a8a8c"), cap="f0f4f8"), F(360, "R", 0.5)),
        ("Super jeep", x("super_jeep"), M(0.4, 11, "R", turn=1.57)),
        ("Route F marker post", x("board", w=1.0, h=0.9, y=0.9, face="f0c020", lines=1), R(60, 8.4, "R", own=True)),
    ], "|", 12,
        "grass_gold boulders_black*2 cairns heather pickup sheep basalt"),
    sec("gravel", "moss", [
        ("River ford crossing", x("pool", w=30, d=12, water="8ab0b8", rim="6a6a64"), R(45, 9, "B", own=True)),
        ("Cotton grass", x("tuft", r=0.45, h=0.5, colour="f4f4ec", n=12), S(130, 9.5, 45)),
        ("Obsidian lava flow", x("boulder", r=3.0, colour="1c1a1c", n=5, squash=0.8), R(26, 15, "L", own=True)),
    ], "lake|lake", 8,
        "snow_grass*2 heather obsidian*2 boulders_moss cairns sheep"),
    sec("dirt", "ochre", [
        ("Rhyolite mountains", [("stripes", dict(r=100, h=55, colours=("d88838", "7a9a6a", "e8d8b0", "b85a38", "c8a848")))], F(200, "L", 0.45, every=2)),
        ("Mountain hut", [("house", dict(w=10, d=7, wall="7a5434", roof="c03028", style="steep")), ("tent", dict(n=4, kind="camp", colour="f0a020", trim="2a70b0", spread=8, at=(0, 0, 9)))], M(0.6, 26, "R")),
        ("Hot spring steam", x("steam", h=9, r=0.9, vent="d8c048", n=4, spread=7), S(9, 12, 40)),
    ], "|", 26,
        "heather*2 grass_green steam_vent*2 striped_ridge camp obsidian cairns"),
], "regular", (
    "s200 mediumL s50 hairpinR s130 kinkR s130",
    "chicaneR s200 essesR s170",
    "hairpinR s160 squareL s90 mediumR s80",
), "overcast", "few", "cones", lanes=(3, 3, 3), hills=11, heights=(0, 30, 70, 0))

# ---------------------------------------------------------------- Montenegro
track("9.1", [
    sec("cobbles", "paved", [
        ("Kotor city walls", x("great_wall", length=34, h=6, stone="a8a296", tower_stone="9a9488", tower=False, rise=26), F(70, "L", 0.45, every=3)),
        ("Cathedral of Saint Tryphon", x("church", w=11, d=15, h=10, towers=2, tower_h=17, top="pyramid", wall="e0d8c4", roof="a84830"), M(0.55, 22, "R")),
        ("Sea Gate", x("sea_gate"), A(0.2)),
    ], "|sea", 14,
        "medit_cream medit_ochre town cypress stone_pine bougainvillea iron_lamps yacht strollers market"),
    sec("asphalt", "rock", [
        ("Kotor serpentine bends", x("switchbacks"), F(150, "L", 0.5)),
        ("Italian cypress", "cypress", S(46, 11, 40)),
        ("Njegusi stone house", x("house", w=8, d=6, h=4, wall="9a948a", roof="8a4830", style="steep", window="3a5a3a"), S(8, 16, 40, own=False)),
    ], "cliff|drop", 40,
        "cypress*2 olive bush_dry boulders dry_wall medit_cream goats", strata=("b8b4a8", "c8c4b8", "6a7a48")),
    sec("asphalt", "grass", [
        ("Our Lady of the Rocks", x("island_church"), M(0.45, 70, "R")),
        ("Perast bell tower", x("campanile"), M(0.6, 22, "L")),
        ("Bay cruise ship", x("boat", l=90, kind="cruise", hull="f4f4f8"), F(190, "R", 0.75)),
    ], "|sea", 10,
        "cypress stone_pine olive medit_cream medit_ochre bougainvillea fishing_boats yacht dry_wall"),
], "sprint", (
    "s250 squareL s210 squareL s240 chicaneR s300 hairpinR s200 doubleL s210 sweeperR s220",
    "stack9R s360",
    "stack3L s450 closingR s540 mediumL s440",
), "afternoon", "few", "fjord", lanes=(2, 2, 3), hills=6, heights=(0, 30, 250, 60), gorges=((), ("stone",), ("stone",)), marks="european")

track("9.2", [
    sec("cobbles", "paved", [
        ("Budva citadel", x("citadel"), M(0.4, 20, "R")),
        ("Budva dancer statue", x("dancer"), M(0.5, 11, "R")),
        ("Sailing boats", x("boat", l=8, kind="sail", hull="f4f4f4", sail="f4f4f0", n=5, spread=10), S(8, 24, 60, "R")),
    ], "|sea", 6,
        "medit_cream medit_ochre town coconut_palm stone_pine bougainvillea deck_parasols strollers yacht iron_lamps"),
    sec("asphalt", "grass", [
        ("Ancient olive tree", x("old_olive"), S(70, 11, 60)),
        ("Praskvica monastery", x("church", w=7, d=10, h=4.5, towers=1, tower_h=8, top="dome", wall="d0c4a8", roof="a84830"), M(0.55, 22, "L")),
        ("Pine-covered headland", x("tree", shape="umbrella", h=12, r=5, leaf="2c5a34", trunk="6a4a34"), S(36, 12, 45, "R")),
    ], "hill|sea", 16,
        "olive*2 cypress stone_pine bush dry_wall medit_ochre goats boulders white_sails", high="a86048"),
    sec("sand", "sand", [
        ("Sveti Stefan island", x("island_village"), M(0.55, 90, "R")),
        ("Beach umbrellas", x("umbrellas", n=6, cloth=("e04040", "f4f4f0"), spread=11), R(30, 11, "R")),
        ("Seaside stone tower", x("tower", h=8, r=5, wall="b8a888", top="battlement", sides=8), M(0.8, 18, "R")),
    ], "sea|sea", 8,
        "stone_pine cypress dune_grass medit_cream parasols*2 bathers yacht white_sails"),
], "regular", (
    "s200 squareL s320 doubleR s80",
    "sweeperR s180 mediumR s150",
    "s400 hairpinR s170",
), "morning", "few", "islands", lanes=(3, 3, 4), hills=8, heights=(0, 30, 8, 0), tunnels=(0, 1, 0), marks="european")

track("9.3", [
    sec("dirt", "pine", [
        ("Black Lake", x("pool", w=44, d=30, water="14403c", rim="5a5a50"), M(0.45, 34, "R")),
        ("Wooden katun cabin", x("steep_cabin"), S(10, 14, 40, "L", own=False)),
        ("European black pine", "pine_tall", S(100, 11, 70)),
    ], "|lake", 10,
        "pine_tall*2 spruce fern log_cabin log_pile canoes camp wood_fence"),
    sec("asphalt", "lush", [
        ("Durdevica Tara Bridge", x("arch_bridge", n=5), M(0.45, 62, "R")),
        ("Zip line tower", x("zip_line"), M(0.65, 30, "L")),
        ("Rafting boats", x("dinghy"), S(6, 24, 44, "R", own=False)),
    ], "cliff|drop", 26,
        "pine*2 oak beech fern bush boulders farmhouse", strata=("8a8a80", "9a9a90", "3a5a30"), water=("10a0a0", "70d0c8"), cliff=(18, 40)),
    sec("gravel", "grass", [
        ("Bobotov Kuk peaks", x("mountain_walls"), F(250, "L", 0.5)),
        ("Sedlo pass road", x("wall", length=2.5, h=0.5, thick=0.5, stone="f4f4f0", cap="d03028"), R(9, 8.2, "B")),
        ("Grazing sheep flock", [("quadruped", dict(colour="ece8dc", h=0.7, neck=0.3, body=1.3, head="3a342c", n=14, spread=8)), ("people", dict(n=1, spread=0.1, shirts=("5a4030",), hat="3a2c20", at=(9, 0, 0)))], M(0.6, 20, "R", own=False)),
    ], "|", 20,
        "grass_green*2 daisies boulders*2 log_cabin cows snow_crag cairns"),
], "regular", (
    "s200 mediumR s200 squareR s260",
    "s400 closingR s60",
    "hairpinR s20 squareL s30 essesL s30",
), "noon", "broken", "alps", lanes=(3, 3, 3), hills=9, heights=(0, 24, 60, 0), gorges=((), ("concrete", "concrete"), ()), marks="european")

# ---------------------------------------------------------------- Egypt
track("10.1", [
    sec("asphalt", "tan", [
        ("Cairo minaret", x("mosque"), M(0.5, 30, "R")),
        ("Date palm", "date_palm", R(16, 10, "B")),
        ("Market stall", x("stall", n=4, cloth=("c83028", "1a5a9a", "e8a020", "207a50"), goods=("d8a830", "c83028", "f4f0e0")), R(40, 13, "R")),
    ], "|", 1,
        "town arab_house*2 arab_house_white flats_brick date_palm market parked_car strollers city_poles"),
    sec("sand", "sand", [
        ("Great Pyramid", x("pyramid", base=150, h=96, stone="d4b06c"), F(200, "L", 0.45)),
        ("Pyramid of Khafre", x("pyramid", base=140, h=92, stone="c8a260", cap="efe4c8"), F(280, "R", 0.65)),
        ("Camel and rider", "camels", S(9, 11, 30)),
    ], "|", 3,
        "dune*2 dune_grass date_palm camels camp boulders_sand nomad_tents"),
    sec("stone_slab", "sand", [
        ("Great Sphinx", x("sphinx"), M(0.45, 46, "R")),
        ("Grand Egyptian Museum", x("glass_museum"), F(85, "L", 0.6)),
        ("Obelisk", x("obelisk", h=22, stone="c88a78"), M(0.25, 12, "R")),
    ], "|", 2,
        "date_palm*2 bush_dry arab_house strollers parked_car street_lamps old_columns"),
], "regular", (
    "s550 squareR s260",
    "carouselR s70 squareL s70 kinkL s120",
    "s350 squareR s20 squareR s30 kinkR s30",
), "sunset", "clear", "dunes", lanes=(4, 4, 4), hills=3)

track("10.2", [
    sec("sand", "sand", [
        ("Nubian house", x("nubian_house"), R(30, 16, "L", own=True)),
        ("Felucca", x("boat", l=10, kind="felucca", hull="8a6a44", sail="f8f4e8"), S(10, 22, 70, "R")),
        ("Nile crocodile", x("crocodile"), S(5, 14, 24, "R")),
    ], "|lake", 3,
        "date_palm*2 reeds arab_house_white white_dome dhows market herons clay_pots", water=("1c5a80", "4a90a8")),
    sec("gravel", "tan", [
        ("Philae temple", x("water_temple"), M(0.45, 34, "R")),
        ("Desert rock hills", x("mountain", r=60, h=30, kind="ridge", bands=("7a5438", "8a6444", "6a4830")), F(130, "L", 0.5, every=4, own=False)),
        ("Egrets", x("bird", colour="f8f8f4", h=0.7, beak="e8b030", n=8, spread=4), S(10, 12, 28, "R")),
    ], "lake|", 8,
        "date_palm bush_dry boulders_sand*2 reeds dhows herons striped_ridge", water=("1a4a8a", "3a80b8")),
    sec("stone_slab", "sand", [
        ("Abu Simbel Great Temple", x("four_colossi"), M(0.55, 40, "L")),
        ("Small Temple of Nefertari", x("niche_statues"), M(0.75, 30, "L")),
        ("Ram-headed sphinx row", x("ram_sphinxes"), R(26, 10.5, "B", own=True)),
    ], "|cliff", 6,
        "date_palm*2 bush_dry boulders_sand robed_walkers street_lamps", strata=("c89a68", "b88858", "d8b080"), cliff=(12, 24)),
], "short", (
    "s230 squareR s20 mediumR s40 kinkL s40",
    "sweeperR s30 kinkR s120",
    "hairpinR s100 mediumL s100",
), "golden", "clear", "low", lanes=(3, 3, 4), hills=5, heights=(0, 12, 6, 0))

track("10.3", [
    sec("dirt", "sand", [
        ("Bahariya oasis palms", [("palm", dict(h=10, kind="date", leaf="4a7a34", at=(0, 0, 0))), ("palm", dict(h=12, kind="date", leaf="4a7a34", at=(4, 0, 2), seed=2, lean=-1)),
          ("palm", dict(h=8, kind="date", leaf="4a7a34", at=(-3, 0, -3), seed=5))], S(26, 14, 60)),
        ("Mud-brick ruins", x("melted_ruins"), R(45, 13, "L")),
        ("Bedouin tent camp", x("tent", n=3, kind="bedouin", colour="a85a40", trim="e8e0c8"), M(0.6, 20, "R", own=False)),
    ], "|", 5,
        "date_palm*3 reeds adobe earth_wall camels goats clay_pots"),
    sec("gravel", "ochre", [
        ("Black Desert hills", x("mountain", r=42, h=26, kind="cone", bands=("c8a058", "3a3430", "2c2826")), F(110, "L", 0.45, every=5)),
        ("Crystal Mountain", x("crystal_ridge"), M(0.55, 18, "R")),
        ("Off-road 4x4", x("car", kind="jeep", colour="f4f4f4", l=4.8), M(0.3, 11, "R", own=False, turn=1.57)),
    ], "|", 8,
        "boulders_black*2 bush_dry ash_cone camp pickup obsidian"),
    sec("sand", "white", [
        ("Mushroom rock", x("mushroom_rock", h=5, colour="f4f2ea", cap="faf8f2"), S(34, 12, 80, own=True)),
        ("Chicken and tree formation", x("chicken_rock"), M(0.6, 14, "R")),
        ("Fennec fox", x("quadruped", colour="e8d4a8", h=0.35, neck=0.35, ears=0.3, body=1.1, n=2), S(4, 9, 16, "R")),
    ], "|", 4,
        "boulders_sand*2 slate_stacks dune camp foxes nomad_tents"),
], "regular", (
    "s350 kinkR s20 mediumR s50 squareR s130",
    "s70 essesL s50 kinkL s150 squareR s20",
    "omegaR s220",
), "starry", "none", "dunes", lanes=(3, 3, 4), hills=6, heights=(0, 20, 8, 0))
