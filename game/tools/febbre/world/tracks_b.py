"""Morocco, Namibia, Japan, Vietnam, China, Jordan, Turkey, Kyrgyzstan, Australia, New Zealand, Antarctica."""
from recipe import A, F, M, P, R, S, sector as sec, track, x


def houses(n, walls, roof, style="flat", w=5.0, step=5.0, rise=2.6, seed=1):
    """A cluster of houses stacked up a slope."""
    out = []
    for k in range(n):
        col, row = k % 3, k // 3
        out.append(("house", dict(w=w, d=w, h=3.2 + (k % 2), wall=walls[(k + seed) % len(walls)], roof=roof, style=style,
                                  at=((col - 1) * step + (row % 2) * 2, row * rise, -row * step))))
    return out


# ---------------------------------------------------------------- Morocco
track("11.1", [
    sec("asphalt", "dry", [
        ("Rif mountains", x("mountain_walls", stone="8a8878"), F(330, "L", 0.5)),
        ("Spanish Mosque", x("octagon_minaret"), F(90, "R", 0.6)),
        ("Laden donkey", x("quadruped", colour="8a847c", h=1.0, neck=0.45, ears=0.14, packs="b07838"), S(6, 10, 20)),
    ], "|drop", 20,
        "olive*2 oak bush dry_wall arab_house_white goats poppies"),
    sec("cobbles", "paved", [
        ("Blue stairway", x("blue_alley", kind="stairs") , R(90, 11, "R", own=True)),
        ("Blue wooden door", x("blue_alley", kind="door"), R(22, 11, "B", own=True)),
        ("Hanging rugs and pots", x("blue_alley", kind="wares"), R(60, 9.5, "B")),
    ], "|", 16,
        "town arab_house_white white_cube white_dome citrus bougainvillea clay_pots strollers iron_lamps"),
    sec("stone_slab", "tan", [
        ("Chefchaouen Kasbah", x("kasbah"), M(0.45, 20, "L")),
        ("Great Mosque minaret", x("tower", h=24, r=2.6, wall="d8b088", top="dome", roof="2a7a50", sides=8, band="b8603c"), M(0.65, 22, "R")),
        ("Ras el-Maa washhouse", x("washhouse"), M(0.3, 14, "R")),
    ], "|", 14,
        "town arab_house arab_house_white olive citrus market robed_walkers iron_lamps deck_parasols"),
], "regular", (
    "s180 closingR s40 squareL s150",
    "squareL s110 hairpinR s60 chicaneR s120 squareR s180",
    "doubleL s200 hairpinR s160",
), "morning", "few", "hills", lanes=(3, 2, 2), hills=9, heights=(0, 50, 90, 0), gorges=(("stone",), (), ()))

track("11.2", [
    sec("asphalt", "redearth", [
        ("Mud-brick kasbah", x("kasbah"), M(0.55, 30, "L")),
        ("Poplar grove", "poplar", S(60, 11, 40, "R")),
        ("Almond blossom", "blossom_white", S(36, 11, 40, "L")),
    ], "|lake", 10,
        "date_palm*2 poplar arab_house adobe earth_fort bush_dry goats clay_pots", water=("5a8a6a", "8ab090")),
    sec("asphalt", "redearth", [
        ("Monkey Fingers rocks", x("stacks", h=34, n=6, colour="b85a3c", spread=20), F(70, "L", 0.5, every=3)),
        ("Berber village", x("hill_village"), F(100, "L", 0.7)),
        ("Palm and oasis strip", "date_palm", S(70, 11, 36, "R")),
    ], "cliff|lake", 22,
        "date_palm*2 poplar arab_house bush_dry boulders_red striped_ridge robed_walkers", water=("3a8a70", "70b0a0")),
    sec("asphalt", "redearth", [
        ("Dades hairpin road", x("switchbacks"), F(130, "L", 0.5)),
        ("Gorge-edge cafe", x("cliff_cafe"), M(0.6, 20, "R")),
        ("Black goats", x("quadruped", colour="1c1a1a", h=0.75, neck=0.35, horns="4a4240", n=5), S(8, 9, 22, "L")),
    ], "cliff|drop", 36,
        "bush_dry*2 boulders_red*2 adobe goats dry_wall", strata=("a85438", "b86444", "944a30"), cliff=(24, 54)),
], "sprint", (
    "s400 sweeperL s370 mediumL s300 closingR s380 kinkR s130",
    "omegaL s160 essesL s700 mediumR s430 doubleL s150",
    "stack5R s410 sweeperR s170 hairpinL s330",
), "golden", "clear", "mesa", lanes=(3, 3, 2), hills=7, heights=(0, 50, 110, 300), gorges=(("stone",), (), ("stone",)))

track("11.3", [
    sec("asphalt", "redearth", [
        ("Tizi n'Tichka road", x("wall", length=12, h=0.9, thick=0.8, stone="c8a888", cap="e8d8c0"), R(16, 8.4, "R")),
        ("Fossil and pottery stall", x("ceramics"), R(120, 13, "R")),
        ("Snowy High Atlas", x("mountain", r=230, h=130, kind="ridge", bands=("8a4a34", "9a7a68", "e8eef4"), cap="ffffff"), F(370, "L", 0.5, every=2)),
    ], "|drop", 30,
        "bush_dry*2 boulders_red*2 adobe market dry_wall goats snow_crag"),
    sec("dirt", "tan", [
        ("Atlas Studios gate statues", [("figure", dict(h=10, stone="d8b878", plinth=1, pose="still", at=(-9, 0, 0))), ("figure", dict(h=10, stone="d8b878", plinth=1, pose="still", at=(9, 0, 0))),
          ("temple", dict(w=14, d=5, h=9, cols=4, stone="d0ac70", at=(0, 0, -4)))], M(0.3, 26, "L")),
        ("Taourirt Kasbah", x("kasbah"), M(0.6, 30, "R")),
        ("Camel caravan", "camels", S(5, 12, 30)),
    ], "|", 8,
        "date_palm bush_dry*2 adobe arab_house camels boulders_sand nomad_tents"),
    sec("gravel", "clay", [
        ("Ait Benhaddou ksar", [("boulder", dict(r=26, colour="b8905c", squash=0.6, n=1))] + houses(9, ("b06c44", "a86040", "c07c50"), "985434", "flat", 7, 8, 5)
          + [("tower", dict(h=12, r=2.2, wall="a86040", top="battlement", sides=4, at=(x_, y, z))) for x_, y, z in ((-12, 2, 2), (12, 4, -4), (0, 18, -20))], M(0.55, 75, "R")),
        ("Hilltop granary", x("house", w=8, d=8, h=7, floors=2, wall="a86040", roof="985434", style="flat", window="2a1a10"), F(75, "R", 0.56)),
        ("Carved kasbah tower", x("carved_tower"), M(0.35, 16, "L")),
    ], "|lake", 8,
        "date_palm*2 poplar reeds arab_house adobe earth_fort clay_pots robed_walkers"),
], "regular", (
    "s200 hairpinR s170 mediumL s50 hairpinR s60",
    "s300 sweeperR s180",
    "doubleR s100 mediumL s100 squareL s50",
), "afternoon", "few", "alps", lanes=(3, 3, 3), hills=10, heights=(70, 90, 20, 70))

# ---------------------------------------------------------------- Namibia
track("12.1", [
    sec("gravel", "tan", [
        ("Rusty car wrecks", x("desert_wreck"), S(7, 10, 22, own=True)),
        ("Solitaire fuel pump", x("desert_station"), M(0.55, 15, "R")),
        ("Quiver tree", x("quiver_tree"), S(30, 12, 60)),
    ], "|", 4,
        "bush_dry*2 grass_gold acacia boulders_sand ranch_fence shack antelopes"),
    sec("sand", "redsand", [
        ("Dune 45", x("star_dune"), F(120, "R", 0.5, every=2)),
        ("Oryx", x("quadruped", colour="b8a898", h=1.2, neck=0.55, horns="2a241e", belly="f4f0e8", head="f0ece4", n=4), S(8, 12, 45)),
        ("Camelthorn tree", x("thorn_tree"), S(34, 12, 60, "L")),
    ], "|", 8,
        "acacia red_dune*2 grass_gold antelopes bush_dry"),
    sec("sand", "white", [
        ("Deadvlei trees", x("thorn_tree", dead=True), S(50, 10.5, 45)),
        ("Hot-air balloon", x("balloon", n=3, y=40, spread=80, r=12), F(120, "L", 0.5, every=2, own=False)),
        ("Sesriem canyon", x("slot_canyon"), M(0.5, 16, "R")),
    ], "|", 14,
        "dead_tree red_dune*2 dune grass_gold camp antelopes"),
], "long", (
    "s900 hairpinL s20 squareR s40 mediumR s20",
    "sweeperR s500 mediumR s290",
    "s700 carouselR s20",
), "morning", "clear", "dunes", lanes=(4, 4, 4), hills=9, heights=(0, 10, 0, 0), season="summer")

track("12.2", [
    sec("asphalt", "rock", [
        ("Felsenkirche", x("church", w=9, d=14, h=8, towers=1, tower_h=17, top="spire", wall="a89478", roof="b83a28"), M(0.4, 24, "L")),
        ("Goerke House", x("rock_villa"), M(0.65, 26, "L")),
        ("Cape fur seals", x("seals", colour="6a4a30", spots="4a3424", n=5), S(8, 14, 36, "R")),
    ], "|sea", 6,
        "nordic_white gabled_cream nordic_ochre town bush_dry boulders street_lamps gulls fishing_boats sea_rocks"),
    sec("gravel", "tan", [
        ("Forbidden area sign", x("board", w=2.6, h=1.6, face="f4f2ec", ink="c02820", lines=3), R(130, 9, "R", own=True)),
        ("Wild desert horse", "horses", S(8, 14, 50)),
        ("Rusted mine cart", x("mine_cart"), R(70, 9.5, "B")),
    ], "|", 5,
        "dune grass_gold*2 bush_dry boulders_sand old_fence antelopes wire_poles rusty_wreck"),
    sec("sand", "sand", [
        ("Ghost town houses", x("sunken_house"), R(34, 16, "B", own=True)),
        ("Sand-filled rooms", x("sunken_house", kind="room"), R(46, 11, "B", own=True)),
        ("Old water tower", x("sunken_house", kind="manor"), M(0.6, 42, "R")),
    ], "|", 12,
        "dune*2 dune_grass dead_tree shack old_fence crates rusty_wreck"),
], "short", (
    "s420 squareR s20 kinkR s40",
    "squareR s140 mediumL s80 kinkL s110",
    "hairpinR s150 mediumR s40",
), "noon", "few", "dunes", lanes=(3, 4, 4), hills=6, heights=(0, 12, 6, 0))

track("12.3", [
    sec("gravel", "redearth", [
        ("Quiver Tree Forest", x("quiver_tree", h=7, n=2, rocks=True), S(70, 11, 60)),
        ("Giants Playground boulders", x("boulder_piles"), S(60, 14, 80, own=False)),
        ("Windmill pump", "wind_pump", R(160, 17, "R", own=False)),
    ], "|", 8,
        "acacia bush_dry*2 grass_gold boulders_red*2 zebras ranch_fence agave"),
    sec("gravel", "tan", [
        ("Fish River Canyon vista", x("canyon_vista"), F(130, "L", 0.5)),
        ("Rim viewpoint shelter", x("open_hut", thatch="a89060", rail="7a5434"), M(0.45, 16, "R")),
        ("Greater kudu", "antelopes", S(7, 11, 30, "L")),
    ], "drop|", 16,
        "acacia grass_gold*2 boulders_red*2 bush_dry antelopes camp"),
    sec("dirt", "earth", [
        ("Ai-Ais resort", x("spa_lodge"), M(0.6, 24, "L")),
        ("Road warning sign", [("box", dict(x=0, y=0, z=0, w=0.16, h=1.6, d=0.16, colour="909498")), ("rod", dict(a=(0, 2.1, -0.04), b=(0, 2.1, 0.04), r0=1.0, r1=1.0, colour="f4c020", sides=4)),
          ("box", dict(x=0, y=1.9, z=0.1, w=0.7, h=0.4, d=0.05, colour="202020"))], R(150, 8.6, "R")),
        ("Mountain zebra", "zebras", S(7, 12, 36)),
    ], "cliff|lake", 16,
        "date_palm acacia reeds bush_dry boulders_red thatch_hut zebras", strata=("4a3428", "5a4032", "3c2a22"), water=("4a8a80", "80b0a0")),
], "sprint", (
    "s600 sweeperL s590 kinkL s520 mediumL s310",
    "carouselR s180 hairpinL s250 openingR s280 omegaL s540",
    "s1000 closingR s560 sweeperL s290",
), "afternoon", "few", "mesa", lanes=(3, 3, 3), hills=8, heights=(140, 150, 0, 0), gorges=((), ("stone",), ("stone",)))

# ---------------------------------------------------------------- Japan
track("13.1", [
    sec("asphalt", "city", [
        ("Japanese vending machines", x("vending"), R(60, 9.5, "B")),
        ("Honcho street shops", x("shop_row"), R(34, 14, "B", own=True)),
        ("Japanese utility pole", x("utility_pole"), R(44, 9, "R")),
    ], "|", 6,
        "town japan_house japan_shops japan_house_dark sakura ginkgo azalea city_poles vending parked_car"),
    sec("asphalt", "grass", [
        ("Chureito Pagoda", x("pagoda", tiers=5, w=10, th=3.4, wall="c0301c", roof="38302c"), M(0.55, 24, "L")),
        ("Cherry blossom tree", "sakura", S(90, 10.5, 45)),
        ("Shinkansen", x("bullet_train"), M(0.25, 42, "R")),
    ], "hill|", 16,
        "sakura*2 sakura_pale azalea hydrangea stone_lanterns japan_house fox_shrine picket_fence strollers"),
    sec("asphalt", "grass", [
        ("Mount Fuji", x("mountain", r=300, h=190, kind="cone", bands=("3a5a7a", "486a8c", "587a9c", "f4f8fc"), sides=16), F(420, "L", 0.45)),
        ("Lake torii gate", x("gate", span=12, h=9, post=1.0, colour="d0341c", top="201a18"), M(0.55, 40, "R")),
        ("Swan pedal boat", x("swan_boat", n=2), S(12, 18, 55, "R")),
    ], "lake|", 8,
        "sakura*2 maple_red bamboo azalea japan_house stone_lanterns swans rowing_boats", water=("1c5a8a", "5a98b8")),
], "regular", (
    "s450 squareR s130 kinkL s120",
    "hairpinR s200 mediumR s60 hairpinL s220",
    "sweeperR s20 squareR s60 kinkR s20",
), "morning", "few", "hills", lanes=(2, 3, 3), hills=8, heights=(0, 24, 8, 0), tunnels=(0, 1, 0), marks="japanese", effect="petals", season="spring")

track("13.2", [
    sec("stone_slab", "city", [
        ("Machiya teahouse", x("town_house"), R(26, 13, "B", own=True)),
        ("Yasaka Pagoda", x("pagoda", tiers=5, w=9, th=3.2, wall="3a281c", roof="30343a"), M(0.6, 26, "R")),
        ("Paper lantern", [("lamp", dict(h=3.2, post="201a14", glow="f02818", style="lantern", step=3))], R(10, 8.8, "B")),
    ], "|", 4,
        "town japan_house_dark japan_shops maple_red ginkgo paper_lanterns strollers vending"),
    sec("dirt", "jungle", [
        ("Arashiyama bamboo", "bamboo", S(150, 10, 40)),
        ("Brushwood fence", x("wall", length=8, h=1.5, thick=0.25, stone="8a6a40", cap="5a4028"), R(8.2, 8.6, "B", own=False)),
        ("Jinrikisha", x("rickshaw"), R(90, 10, "L")),
    ], "|", 14,
        "bamboo*3 fern maple_orange stone_lanterns robed_walkers"),
    sec("stone_slab", "pine", [
        ("Senbon torii", x("gate", span=40, h=10, post=1.3, style="torii", colour="e8482a", top="24201e"), A(0.5, every=12)),
        ("Kitsune fox statue", x("fox_statue"), R(45, 9, "B", own=True)),
        ("Stone lantern", "stone_lanterns", R(16, 9.2, "B")),
    ], "|", 20,
        "maple_red*2 bamboo fern stone_lanterns fox_shrine boulders_moss"),
], "short", (
    "s200 squareR s180 squareR s120",
    "chicaneL s50 mediumR s130 hairpinR s80",
    "hairpinL s100 doubleR s30",
), "night", "few", "temples", lanes=(2, 2, 2), hills=8, heights=(0, 20, 44, 0), marks="japanese", effect="leaves", season="autumn")

track("13.3", [
    sec("snow", "snow", [
        ("Japanese cedar", "snow_pine", S(100, 11, 70)),
        ("Snow poles and marker", x("snow_poles"), R(40, 8.3, "B")),
        ("Japanese macaque", x("macaques"), S(6, 9.5, 20)),
    ], "hill|lake", 20,
        "snow_pine*2 frost_tree bush_snow snow_wall boulders_snow snow_poles", water=("2a6a60", "70a098"), snow="eef4fa"),
    sec("snow", "snow", [
        ("Deai suspension bridge", x("span_bridge", length=80, h=18, style="suspension", colour="9a968e", deck="7a5a40", piers="b0aca4"), M(0.45, 36, "L")),
        ("Shogawa river", x("ice", h=1.4, w=10, jag=False), R(40, 14, "L")),
        ("Snowman", x("snowman"), S(10, 9, 18)),
    ], "lake|", 8,
        "snow_pine*2 frost_tree bush_snow japan_house_snow boulders_snow snow_wall", water=("2a6a58", "6a9a90"), snow="eef4fa"),
    sec("ice", "snow", [
        ("Gassho-zukuri house", x("steep_thatch"), S(16, 18, 75, "L", own=True)),
        ("Myozenji bell tower", x("bell_gate"), M(0.55, 14, "R")),
        ("Lit village at night", x("steep_thatch", n=2, w=8, d=11, h=10), S(6, 16, 60, "R", own=True)),
    ], "|", 8,
        "town japan_house_snow snow_pine frost_tree bush_snow stone_lanterns snowman snow_wall", snow="eef4fa"),
], "regular", (
    "s200 mediumR s80 hairpinR s90 mediumL s100",
    "s400 carouselR s60",
    "doubleL s190 squareR s60 kinkR s40",
), "night", "overcast", "alps", lanes=(2, 3, 2), hills=8, heights=(70, 30, 0, 70), tunnels=(1, 0, 0), gorges=((), ("steel",), ()), effect="snow", season="winter")

# ---------------------------------------------------------------- Vietnam
track("14.1", [
    sec("asphalt", "lush", [
        ("Lang Co fishing boats", x("boat", l=8, kind="longtail", hull="2468a8", trim="c83828", n=3, spread=8), S(10, 22, 60, "R")),
        ("Conical hat farmer", "field_hands", S(14, 10, 36, "L")),
        ("Water buffalo", x("quadruped", colour="4a4a50", h=1.35, neck=0.2, body=1.25, horns="c8c0a8", n=3), S(7, 11, 34, "L")),
    ], "lake|", 3,
        "coconut_palm*2 banana reeds rice_steps thatch_hut china_house ox_cart fishing_boats field_hands", water=("3a7a8a", "80b0b0")),
    sec("asphalt", "jungle", [
        ("Reunification Express train", x("train", cars=5, kind="diesel", colour="b83028", trim="f0f0e8"), M(0.5, 30, "L", turn=0)),
        ("Scooter riders", x("scooter", rider=True), S(12, 9, 12)),
        ("Traveller's palm and ferns", x("travellers_palm"), S(60, 11, 45)),
    ], "cliff|sea", 26,
        "jungle_tree*2 fan_leaf_palm banana fern boulders_moss scooters", strata=("3a5a30", "4a6a38", "6a6a58")),
    sec("asphalt", "grass", [
        ("Hai Van Gate", [("gate", dict(span=40, h=9, post=3.5, style="stone", colour="9a5a40", top="7a4430")),
          ("house", dict(w=8, d=4, h=3, wall="9a5a40", roof="6a5040", style="hip", at=(0, 15.5, 0)))], A(0.25)),
        ("Military bunkers", x("bunker"), R(70, 14, "R", own=False)),
        ("Dragon Bridge", x("dragon_bridge"), F(110, "R", 0.7)),
    ], "|lake", 6,
        "coconut_palm*2 banana office flats scooters fruit_stand street_lamps longtails bush", water=("2a6a7a", "70a0a8")),
], "sprint", (
    "s900 sweeperL s940 kinkL s330",
    "closingL s180 hairpinR s380 mediumR s310 hairpinL s370 carouselR s160",
    "hairpinL s880 omegaL s180 sweeperR s600",
), "afternoon", "broken", "sea", lanes=(4, 2, 4), hills=6, heights=(0, 20, 220, 10), tunnels=(0, 1, 0), gorges=((), ("stone",), ()))

track("14.2", [
    sec("asphalt", "grass", [
        ("Junk boat", x("boat", l=18, kind="junk", hull="7a4a28", sail="b8843c"), S(9, 34, 100, "R")),
        ("Bai Chay Bridge", x("span_bridge", length=130, h=34, style="cable", colour="e8e4dc", deck="9a9a96"), M(0.4, 90, "R")),
        ("Sun Wheel Ha Long", x("ferris_wheel"), F(130, "L", 0.65)),
    ], "|sea", 4,
        "coconut_palm*2 flats office china_shops scooters junks street_lamps bush fruit_stand"),
    sec("wood", "jungle", [
        ("Floating village", x("floating_village"), R(60, 17, "L", own=True)),
        ("Round basket boat", x("basket_boat"), S(16, 10, 30, "R")),
        ("Limestone islet", x("karst", n=3), F(120, "R", 0.5, every=3, own=False)),
    ], "sea|sea", 0,
        "green_karst*2 banana fern boulders_moss junks*2 longtails"),
    sec("asphalt", "rock", [
        ("Fighting Cocks islets", x("fighting_cocks"), M(0.35, 40, "L")),
        ("Cave entrance", x("cave_cliff"), M(0.6, 26, "R")),
        ("Brahminy kite", x("bird", kind="flyer", colour="8a3c1c", wing="8a3c1c", beak="e8c040", h=1.4, y=12, n=4, spread=10), S(6, 10, 30)),
    ], "sea|cliff", 10,
        "jungle_tree fern*2 fan_leaf_palm boulders_moss green_karst junks herons", strata=("7a766a", "8a867a", "3a5a30")),
], "regular", (
    "s250 sweeperR s40 squareR s100",
    "s650 kinkR s140",
    "squareR s90 hairpinR s40 mediumL s200",
), "mist", "broken", "karst", lanes=(3, 2, 3), hills=3, gorges=(("concrete",), ("wood", "wood"), ("stone",)))

track("14.3", [
    sec("stone_slab", "earth", [
        ("Hmong rammed-earth house", x("earth_house"), R(30, 15, "B", own=True)),
        ("Ha Giang market", x("hill_market"), R(260, 12, "R")),
        ("Peach blossom", "blossom_white", S(30, 11, 40, own=False)),
    ], "|", 24,
        "blossom_white*2 bamboo rice_steps china_house dry_wall scooters field_hands boulders"),
    sec("asphalt", "earth", [
        ("Buckwheat flowers", x("blossom_field", n=40), R(44, 10, "B")),
        ("Lung Cu flag tower", x("flag_tower"), M(0.6, 40, "R")),
        ("Terraced rice", "rice_steps", F(60, "R", 0.5, every=4, own=False)),
    ], "|drop", 30,
        "rice_steps*2 bamboo fern green_karst boulders goats dry_wall"),
    sec("asphalt", "rock", [
        ("Ma Pi Leng road", x("cliff_road"), F(110, "L", 0.45)),
        ("Nho Que River", [("pool", dict(w=60, d=14, water="1ca880", rim="6a6a5a"))], R(62, 60, "R", own=True)),
        ("Roadside stone markers", x("km_stones"), R(90, 8.2, "R")),
    ], "cliff|drop", 46,
        "fern*2 bush boulders*2 green_karst scooters goats", strata=("8a8880", "7a786e", "4a6438"), cliff=(24, 60)),
], "sprint", (
    "s200 squareR s350 chicaneR s430 hairpinR s300 closingL s400 mediumR s90",
    "stack7L s280 mediumR s490",
    "sweeperR s900 omegaR s230 hairpinL s530",
), "overcast", "broken", "karst", lanes=(2, 2, 2), hills=7, heights=(0, 90, 300, 200), gorges=(("stone",), ("stone",), ("wood",)))

# ---------------------------------------------------------------- China
track("15.1", [
    sec("asphalt", "city", [
        ("Tianmen cable car", x("cable_car", h=40, span=80, cabin="c02820", cabins=2), M(0.45, 40, "R")),
        ("Chinese paifang arch", x("gate", span=40, h=11, post=1.8, style="paifang", colour="b82c1c", top="2a6a50"), A(0.25)),
        ("Red lanterns street", "paper_lanterns", R(24, 9, "B")),
    ], "|", 8,
        "town china_shops china_house flats ginkgo bamboo paper_lanterns scooters stone_lions parked_car"),
    sec("asphalt", "rock", [
        ("Tianmen 99 bends", x("switchbacks"), F(150, "R", 0.5)),
        ("Misty limestone cliffs", x("karst", n=4, h=90), F(180, "R", 0.5)),
        ("Shuttle bus", "city_bus", R(240, 11, "L", own=False, turn=1.57)),
    ], "cliff|drop", 46,
        "bamboo jungle_tree fern*2 boulders_moss dry_wall green_karst", strata=("7a7c74", "8a8c84", "3a5a34"), cliff=(26, 60)),
    sec("stone_slab", "rock", [
        ("Heaven's Gate arch", x("heaven_gate"), F(130, "L", 0.45, own=True)),
        ("Tianmenshan Temple", "tiled_temple", M(0.65, 26, "R")),
        ("Cliff glass walkway", x("cliff_walkway"), M(0.4, 14, "L")),
    ], "|drop", 30,
        "pine bamboo fern boulders*2 stone_lions pilgrims green_karst"),
], "sprint", (
    "s500 squareL s800 sweeperL s900",
    "stack4R s150 omegaR s210 stack3L s210",
    "hairpinR s570 carouselL s100 hairpinR s460 mediumR s200 doubleL s300",
), "mist", "broken", "karst", lanes=(4, 2, 2), hills=5, heights=(0, 40, 270, 400), tunnels=(0, 2, 0), gorges=((), ("stone",), ("stone",)))

track("15.2", [
    sec("stone_slab", "jungle", [
        ("Rhesus macaque", x("quadruped", colour="8a6444", h=0.5, neck=0.25, head="c88a70", n=5, spread=2.5), S(7, 9.5, 16)),
        ("Chinese pavilion", [("house", dict(w=4, d=4, h=0.4, wall="8a867c", roof="8a867c", style="flat"))] + [("box", dict(x=sx * 1.6, y=0.4, z=sz * 1.6, w=0.3, h=3, d=0.3, colour="a82c20")) for sx in (-1, 1) for sz in (-1, 1)]
         + [("house", dict(w=4.4, d=4.4, h=0.3, wall="2a5a44", roof="30443a", style="pagoda", at=(0, 3.4, 0)))], R(90, 13, "R")),
        ("Golden Whip Stream", x("river"), R(60, 10, "L", own=True)),
    ], "lake|", 14,
        "jungle_tree*2 bamboo fern*2 boulders_moss stone_lanterns pilgrims"),
    sec("asphalt", "jungle", [
        ("Sandstone pillars", x("pillar_forest"), F(130, "R", 0.5)),
        ("Bailong Elevator", x("cliff_lift"), M(0.45, 34, "L")),
        ("Huangshan-style pine", x("cliff_pine"), S(50, 11, 40)),
    ], "cliff|drop", 20,
        "jungle_tree*2 pine fern boulders_moss green_karst city_bus pilgrims", strata=("9a8a70", "8a7a64", "4a6440"), cliff=(30, 70)),
    sec("wood", "jungle", [
        ("Zhangjiajie glass bridge", x("span_bridge", length=130, h=40, style="suspension", colour="f4f6f8", deck="b8e0f0", piers="c8c8c4"), M(0.4, 70, "R")),
        ("First Bridge Under Heaven", x("first_bridge"), F(120, "L", 0.55, own=True)),
        ("Padlock ribbon railings", [("fence", dict(length=10, h=1.2, colour="5a5a60", rails=3, step=2.5))] + [("box", dict(x=k * 0.45 - 4.5, y=0.3 + (k % 3) * 0.25, z=0.08, w=0.18, h=0.4, d=0.05, colour="d8241c")) for k in range(21)], R(10.2, 8.4, "B")),
    ], "drop|drop", 20,
        "jungle_tree pine fern bush green_karst boulders_moss long_banners"),
], "regular", (
    "s200 squareR s40 essesR s40 squareL s40",
    "omegaR s410",
    "hairpinR s250 squareL s120 squareR s30",
), "overcast", "few", "karst", lanes=(2, 3, 3), hills=7, heights=(0, 20, 70, 0), gorges=(("wood",), ("steel",), ("steel",)))

track("15.3", [
    sec("stone_slab", "paved", [
        ("Yangshuo West Street", x("shop_row", style="china"), R(34, 13, "B", own=True)),
        ("Chinese stone lion", x("stone_lion"), R(40, 9.6, "B")),
        ("Electric tricycle", x("car", kind="tuktuk", colour="2a7a60", l=2.8), R(55, 11, "R", own=False, turn=1.57)),
    ], "|", 3,
        "town china_shops china_house ginkgo bamboo paper_lanterns fruit_stand strollers scooters"),
    sec("dirt", "lush", [
        ("Yulong Bridge", x("span_bridge", length=50, h=16, style="stone", colour="9a968a", deck="8a867c"), M(0.4, 40, "R")),
        ("Bamboo raft", "canoes", S(9, 22, 50, "R")),
        ("Water buffalo in paddy", x("paddy_plough"), R(60, 14, "L", own=False)),
    ], "|lake", 2,
        "bamboo*2 willow reeds rice_steps china_house field_hands canoes green_karst", water=("2a7a68", "70a890")),
    sec("asphalt", "lush", [
        ("Cormorant fisherman", x("cormorant_raft"), S(7, 18, 34, "L")),
        ("Moon Hill", x("moon_hill"), F(150, "R", 0.4, own=True)),
        ("Li River karst", x("karst", n=5, h=70), F(180, "L", 0.55, every=2, own=False)),
    ], "lake|", 4,
        "bamboo*2 willow citrus rice_steps china_house green_karst*2 field_hands canoes", water=("2a6a58", "5a9880")),
], "regular", (
    "s250 mediumR s50 sweeperR s30",
    "omegaR s160 squareL s160",
    "sweeperR s40 squareR s20 kinkR s40",
), "dawn", "few", "karst", lanes=(2, 3, 3), hills=4, heights=(0, 8, 4, 0), gorges=((), ("stone",), ()))

# ---------------------------------------------------------------- Jordan
track("16.1", [
    sec("asphalt", "tan", [
        ("Wadi Musa houses", x("hill_village"), F(110, "L", 0.5, every=2)),
        ("Djinn Blocks", x("djinn_blocks"), R(70, 18, "R", own=True)),
        ("Arabian horse cart", [("car", dict(kind="cart", colour="a03028", l=3, yaw=1.57))], R(110, 10, "R")),
    ], "|", 26,
        "town arab_house adobe_pale adobe date_palm bush_dry market robed_walkers parked_car dry_wall"),
    sec("sand", "redsand", [
        ("The Siq", x("slot_canyon", w=26, h=22, colours=("b8583c", "c87050", "a84830", "d88c68")), R(60, 14, "B", own=True)),
        ("Camel in Petra", x("quadruped", colour="c89858", h=1.9, neck=0.65, hump=1, n=1, seat="c02828"), S(8, 8.6, 11)),
        ("Obelisk Tomb", x("obelisk_tomb"), M(0.6, 24, "R")),
    ], "cliff|cliff", 10,
        "boulders_red*2 bush_dry strollers", strata=("b8583c", "c87050", "a84830"), cliff=(36, 70), high="a85438"),
    sec("dirt", "redsand", [
        ("The Treasury", x("treasury"), M(0.3, 30, "L")),
        ("The Monastery", x("monastery"), M(0.65, 40, "R")),
        ("Colonnaded street", "broken_columns", R(36, 12, "B")),
    ], "|", 16,
        "boulders_red*2 bush_dry olive old_columns pilgrims camels striped_ridge", high="a85438"),
], "regular", (
    "s350 hairpinR s160 mediumR s100",
    "chicaneL s230 doubleR s150 chicaneR s60",
    "s120 openingR s70 squareL s50",
), "afternoon", "clear", "mesa", lanes=(3, 2, 3), hills=8, heights=(40, 0, 14, 40))

track("16.2", [
    sec("gravel", "redsand", [
        ("Hejaz steam train", x("train", cars=4, kind="steam", colour="2a2a2c", trim="8a3a24"), M(0.3, 20, "R")),
        ("Seven Pillars of Wisdom", x("seven_pillars"), F(170, "R", 0.5)),
        ("Desert police fort", x("desert_fort"), M(0.7, 24, "R")),
    ], "|cliff", 8,
        "bush_dry*2 boulders_red*2 butte camels ranch_fence", strata=("9a5034", "b06040", "8a4830")),
    sec("red_dirt", "redsand", [
        ("Um Fruth rock bridge", x("rock_arch", span=14, h=15, thick=4, colour="b8603c"), M(0.5, 20, "R")),
        ("Bedouin tent", x("tent", n=2, kind="bedouin", colour="2a2422", trim="a83028", spread=5), S(7, 16, 44, own=False)),
        ("4x4 pickup", x("bench_truck", colour="e8e4dc"), R(130, 11, "L", own=False, turn=1.57)),
    ], "|", 8,
        "bush_dry boulders_red*2 butte*2 hoodoo camels nomad_tents"),
    sec("sand", "redsand", [
        ("Martian dome camp", x("tent", n=1, kind="dome", trim="f4f4f4"), S(18, 18, 60, "R", own=True)),
        ("Mushroom rock", x("mushroom_rock", h=9, colour="b05c3a"), M(0.55, 18, "L")),
        ("Desert camels", "camels", S(6, 14, 40)),
    ], "|", 6,
        "red_dune*2 boulders_red bush_dry camels camp butte"),
], "long", (
    "s850 sweeperR s80",
    "kinkR s500 sweeperR s320",
    "s360 closingR s130 kinkL s110",
), "starry", "none", "mesa", lanes=(4, 4, 4), hills=5)

track("16.3", [
    sec("asphalt", "tan", [
        ("Madaba mosaic church", x("mosaic_church"), M(0.35, 22, "R")),
        ("Mount Nebo serpent cross", [("box", dict(x=0, y=0, z=0, w=0.3, h=7, d=0.3, colour="3a3a40")), ("box", dict(x=0, y=5.6, z=0, w=3.2, h=0.3, d=0.3, colour="3a3a40")),
          ("sculpture", dict(h=6.5, kind="spiral", colour="5a5048", at=(0, 0, 0.3)))], M(0.6, 16, "L")),
        ("Jordanian olive grove", "olive", R(12, 14, "R", own=False)),
    ], "|drop", 20,
        "olive*2 cypress bush_dry arab_house adobe_pale dry_wall sheep poppies"),
    sec("asphalt", "tan", [
        ("Wadi Mujib bridge", x("span_bridge", length=44, h=14, style="stone", colour="b8a890", deck="8a8a84"), M(0.4, 24, "R")),
        ("Lot's Wife rock", x("salt_pillar"), M(0.65, 30, "L")),
        ("Nubian ibex", x("ibex"), S(7, 10, 30, "L")),
    ], "cliff|lake", 16,
        "bush_dry*2 boulders_sand*2 striped_ridge parked_car goats", strata=("a87c54", "c09468", "8a6444")),
    sec("salt", "salt", [
        ("Salt formations", x("salt_mushrooms"), R(34, 12, "R", own=True)),
        ("Floating bather", x("floating_bather"), S(9, 24, 50, "R")),
        ("Dead Sea resort", x("terrace_resort"), M(0.6, 26, "L")),
    ], "|lake", 4,
        "date_palm*2 salt_mounds*2 bush_dry parasols strollers", water=("2a9aa0", "b0e0d8")),
], "sprint", (
    "s250 stack3L s180 sweeperR s430 closingR s300",
    "essesL s480 hairpinL s400 carouselR s100 mediumL s590",
    "s1200 sweeperR s380 kinkL s590",
), "dawn", "few", "low", lanes=(3, 3, 4), hills=7, heights=(300, 130, 40, 0), gorges=((), ("concrete",), ("concrete",)))

# ---------------------------------------------------------------- Turkey
track("17.1", [
    sec("cobbles", "tan", [
        ("Uchisar Castle", x("castle_rock"), F(100, "L", 0.45)),
        ("Cave hotel", x("cave_rooms"), R(90, 22, "L", own=True)),
        ("Pottery jars", x("pottery_tree"), R(45, 9.5, "B")),
    ], "|", 14,
        "town adobe adobe_pale medit_cream poplar citrus clay_pots market strollers dry_wall"),
    sec("dirt", "tan", [
        ("Fairy chimneys", x("fairy_chimneys", n=4), S(14, 15, 80, own=True)),
        ("Rock church", x("carved_church"), M(0.55, 20, "L")),
        ("ATV quad", x("quad_bikes", n=1), S(7, 9.5, 16)),
    ], "|", 12,
        "poplar bush_dry*2 vineyard hoodoo boulders_sand horses ox_cart"),
    sec("gravel", "tan", [
        ("Hot-air balloons", x("balloon", n=5, y=45, spread=110, r=13), F(170, "L", 0.5, every=2, own=False)),
        ("Pasabag chimneys", x("fairy_chimneys", n=3, h=17, spread=7, heads=3), M(0.55, 22, "R")),
        ("Anatolian horses", "horses", M(0.3, 12, "L", own=False)),
    ], "|", 18,
        "hoodoo*2 grass_gold poplar vineyard horses boulders_sand balloons"),
], "regular", (
    "s200 squareL s70 openingR s170",
    "essesR s80 squareR s30 squareR s40 mediumL s20",
    "sweeperL s110 hairpinR s50",
), "dawn", "few", "mesa", lanes=(2, 3, 3), hills=9, heights=(0, 20, 40, 0))

track("17.2", [
    sec("asphalt", "dry", [
        ("Cotton field", x("rows", w=18, d=12, colour="f4f4f0", h=0.7, soil="8a6a44"), R(22, 11, "B", own=False)),
        ("Cypress avenue", "cypress", R(12, 9.5, "B")),
        ("Turkish tractor", x("car", kind="tractor", colour="c82820", l=3), R(150, 13, "R", own=False, turn=1.57)),
    ], "|", 3,
        "crops*2 cypress olive poplar medit_cream red_tractor field_hands hay_bales wood_fence"),
    sec("stone_slab", "grass", [
        ("Roman theatre", x("bowl_theatre"), M(0.4, 44, "R")),
        ("Frontinus Gate", [("arches", dict(n=3, span=4, h=9, thick=1.6, depth=3, stone="d8c8a8"))] + [("tower", dict(h=11, r=2.8, wall="d8c8a8", top="battlement", sides=12, at=(k, 0, 0))) for k in (-13, 13)], M(0.7, 24, "L")),
        ("Necropolis tombs", x("sarcophagi"), S(22, 12, 40)),
    ], "|", 8,
        "cypress*2 olive poppies old_columns broken_columns*2 dry_wall goats"),
    sec("concrete", "white", [
        ("Travertine pools", x("terraces", w=40, levels=6, h=1.6, d=5, green="f8f8f4", wall_colour="eeece4", water="40c0d8"), R(44, 16, "L", own=True)),
        ("Paraglider", x("paragliders", n=2), F(90, "R", 0.5, every=2)),
        ("Antique pool columns", [("pool", dict(w=18, d=10, water="50b8c0", rim="e8e4d8")), ("rod", dict(a=(-4, 0.3, 0), b=(0, 0.6, 2), r0=0.6, r1=0.6, colour="d8ccb0")),
          ("rod", dict(a=(1, 0.3, -2), b=(5, 0.5, -1), r0=0.6, r1=0.6, colour="d8ccb0")), ("temple", dict(w=8, d=2, h=4, cols=3, broken=0.6, pediment=False, stone="d8ccb0", at=(0, 0, -6)))], M(0.6, 20, "R")),
    ], "|drop", 20,
        "cypress poppies bush medit_cream strollers broken_columns parasols"),
], "regular", (
    "s500 hairpinR s260",
    "s350 sweeperR s130",
    "closingR s140 kinkL s20",
), "afternoon", "few", "hills", lanes=(4, 3, 3), hills=7, heights=(0, 20, 60, 0))

track("17.3", [
    sec("cobbles", "city", [
        ("Hagia Sophia", [("block", dict(w=30, d=24, h=18, wall="c87c68", roof="b86c58", floors=3, glass="4a2c24")),
          ("rings", dict(x=0, z=0, rings=[(19.4, 11), (25, 9), (29, 0.0)], colours="7a8a94", sides=16))] + [
            ("tower", dict(h=40, r=1.3, wall="e8dcc8", top="spire", roof="7a8a94", sides=10, balcony="d8ccb8", at=(sx * 19, 0, sz * 14))) for sx in (-1, 1) for sz in (-1, 1)], M(0.35, 52, "L")),
        ("Blue Mosque", [("block", dict(w=28, d=22, h=14, wall="b8bcc4", roof="8a929c", floors=2, glass="3a4a6a")),
          ("rings", dict(x=0, z=0, rings=[(15.4, 10), (20, 8), (24, 0.0)], colours="6a7a8c", sides=16))] + [
            ("rings", dict(x=kx, z=kz, rings=[(14, 5), (17.5, 4), (20, 0.0)], colours="6a7a8c", sides=12)) for kx in (-10, 10) for kz in (-7, 7)] + [
            ("tower", dict(h=38, r=1.1, wall="c8ccd4", top="spire", roof="6a7a8c", sides=10, balcony="b0b4bc", at=(sx * 18, 0, sz * 13))) for sx in (-1, 0, 1) for sz in (-1, 1)], M(0.65, 55, "R")),
        ("Heritage red tram", x("train", cars=1, kind="tram", colour="c82820", trim="f4ecd8"), M(0.5, 13, "R")),
    ], "|", 6,
        "town timbered_ochre medit_rose medit_ochre medit_cream cypress tulips_red iron_lamps market strollers parked_car"),
    sec("asphalt", "city", [
        ("Galata Tower", x("tower", h=44, r=6.5, wall="c8b898", top="cone", roof="5a6470", sides=14, balcony="b8a888", taper=0.92), M(0.3, 30, "L")),
        ("Bosphorus ferry", x("boat", l=30, kind="ferry", hull="f4f4f0", trim="f0b820"), S(6, 40, 110, "R")),
        ("Maiden's Tower", [("boulder", dict(r=9, colour="7a756c", squash=0.25, n=1)), ("house", dict(w=8, d=8, h=5, wall="f0ece0", roof="b84830", style="hip", at=(0, 1, 0))),
          ("tower", dict(h=12, r=2, wall="f4f0e4", top="dome", roof="8a9aa4", at=(0, 6, 0)))], M(0.65, 75, "R")),
    ], "|sea", 10,
        "town medit_rose medit_ochre timbered cypress iron_lamps yacht cargo_ship strollers"),
    sec("asphalt", "grass", [
        ("Bosphorus Bridge", x("strait_bridge"), F(150, "R", 0.45)),
        ("Ortakoy Mosque", x("mosque"), M(0.65, 24, "R")),
        ("Camlica Mosque", [("block", dict(w=30, d=26, h=12, wall="e8e4dc", roof="c8c8c4", floors=2)), ("rings", dict(x=0, z=0, rings=[(13.4, 12), (19, 9), (23, 0.0)], colours="98a4ac", sides=16))] + [
            ("tower", dict(h=42, r=1.2, wall="f0ece4", top="spire", roof="8a98a4", balcony="d8d4cc", at=(sx * 20, 0, sz * 15))) for sx in (-1, 0, 1) for sz in (-1, 1)], F(140, "L", 0.55)),
    ], "|sea", 14,
        "cypress*2 stone_pine medit_cream medit_rose street_lamps cargo_ship yacht flats"),
], "regular", (
    "s180 squareR s60 doubleL s160 squareR s110",
    "sweeperR s140 mediumR s200",
    "s450 hairpinR s120",
), "night", "few", "skyline", lanes=(3, 3, 4), hills=6, heights=(0, 20, 40, 0), tunnels=(0, 1, 0), gorges=((), (), ("steel",)))

# ---------------------------------------------------------------- Kyrgyzstan
track("18.1", [
    sec("asphalt", "steppe", [
        ("Issyk-Kul shore", x("peaks"), F(380, "R", 0.5, every=2)),
        ("Honey stall trailer", x("honey_trailer"), R(160, 12, "L")),
        ("Soviet bus stop", x("mosaic_stop"), R(230, 10, "R", own=True)),
    ], "lake|", 4,
        "poplar*2 birch grass_gold gabled_blue wood_fence sheep hay_bales wire_poles", water=("1a5a9a", "60a0c8")),
    sec("gravel", "steppe", [
        ("Yurt", "yurts", S(8, 16, 60, own=False)),
        ("Eagle hunter", x("eagle_hunter"), M(0.4, 11, "R")),
        ("Manas statue", x("epic_rider"), M(0.7, 24, "L")),
    ], "|", 8,
        "grass_gold*2 bush_dry poplar horses boulders ox_cart ranch_fence"),
    sec("red_dirt", "redearth", [
        ("Skazka red ridges", x("ridge_spires", w=40, h=16), R(60, 17, "L", own=True)),
        ("Castle-like pinnacles", x("ridge_spires", h=34), F(90, "R", 0.5, every=2)),
        ("Saxaul scrub", x("saxaul"), S(150, 9.5, 55)),
    ], "cliff|", 16,
        "bush_dry*2 boulders_red*2 hoodoo grass_gold camels striped_ridge", strata=("c8582c", "e09040", "a84028"), high="b0542c"),
], "regular", (
    "s450 sweeperR s30",
    "omegaR s210 squareR s110",
    "hairpinL s20 kinkR s90 mediumR s30 squareR s90",
), "noon", "few", "alps", lanes=(4, 3, 3), hills=8, heights=(0, 20, 50, 0))

track("18.2", [
    sec("gravel", "lush", [
        ("Kalmak-Ashuu road", x("board", w=1.0, h=0.8, y=0.9, face="f4f4f0", ink="c02820", lines=1), R(70, 8.4, "R", own=True)),
        ("Yak", x("yaks", n=2), S(9, 11, 40)),
        ("Kamaz truck", x("car", kind="truck", colour="2a7a9a", l=6), M(0.45, 12, "R", turn=1.57)),
    ], "hill|drop", 34,
        "spruce*2 grass_green daisies boulders cows wood_fence snow_crag", snow="eef4fa"),
    sec("dirt", "grass", [
        ("Song-Kol lake", x("pool", w=110, d=60, water="1a68b0", rim="7a9a50"), M(0.55, 85, "L")),
        ("Horse herd", "horses", S(7, 14, 55)),
        ("Yurt camp", x("tent", n=5, kind="yurt", colour="f4f2ea", trim="a83028", spread=16), M(0.35, 30, "R", own=False)),
    ], "|lake", 12,
        "grass_green*2 daisies horses*2 sheep yurts boulders"),
    sec("grass", "grass", [
        ("Kok-boru riders", x("rider", n=2), S(8, 14, 34)),
        ("Petroglyph stones", x("petroglyphs"), S(20, 10, 40, own=True)),
        ("Sheep flock and shepherd", [("quadruped", dict(colour="ece8dc", h=0.7, neck=0.3, body=1.3, head="3a342c", n=18, spread=10)), ("quadruped", dict(colour="6a3c20", h=1.4, neck=0.4, at=(12, 0, 0))),
          ("people", dict(n=1, spread=0.05, h=1.3, at=(12, 1.3, -0.1)))], M(0.7, 20, "R", own=False)),
    ], "|", 8,
        "grass_green*2 daisies poppies sheep horses yurts ranch_fence", water=("1a68b0", "70b0d0")),
], "sprint", (
    "s250 stack6R s640 mediumR s160",
    "s900 sweeperR s600 kinkR s670",
    "s1100 sweeperR s430 mediumL s600",
), "afternoon", "broken", "alps", lanes=(2, 4, 4), hills=7, heights=(0, 220, 240, 200), gorges=(("stone",), (), ()))

track("18.3", [
    sec("dirt", "steppe", [
        ("Burana Tower", x("tower", h=25, r=4.6, wall="b8744c", top="flat", sides=16, taper=0.8, band="c8885c"), M(0.45, 30, "R")),
        ("Balbal statues", x("balbals"), S(16, 10, 30, own=True)),
        ("Bactrian camel", x("quadruped", colour="9a7040", h=2.0, neck=0.55, hump=2, body=1.1, n=4), S(7, 12, 40)),
    ], "|", 3,
        "poplar*2 grass_gold gabled_blue wood_fence sheep hay_bales ox_cart"),
    sec("gravel", "tan", [
        ("Naryn river canyon", x("river"), R(70, 12, "R", own=True)),
        ("Tien Shan spruce", "spruce", S(90, 11, 60, "L")),
        ("Roadside kurgan tombs", x("kurgan"), S(9, 30, 80, own=True)),
    ], "cliff|lake", 16,
        "spruce*2 poplar bush_dry boulders_red horses yurts", strata=("8a6448", "a87c54", "6a5038"), water=("1a9898", "60c8c0")),
    sec("dirt", "grass", [
        ("Tash Rabat caravanserai", x("caravan_fort"), M(0.55, 28, "R")),
        ("Marmot", x("marmots"), S(9, 9.5, 24)),
        ("At-Bashy snow range", x("peaks"), F(390, "L", 0.4, every=2)),
    ], "hill|lake", 22,
        "grass_green*2 daisies spruce sheep horses yurts boulders", water=("4a8a90", "90c0c0")),
], "sprint", (
    "s1100 kinkR s610 sweeperL s460",
    "essesL s130 mediumL s330 hairpinR s170 closingL s580 mediumR s220",
    "sweeperR s870 doubleR s160 carouselL s600",
), "golden", "few", "alps", lanes=(4, 3, 3), hills=8, heights=(0, 40, 130, 60), gorges=((), ("stone",), ("wood",)))

# ---------------------------------------------------------------- Australia
track("19.1", [
    sec("asphalt", "sand", [
        ("Surfer with board", [("people", dict(n=1, spread=0.05, shirts=("101418",))), ("ball", dict(x=0.45, y=1.1, z=0, r=0.25, colour="f4f0e0", squash=4.2))], S(12, 10, 24, "R")),
        ("Memorial Arch", x("timber_arch", w=46, h=11), A(0.4)),
        ("Split Point Lighthouse", x("tower", h=30, r=3.4, wall="f8f8f4", top="lantern", roof="c02c24"), M(0.7, 30, "R")),
    ], "sea|", 6,
        "gum*2 dune_grass bush general_store farmhouse parasols surfboards bathers gulls parked_car"),
    sec("asphalt", "jungle", [
        ("Koala", x("koala"), S(8, 10, 20)),
        ("Mountain ash", "gum", S(90, 11, 70)),
        ("Tree fern", "fern_tree", S(80, 9.5, 40)),
    ], "|", 22,
        "gum*2 fern_tree*2 fern jungle_tree log_cabin parrots wood_fence"),
    sec("asphalt", "dry", [
        ("Twelve Apostles", x("sea_stacks"), F(130, "R", 0.4, every=2)),
        ("London Arch", x("london_arch"), F(130, "R", 0.75, own=True)),
        ("Kangaroo road sign", x("road_sign"), R(180, 8.6, "R")),
    ], "|sea", 10,
        "dune_grass*2 bush_dry pampas gum boulders_sand gulls ranch_fence sea_rocks"),
], "sprint", (
    "s250 mediumR s260 closingR s170 doubleL s170 sweeperR s230 mediumL s260",
    "essesL s600 omegaR s440 hairpinL s140 kinkR s140 mediumL s80",
    "s800 sweeperL s150 kinkL s210 closingR s580",
), "sunset", "few", "sea", lanes=(3, 2, 4), hills=11, heights=(0, 60, 30, 20), gorges=(("wood",), ("wood",), ("concrete",)), marks="american")

track("19.2", [
    sec("asphalt", "redsand", [
        ("Road train", x("road_train"), M(0.55, 22, "R")),
        ("Outback roadhouse", x("outback_pub"), M(0.3, 18, "L")),
        ("Windmill and tank", x("wind_pump"), R(200, 18, "R", own=False)),
    ], "|", 2,
        "gum bush_dry*2 grass_gold*2 shack rusty_wreck drums wire_poles crows"),
    sec("red_dirt", "redsand", [
        ("Termite mound", x("termite_mounds"), S(40, 10, 45)),
        ("Red kangaroo", x("kangaroos"), S(9, 10, 40)),
        ("Desert oak", x("tree", shape="willow", h=8, r=2.6, leaf="4a6a48", trunk="4a3428"), S(30, 12, 60)),
    ], "|", 3,
        "gum acacia bush_dry*2 grass_gold*2 boulders_red parrots"),
    sec("asphalt", "redsand", [
        ("Uluru", x("red_monolith"), F(400, "L", 0.45)),
        ("Kata Tjuta", x("red_domes"), F(350, "R", 0.7)),
        ("Spinifex", x("tuft", r=0.9, h=0.8, colour="b8b060", n=20), S(170, 9.5, 65)),
    ], "|", 6,
        "acacia grass_gold*3 bush_dry boulders_red red_dune pickup"),
], "long", (
    "s1200 kinkR s40",
    "s80 squareR s220 squareR s340 kinkL s420",
    "s500 carouselR s220",
), "golden", "clear", "low", lanes=(4, 4, 4), hills=3, marks="american")

track("19.3", [
    sec("asphalt", "sand", [
        ("Bondi Pavilion", [("block", dict(w=30, d=8, h=7, wall="f0dcb0", roof="b85a30", floors=2, glass="3a5a70")), ("arches", dict(n=5, span=3, h=4, thick=0.8, depth=1, stone="f4e4c0", at=(0, 0, 4.6)))]
         + [("tower", dict(h=11, r=2.2, wall="f0dcb0", top="pyramid", roof="b85a30", sides=4, at=(k, 0, 0))) for k in (-16, 16)], M(0.45, 24, "L")),
        ("Bondi Icebergs pool", x("sea_pool"), M(0.65, 22, "R")),
        ("Lifesaver flags", [("flags", dict(n=2, h=3.4, step=5, colours=("e02820", "f0c818"))), ("people", dict(n=3, spread=2, shirts=("f0c818", "e02820"), hat="e02820", at=(0, 0, 1)))], R(48, 10, "R")),
    ], "sea|", 6,
        "gabled_cream medit_cream flats town stone_pine coconut_palm parasols strollers surfboards street_lamps"),
    sec("cobbles", "city", [
        ("Luna Park entrance", x("laughing_gate"), M(0.3, 20, "L")),
        ("Jacaranda tree", x("tree", h=8, r=4.2, leaf="9a70d8", trunk="4a3428"), S(50, 10.5, 40)),
        ("Sydney ferry", x("boat", l=26, kind="ferry", hull="1c6a44", trim="f0e0b0"), S(5, 40, 90, "R")),
    ], "|sea", 8,
        "gabled_brick gabled_cream medit_ochre town violet_tree iron_lamps strollers parked_car yacht bunting"),
    sec("asphalt", "city", [
        ("Sydney Harbour Bridge", x("span_bridge", length=190, h=55, style="steel_arch", colour="6a7078", deck="5a5a60", piers="c8b490"), M(0.35, 110, "R")),
        ("Sydney Opera House", x("sails"), M(0.65, 80, "R")),
        ("Fireworks", x("fireworks"), F(200, "R", 0.45, own=False)),
    ], "|sea", 6,
        "glass_tower office stone_tower flats town gum street_lamps parked_car crowd yacht white_sails"),
], "regular", (
    "s250 sweeperR s230",
    "squareR s130 doubleR s140 hairpinL s180",
    "s400 squareR s50 mediumR s20",
), "night", "few", "skyline", lanes=(3, 3, 4), hills=6, heights=(0, 24, 16, 0), tunnels=(0, 1, 0), gorges=((), (), ("steel",)), marks="blue")

# ---------------------------------------------------------------- New Zealand
track("20.1", [
    sec("asphalt", "steppe", [
        ("Mirror Lakes", x("pool", w=36, d=18, water="3a5a68", rim="8a9a50"), R(70, 12, "R", own=True)),
        ("Silver beech", "beech", S(100, 11, 70)),
        ("Merino sheep", "sheep", S(7, 11, 32)),
    ], "|lake", 14,
        "beech*2 grass_gold fern sheep ranch_fence bush boulders_moss"),
    sec("wet_asphalt", "rock", [
        ("Homer Tunnel", x("road_portal"), M(0.55, 22, "L")),
        ("Kea", x("keas"), S(8, 8.8, 12)),
        ("One-lane bridge sign", x("give_way_bridge"), R(150, 8.8, "R")),
    ], "cliff|drop", 36,
        "beech fern snow_grass*2 boulders*2 snow_crag waterfall", strata=("4a4c48", "5a5c56", "3c4a34"), cliff=(30, 70), snow="e8f0f8"),
    sec("asphalt", "jungle", [
        ("Mitre Peak", x("peaks"), F(300, "R", 0.5)),
        ("Stirling Falls", x("waterfall", h=75, w=6, rock="34443a", seed=7), M(0.45, 70, "R")),
        ("Cruise boat", x("boat", l=22, kind="yacht", hull="f4f4f8", trim="1c5aa0"), S(3, 30, 70, "R")),
    ], "cliff|sea", 20,
        "beech*2 fern_tree fern*2 jungle_tree boulders_moss sea_rocks waterfall", strata=("34483c", "44584a", "2c3c30"), water=("0c2c38", "3a6070"), cliff=(30, 64)),
], "sprint", (
    "s1100 sweeperL s510 kinkL s570",
    "s500 closingL s610 hairpinR s180 carouselL s390",
    "mediumR s380 essesR s290 sweeperR s560 mediumL s360",
), "storm", "overcast", "fjord", lanes=(3, 3, 3), hills=7, heights=(40, 130, 150, 0), tunnels=(0, 2, 0), gorges=(("steel",), ("stone",), ("steel",)), effect="rain")

track("20.2", [
    sec("asphalt", "steppe", [
        ("Church of the Good Shepherd", x("church", w=7, d=11, h=4.5, towers=1, tower_h=8, top="pyramid", wall="8a827a", roof="5a3a2c"), M(0.55, 18, "R")),
        ("Lupin field", "lupins", S(70, 9, 26)),
        ("Mount John observatory", x("star_domes"), F(200, "L", 0.4)),
    ], "|lake", 8,
        "lupins*2 pine grass_gold sheep ranch_fence farmhouse boulders", water=("20b8c8", "90e0e0")),
    sec("asphalt", "steppe", [
        ("Lake Pukaki road", x("shore"), R(30, 17, "L")),
        ("Salmon farm sheds", [("house", dict(w=10, d=6, h=3, wall="6a4a30", roof="30506a", style="shed", awning="30506a")), ("pier", dict(length=10, at=(8, -0.3, 6)))], M(0.55, 20, "R")),
        ("Tussock grass", x("tuft", r=0.8, h=0.85, colour="d8a838", n=20), S(180, 9.5, 65)),
    ], "lake|", 6,
        "grass_gold*3 lupins pine sheep ranch_fence boulders parked_car", water=("18c0d0", "a0ecec")),
    sec("gravel", "rock", [
        ("Aoraki summit", x("peaks"), F(400, "L", 0.5)),
        ("Swing bridge", x("span_bridge", length=40, h=9, style="rope", colour="9aa0a6", deck="8a7a60"), M(0.4, 24, "R")),
        ("The Hermitage Hotel", [("block", dict(w=26, d=12, h=11, wall="d8d0c0", roof="7a4434", floors=3, balcony="8a6a50")), ("block", dict(w=14, d=10, h=8, wall="c8bca8", roof="7a4434", floors=2, at=(21, 0, 0)))], M(0.7, 34, "R")),
    ], "|", 20,
        "grass_gold*2 snow_grass boulders*2 pine snow_crag camp", snow="eef4fa"),
], "regular", (
    "s600 squareR s70 squareR s60",
    "s250 sweeperL s230",
    "hairpinR s140 kinkR s120 squareR s110",
), "noon", "few", "alps", lanes=(4, 4, 3), hills=6, heights=(0, 10, 40, 0), gorges=((), (), ("steel",)))

track("20.3", [
    sec("asphalt", "grass", [
        ("Rotorua Museum bath house", [("house", dict(w=34, d=10, h=8, floors=2, wall="f4f0e4", roof="b03828", style="hip", trim="2a1c14", window="2a1c14"))]
         + [("box", dict(x=k, y=0, z=5.15, w=0.35, h=8, d=0.1, colour="2a1c14")) for k in range(-16, 17, 4)]
         + [("tower", dict(h=12, r=3, wall="f4f0e4", top="dome", roof="b03828", at=(k, 0, 1))) for k in (-14, 0, 14)], M(0.45, 30, "L")),
        ("Black swan", x("black_swans"), S(7, 14, 28, "R")),
        ("Lakeland Queen paddle steamer", x("paddle_boat"), M(0.7, 46, "R")),
    ], "|lake", 4,
        "oak willow daisies hydrangea gabled_cream white_fence swans rowing_boats strollers iron_lamps", water=("2a6a80", "70a8b0")),
    sec("dirt", "jungle", [
        ("Whakarewarewa redwoods", "redwood", S(90, 11, 55)),
        ("Silver fern", x("tree_fern", under="d8e4e0"), S(100, 9.5, 36)),
        ("Treetop walkway", x("treetop_walk"), M(0.5, 16, "R")),
    ], "|", 12,
        "redwood*2 fern_tree*2 fern log_cabin boulders_moss wood_fence"),
    sec("concrete", "clay", [
        ("Pohutu geyser", x("steam", h=28, r=2.4, vent="d8c8a8", n=1, jet=True), M(0.5, 30, "R")),
        ("Champagne Pool", x("hot_pool", r=13), M(0.3, 26, "L")),
        ("Boiling mud pool", x("mud_pots"), S(10, 11, 34)),
    ], "|", 6,
        "dead_tree bush_red heather steam_vent*2 boulders_sand old_fence strollers"),
], "regular", (
    "s350 squareR s30 sweeperR s20",
    "essesL s100 hairpinR s260",
    "squareL s60 chicaneL s70 mediumR s70 squareR s70",
), "overcast", "broken", "hills", lanes=(3, 2, 3), hills=7, heights=(0, 16, 6, 0), gorges=((), ("wood",), ()))

# ---------------------------------------------------------------- Antarctica
track("B.1", [
    sec("snow", "snow", [
        ("Port Lockroy station", x("house", w=8, d=6, h=3, wall="1c1c20", roof="2c2c34", trim="c82820", window="f4f0e8", door="c82820"), R(40, 16, "R", own=True)),
        ("Gentoo penguin", "penguins", S(16, 9.5, 36)),
        ("Whale bones", x("whale_bones"), M(0.55, 12, "L")),
    ], "|sea", 4,
        "boulders_snow*2 ice_blocks snow_drift drums snow_poles icebergs gulls", water=("0c2438", "5a8aa8")),
    sec("ice", "ice", [
        ("Tabular iceberg", x("ice", h=18, w=60, colour="f4faff", deep="3a90d0", jag=False), S(7, 50, 150, "R")),
        ("Expedition ship", x("boat", l=60, kind="ship", hull="c82c20", trim="f4f4f8"), F(130, "R", 0.5, own=False)),
        ("Zodiac boat", x("dinghy", motor=True, paddles=False), S(6, 24, 60, "R")),
        ], "|sea", 8,
        "ice_blocks*2 ice_spikes snow_drift icebergs*2 snow_poles", water=("0c2c48", "6aa8c8")),
    sec("ice", "black", [
        ("Lemaire Channel cliffs", x("cliff", w=40, h=44, colours=("1c1c20", "2a2a30", "e8eef4", "141418"), lip="f4f8fc"), R(42, 30, "L", own=True)),
        ("Humpback tail", x("whale", length=9, kind="tail", colour="1c2430"), M(0.5, 40, "R")),
        ("Crabeater seal", [("ice", dict(h=0.8, w=7, jag=False, colour="f4faff", deep="bcdce8")), ("whale", dict(length=2.4, kind="seal", colour="d8c8a8", belly="e8dcc0", at=(0, 0.7, 0)))], S(8, 16, 40, "R")),
    ], "cliff|sea", 10,
        "boulders_snow*2 ice_blocks snow_crag icebergs*2", strata=("2a2a30", "e8eef4", "1c1c22"), water=("08182c", "3a6080"), cliff=(24, 60)),
], "regular", (
    "s250 openingR s270",
    "carouselR s40 mediumL s60 squareL s130",
    "s110 closingR s160",
), "snow", "broken", "fjord", lanes=(3, 4, 3), hills=6, heights=(0, 10, 20, 0), effect="snow", season="winter")

track("B.2", [
    sec("lava_gravel", "black", [
        ("Neptune's Bellows", x("ash_cliffs", rock=("7a3424", "8a4430", "5a2c20")), F(60, "L", 0.3)),
        ("Chinstrap penguin", x("bird", kind="penguin", colour="18181c", beak="30302c", h=0.75, n=16, spread=6), S(12, 9.5, 40, "R")),
        ("Sea stack Petrel rock", x("stacks", h=38, n=1, colour="4a3028"), M(0.65, 60, "R")),
    ], "|sea", 24,
        "boulders_black*2 ice_blocks snow_drift ash_cone sea_rocks icebergs", water=("10303c", "4a7080")),
    sec("ash", "black", [
        ("Rusted whaling tanks", x("whaling_station"), M(0.4, 18, "L")),
        ("Derelict huts", x("house", w=12, d=7, h=3.4, wall="8a7868", roof="5a4a40", style="gable", window="14100c", door="14100c"), R(75, 20, "L", own=True)),
        ("Abandoned wooden boats", x("beached_hulls") , S(7, 13, 34, "R")),
    ], "|sea", 4,
        "boulders_black*2 steam_vent rusty_wreck drums old_fence sea_rocks crates", water=("10303c", "4a7080")),
    sec("snow", "snow", [
        ("Ash-striped glacier", x("glacier_wall", ash="3a3c40"), F(90, "L", 0.5, every=3)),
        ("Antarctic fur seal", x("seals", colour="5a4030", spots="3a2a20", n=5), S(9, 10, 30, "R")),
        ("Spanish base huts", x("house", w=6, d=4, h=2.8, wall="d84820", roof="e8a020", style="flat", trim="f4f4f4"), R(36, 18, "R", own=True)),
    ], "|sea", 12,
        "boulders_snow*2 snow_drift ice_blocks snow_poles icebergs", water=("123444", "5a8898"), snow="d8d4d0"),
], "short", (
    "s220 squareR s60 mediumR s60 squareL s20",
    "carouselR s80 squareL s70",
    "hairpinR s180 kinkR s50",
), "overcast", "overcast", "cones", lanes=(3, 4, 4), hills=9, heights=(0, 20, 8, 0), effect="snow", season="winter")

track("B.3", [
    sec("gravel", "dark", [
        ("McMurdo Station", [("block", dict(w=18, d=10, h=7, wall="7a8a9a", roof="5a6068", floors=2)), ("house", dict(w=10, d=8, h=4, wall="a86a40", roof="6a6e74", at=(15, 0, 3))),
          ("tower", dict(h=6, r=3.4, wall="d8d4c8", top="flat", window="d8d4c8", at=(-14, 0, 2)))], R(75, 26, "R", own=True)),
        ("Tracked snow vehicle", x("snow_tractor"), S(5, 11, 24)),
        ("Scott's hut", x("explorers_hut"), M(0.6, 26, "L")),
    ], "|sea", 6,
        "boulders_snow boulders_black*2 drums containers crates wire_poles snow_drift icebergs", water=("14303c", "8ab0c0")),
    sec("ice", "ice", [
        ("Frozen lake ice", x("cracked_ice"), R(60, 10, "B")),
        ("Blood Falls", x("red_falls"), M(0.5, 60, "L")),
        ("Field camp tents", x("tent", n=4, kind="pyramid", colour="f0c020", trim="e8a818", spread=9), M(0.65, 18, "R", own=False)),
    ], "cliff|", 4,
        "ice_blocks*2 ice_spikes boulders_snow snow_poles snow_crag camp", strata=("6a4c34", "7a5a40", "5a402c"), cliff=(20, 46)),
    sec("gravel", "dark", [
        ("Ventifact boulders", x("wind_rocks", n=2), S(50, 10, 45, own=True)),
        ("Mount Erebus", [("mountain", dict(r=260, h=160, kind="volcano", bands=("6a5a52", "c8d0d8", "eef2f8"), cap="ffffff")), ("steam", dict(h=60, r=10, vent="c8c8c8", at=(0, 148, 0)))], F(400, "R", 0.5)),
        ("Emperor penguins", "penguins", S(8, 10, 24, "L")),
    ], "|", 10,
        "boulders_black*2 boulders_snow*2 snow_drift snow_crag snow_poles"),
], "sprint", (
    "s350 squareL s550 mediumR s300 doubleL s240 sweeperR s400",
    "s1500 carouselL s760",
    "hairpinR s700 sweeperR s250 closingL s760",
), "dawn", "few", "alps", lanes=(4, 5, 4), hills=8, heights=(0, 20, 60, 0), season="winter")
