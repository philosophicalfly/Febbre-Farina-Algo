"""The vibes of the generator: each a small world of its own, with one sky and three scenes to a track.

A vibe names a pool of reusable assets (assets.py), and a track draws a few of each job from it, so two
tracks of one vibe share a feeling and not a look. Its scenes say what the land and the road are, and what
must stand there. Real landmarks are not in the catalogue: they belong to the World Tour alone."""
from types import SimpleNamespace

VIBES = {}
# how many kinds of a job one sector uses, of those its vibe has
KINDS = dict(tree=3, under=3, rock=2, house=4, field=1, edge=2, prop=3, life=2, water=2, land=2, far=1, show=1)
BRIGHT = "morning noon afternoon"
WARM = "morning noon golden sunset"


def vibe(key, chip, names, pool, scenes, sky=BRIGHT, clouds="few broken", far="hills", marks="racing", effect="",
         hills=6.0, climb=16.0, bridge="stone", over=""):
    """scenes: lines of "name / ground / left|right / road / what must stand there". pool: the assets of the vibe.
    sky, clouds, far: the choices (skies.py). climb: metres between the lowest and the highest sector line.
    bridge: its style (bridges.py). over: gates across the road, one track in two has one."""
    rows = [[part.strip() for part in line.split("/")] for line in scenes.strip().splitlines()]
    VIBES[key] = SimpleNamespace(
        key=key, chip=chip, names=names.split(", "), pool=pool.split(), sky=sky.split(), clouds=clouds.split(), far=far.split(),
        marks=marks, effect=effect, hills=hills, climb=climb, bridge=bridge, over=over.split(),
        scenes=[dict(name=n, ground=g, land=l, road=r, must=m) for n, g, l, r, m in rows])


# ---------------------------------------------------------------- forests
vibe("deep_pine", "PINE FOREST", "Timber, Black Oak, Grizzly, Lumberjack, Old Growth, "
     "Pine Marten, Woodsmoke, Bear Claw, Axe Handle, Deep Shade, Resin, Red Squirrel, Owl Hollow, Sawmill, Antler",
     "pine pine_tall spruce oak fern bush heather boulders boulders_moss log_cabin log_pile wood_fence deer foxes camp hay_bales crag small_toadstools",
     """pine valley / pine / | / asphalt / pine_tall
     lumber camp / earth / | / dirt / log_pile log_cabin
     forest lake / pine / |lake / asphalt / canoes rowing_boats
     rocky pass / rock / cliff| / asphalt / boulders spruce
     high meadow / grass / | / asphalt / daisies cows""", BRIGHT + " golden mist", "few broken overcast", "forest alps", bridge="wood", hills=9)
vibe("redwood", "REDWOODS", "Giant, Cathedral Grove, Big Trunk, Red Bark, "
     "Tall Timber, Fog Bank, Sleeping Giant, Coastal Mist, Thousand Rings, Sequoia, Ranger, Fern Canyon, Old Titan, "
     "Skyscraper Wood",
     "redwood pine_tall fern_tree fern bush boulders_moss log_cabin log_pile wood_fence deer camp crows pickup",
     """giants' road / pine / | / asphalt / redwood*2
     fern hollow / moss / | / dirt / redwood fern*2
     foggy creek / pine / |lake / wet_asphalt / redwood canoes
     coast cliff / dry / |drop / asphalt / pampas pine
     ranger station / earth / | / gravel / log_cabin redwood""", "morning mist golden", "few broken", "forest hills", "american", bridge="wood", hills=9, climb=24)
vibe("golden_birch", "AUTUMN", "October, Copper Leaf, Harvest Moon, Russet, Falling Leaf, "
     "Golden Hour, Pumpkin Patch, Cider, Amber, Bonfire, Acorn, Scarecrow, Maple Hill, First Frost, Hazelnut, "
     "Wild Goose",
     "birch_gold oak_gold larch_gold maple_orange maple_red bush_red grass_gold boulders boulders_moss farmhouse barn_red stone_cottage wood_fence hay_bales log_pile pumpkins horses deer red_tractor",
     """birch avenue / autumn / | / asphalt / birch_gold*2
     pumpkin farm / autumn / | / dirt / pumpkin_patch barn_red
     copper lake / autumn / |lake / asphalt / maple_orange rowing_boats swans
     maple hill / autumn / | / asphalt / maple_red*2
     village green / grass / | / cobbles / stone_cottage town oak_gold""", WARM, "few broken", "forest hills", effect="leaves", hills=8)
vibe("enchanted", "ENCHANTED", "Pixie, Moonpetal, Whisper Wood, Fairy Ring, Willow Wisp, "
     "Unicorn, Stardust, Toadstool, Silver Wood, Spellbound, Moonlit, Wishing Well, Changeling, Glowworm, "
     "Dreamcatcher, Old Magic",
     "violet_tree jade_tree rose_tree silver_tree willow glow_flowers lilies fern crystals_violet crystals_blue boulders_moss toadstools_blue small_toadstools stone_lanterns foxes doves crystal_hill",
     """toadstool glade / moss / | / dirt / giant_toadstools small_toadstools*2
     moon pond / lush / |lake / stone_slab / willow swans toadstools_blue
     crystal grove / jungle / | / grass / crystals_violet*2 great_crystal
     old stones / moss / | / stone_slab / standing_stones stone_circle
     silver wood / lush / | / dirt / silver_tree*2 glow_flowers*2""", "dusk starry dawn", "few clear", "forest castles", "neon", "fireflies", hills=8, over="stone_gate")
vibe("swamp", "MISTY SWAMP", "Bayou, Bullfrog, Black Water, Gator, Will-o-Wisp, "
     "Dragonfly, Mudskipper, Heron, Cypress Knee, Moonshine, Firefly, Quicksand, Lily Pad, Mosquito, Old Muddy, Croak",
     "swamp_snag willow dead_tree reeds fern grass_green boulders_moss shack thatch_hut old_fence boardwalk canoes herons crows rusty_wreck crates small_toadstools",
     """black water / moss / lake|lake / wood / swamp_snag*2 boardwalk
     stilt village / moss / |lake / dirt / shack thatch_hut
     sunken temple / jungle / |lake / mud / sunken_temple swamp_snag
     reed flats / lush / lake| / gravel / reeds*3 herons
     drowned wood / jungle / | / mud / dead_tree swamp_snag""", "mist dusk overcast", "overcast broken", "forest low", effect="fireflies", hills=3, climb=5, bridge="wood")
vibe("jungle", "JUNGLE", "Jaguar, Wild River, Emerald, Lost Temple, Machete, "
     "Toucan, Hanging Vine, Panther, Orchid, Green Hell, Howler, Anaconda, Monsoon, Golden Idol, Macaw, Thunder Falls",
     "jungle_tree jungle_giant fan_leaf_palm fern_tree coconut_palm fern banana bush boulders_moss thatch_hut palm_shelter parrots goats canoes crates pickup crag",
     """green tunnel / jungle / | / dirt / jungle_tree*2 fern*2
     lost temple / jungle / | / stone_slab / sunken_temple
     river bend / jungle / |lake / mud / canoes jungle_giant
     waterfall gorge / jungle / cliff| / dirt / waterfall fern_tree
     jungle village / lush / | / dirt / thatch_hut banana*2 field_hands""", BRIGHT + " mist", "few broken", "forest karst", bridge="wood", hills=10, climb=22)
vibe("bamboo", "BAMBOO", "Jade, Crane, Green Whisper, Panda, Quiet Path, "
     "Tea House, Still Pond, Koi, Paper Crane, Green Tunnel, Firefly, Moon Gate, Wind Chime, Silent Monk, "
     "Bamboo Flute, Tortoise",
     "bamboo jade_tree pine fern azalea stone_lanterns japan_house china_house boulders_moss robed_walkers dry_wall tea_rows",
     """bamboo tunnel / jungle / | / stone_slab / bamboo*3
     tea hills / lush / | / asphalt / tea_rows*2 field_hands
     garden pond / lush / |lake / stone_slab / bamboo swans
     temple steps / moss / | / stone_slab / fox_shrine bamboo stone_lanterns
     mountain village / earth / | / cobbles / japan_house town""", "morning dawn mist afternoon", "few broken", "temples karst", "japanese", bridge="wood", over="torii")
# ---------------------------------------------------------------- the far east
vibe("sakura", "SAKURA", "Hanami, Pink Petal, April, Blossom, Haru, "
     "Cherry Rain, Spring Breeze, Petal Storm, First Bloom, Pink Snow, Mochi, Lantern, Koi, Spring Fever, "
     "Nightingale, Old Capital",
     "sakura sakura_pale blossom_white bamboo azalea hydrangea bush stone_lanterns japan_house japan_shops picket_fence boulders_moss strollers rowing_boats swans vending city_poles",
     """blossom avenue / grass / | / asphalt / sakura*3
     lake park / grass / |lake / asphalt / sakura*2 swans rowing_boats
     old street / paved / | / stone_slab / japan_shops japan_house town
     pagoda hill / lush / | / asphalt / red_pagoda sakura_pale
     rice valley / lush / | / asphalt / rice_steps*2 field_hands sakura""", "dawn morning noon golden", "few clear", "temples cones", "japanese", "petals", over="torii", bridge="wood")
vibe("momiji", "MOMIJI", "Crimson, Red Leaf, Autumn Fox, Kitsune, Ember Maple, "
     "Vermilion, Thousand Gates, Scarlet, Paper Lantern, Temple Bell, Red Silk, Quiet Autumn, Sake, Tanuki, "
     "Harvest Moon, Falling Maple",
     "maple_red maple_orange ginkgo bamboo pine bush_red fern stone_lanterns japan_house_dark fox_shrine boulders_moss robed_walkers dry_wall",
     """red valley / autumn / | / asphalt / maple_red*3
     shrine path / earth / | / stone_slab / fox_shrine stone_lanterns*2
     ginkgo street / paved / | / asphalt / ginkgo*2 japan_shops town
     mirror lake / autumn / |lake / asphalt / maple_orange*2 rowing_boats
     dark pagoda / pine / | / stone_slab / dark_pagoda maple_red""", "golden afternoon dusk morning", "few broken", "temples forest", "japanese", "leaves", over="torii", bridge="wood", hills=9)
vibe("neon_alley", "NEON ALLEY", "Tokyo Drift Club, Pachinko, Ramen, Kanji, Midnight Noodle, "
     "Arcade, Vending Machine, Karaoke, Last Train, Lucky Cat, Pink Neon, Gyoza, Electric Town, Rainy Neon, "
     "Night Market, Capsule",
     "ginkgo bush japan_shops japan_house_dark glass_tower neon_tower neon_tower_teal office paper_lanterns city_poles neon_posts vending parked_car neon_board neon_board_teal strollers crowd scooters",
     """arcade street / city / | / wet_asphalt / neon_tower neon_board town
     lantern lane / paved / | / stone_slab / japan_shops paper_lanterns*2 town
     canal bank / city / |lake / wet_asphalt / neon_tower_teal office town
     station square / city / | / asphalt / glass_tower office crowd town
     quiet blocks / city / | / asphalt / japan_house_dark ginkgo vending town""", "neon", "few broken none", "skyline", "neon", "rain", hills=2, climb=3, bridge="steel", over="neon_arch")
vibe("snow_village", "SNOW COUNTRY", "White Silence, Icicle, Snow Monkey, Winter Lantern, "
     "Hot Spring, Snow Lantern, Frozen Bell, Powder, Kotatsu, White Fox, Snow Crane, Deep Snow, Silent Roof, "
     "Snowbound, Hibernation",
     "snow_pine frost_tree bush_snow japan_house_snow stone_lanterns snow_wall boulders_snow snowman snow_drift snow_poles log_pile foxes",
     """lantern village / snow / | / snow / japan_house_snow town stone_lanterns
     cedar slope / snow / | / snow / snow_pine*3
     frozen river / snow / |lake / ice / frost_tree ice_blocks
     snow walls / snow / | / asphalt / snow_wall*2 snow_poles
     temple in snow / snow / | / snow / jade_pagoda frost_tree""", "snow night dusk", "broken overcast", "alps temples", "japanese", "snow", bridge="wood", hills=8)
vibe("dragon_hills", "DRAGON HILLS", "Dragon, Jade Emperor, Silk, Nine Bends, Red Lantern, "
     "Jade Dragon, Firecracker, Golden Carp, Misty Peak, Stone Lion, Tea Horse, Phoenix, Bamboo Raft, Cloud Mountain, "
     "Lucky Eight, Porcelain",
     "bamboo pine ginkgo jungle_tree fern azalea china_house china_shops paper_lanterns stone_lions boulders_moss green_karst scooters pilgrims junks canoes dry_wall",
     """karst river / lush / |lake / asphalt / green_karst*2 junks canoes
     lantern town / paved / | / stone_slab / china_shops town paper_lanterns*2
     terraces / lush / |drop / asphalt / rice_steps*2 field_hands
     temple gate / earth / | / stone_slab / tiled_temple stone_lions
     misty pass / jungle / cliff| / asphalt / pine green_karst""", "morning mist dawn golden", "few broken", "karst temples", over="paifang", hills=9, climb=24)
# ---------------------------------------------------------------- cities
vibe("neon_beach", "NEON BEACH", "Ocean Drive, Flamingo, Endless Summer, Synthwave, Biscayne, "
     "Palm Shadow, Sunset Strip, Cabana, Pastel, Hot Pink, Convertible, Boardwalk, Heatwave, Roller Skate, "
     "Pool Party, Night Swim",
     "royal_palm coconut_palm bush deco_rose deco_mint deco_lemon deco_lilac neon_posts parasols surfboards parked_classic bathers strollers yacht white_sails hoarding_retro deck_parasols flamingos",
     """ocean drive / sand / |sea / asphalt / deco_rose deco_mint royal_palm*2 town
     palm causeway / sand / lake|lake / asphalt / royal_palm*2 yacht
     motel mile / paved / | / asphalt / neon_motel deco_lemon town
     beach park / sand / |sea / asphalt / parasols*2 bathers coconut_palm
     downtown glow / city / | / asphalt / neon_tower neon_palace town""", "neon dusk sunset", "few none", "skyline sea", "neon", hills=1, climb=2, bridge="concrete", over="neon_arch bulb_arch")
vibe("downtown", "DOWNTOWN", "Midnight, Chrome, Back Alley, Diesel, Red Light, "
     "Skyline, Rush Hour, Subway, Night Shift, Concrete, Penthouse, Taxi Rank, Fire Escape, Fast Lane, Green Light, "
     "Hot Dog Stand",
     "poplar bush glass_tower stone_tower office flats flats_brick neon_tower street_lamps city_poles parked_car city_bus hoarding neon_board strollers crowd crates",
     """skyscraper canyon / city / | / asphalt / glass_tower stone_tower office town
     brick blocks / city / | / asphalt / flats_brick warehouse_brick town
     night park / grass / | / asphalt / poplar*2 street_lamps strollers
     riverside / city / |lake / asphalt / office glass_tower yacht town
     market street / paved / | / cobbles / market gabled_brick town""", "night neon dusk", "few broken none", "skyline", "blue", hills=2, climb=4, bridge="steel")
vibe("harbour", "HARBOUR", "Dockside, Iron Anchor, Freighter, Crane, Tidewater, "
     "Lighthouse, Container, Tugboat, Salt Rust, Foghorn, Night Cargo, Stevedore, Drawbridge, Anchor Chain, "
     "Pier Nine, Seabird",
     "poplar bush dune_grass warehouse warehouse_brick containers harbour_crane crates drums street_lamps gulls cargo_ship fishing_boats parked_car pickup sea_rocks",
     """container port / city / |sea / concrete / containers*2 harbour_crane cargo_ship
     old quay / paved / |sea / cobbles / warehouse_brick gabled_blue town fishing_boats
     breakwater / rock / sea|sea / concrete / lighthouse sea_rocks
     rail yard / dark / | / gravel / warehouse crates drums
     fish market / paved / |sea / brick / market nordic_red town gulls""", "dawn overcast dusk golden", "broken overcast", "sea skyline", "blue", hills=2, climb=4, bridge="steel")
vibe("retro_future", "FUTURE CITY", "Hyperlane, Orbit, Photon, Vector, Neutron, "
     "Chrome Star, Warp, Sky Rail, Laser, Hologram, Zero Gravity, Android, Starport, Silver Rocket, Quantum, Pulsar",
     "silver_tree violet_tree glow_flowers pod_homes future_block glass_tower neon_tower_teal neon_posts neon_board_teal crystals_blue strollers",
     """pod district / city / | / metal / pod_homes*2 town
     space port / dark / | / concrete / space_port rocket
     dome gardens / lush / | / metal / dome_colony silver_tree*2
     hyper avenue / city / | / wet_asphalt / future_block*2 neon_tower_teal town
     crystal bay / dark / |sea / metal / crystals_blue*2 future_block""", "neon starry dusk", "none few", "skyline spires", "neon", hills=3, climb=10, bridge="steel", over="neon_arch")
vibe("rainy_city", "RAINY CITY", "Umbrella, Puddle, Grey Monday, Taxi, Drizzle, "
     "Cloudburst, Neon Puddle, Wet Asphalt, Raincoat, Wiper, Thunder Street, Last Bus, Gutter, Rubber Boot, "
     "Grey Pigeon, Downpour",
     "poplar willow bush flats flats_brick gabled_brick gabled_cream office street_lamps iron_lamps city_bus parked_car strollers crows hoarding white_fence",
     """wet avenue / city / | / wet_asphalt / flats office town
     canal houses / paved / |lake / brick / gabled_brick gabled_blue town rowing_boats
     grey park / grass / | / wet_asphalt / willow*2
     bridge district / city / | / cobbles / gabled_cream warehouse_brick town
     suburb / grass / | / wet_asphalt / gabled_brick hedge poplar""", "storm overcast", "overcast storm", "skyline", "blue", "rain", hills=3, climb=5, bridge="steel")
vibe("old_town", "OLD TOWN", "Cobblestone, Bell Tower, Guild, Market Day, Half-Timber, "
     "Town Crier, Clock Tower, Night Watch, Blacksmith, Cathedral, Old Bridge, Brewer, Lamplighter, Weathercock, "
     "Crooked Lane, Minstrel",
     "oak poplar bush daisies timbered timbered_ochre gabled_brick gabled_cream stone_cottage iron_lamps market fruit_stand ox_cart strollers doves dry_wall hedge",
     """market square / paved / | / cobbles / timbered timbered_ochre town market
     church lane / paved / | / cobbles / village_church gabled_cream town
     river wall / grass / |lake / cobbles / castle_wall rowing_boats timbered
     orchard road / grass / | / asphalt / blossom_white dry_wall
     castle hill / grass / | / stone_slab / castle castle_wall oak""", WARM, "few broken", "castles hills", hills=6, over="stone_gate")
# ---------------------------------------------------------------- dry lands
vibe("old_west", "OLD WEST", "Outlaw, Rattlesnake, Gunsmoke, Dry Bone, Coyote, "
     "High Noon, Sheriff, Wanted, Gold Rush, Stagecoach, Lasso, Six Shooter, Whiskey, Wild Mustang, Silver Spur, "
     "Bounty",
     "saguaro dead_tree sagebrush tumbleweed prickly_pear bush_dry boulders_red hoodoo butte saloon general_store old_bank ranch_fence wire_poles ox_cart cowhands horses wine_barrels crows mesas",
     """main street / redsand / | / dirt / saloon general_store old_bank town cowhands
     red mesas / redsand / | / red_dirt / butte*2 mesas
     cattle ranch / dry / | / dirt / ranch_fence*2 cows wind_pump
     gold mine / redearth / cliff| / gravel / water_tank crates
     cactus flats / redsand / | / asphalt / saguaro*3""", "noon golden sunset afternoon", "clear few", "mesa", "american", hills=6, bridge="wood", over="timber_gate")
vibe("ghost_town", "GHOST TOWN", "Hangman, Tumbleweed, Last Breath, Forgotten, Vulture, "
     "Empty Saloon, Bleached Bone, Creaking Door, Last Chance, Dust Ghost, Abandoned Mine, Broken Wheel, Boot Hill, "
     "No Return, Buzzard, Dead Man",
     "dead_tree burnt_tree tumbleweed bush_dry grass_gold boulders_sand ghost_saloon shack old_fence skulls_posts rusty_wreck graves drums crows wire_poles",
     """dead main street / dry / | / dirt / ghost_saloon shack town
     boot hill / dry / | / dirt / graves white_crosses dead_tree*2
     dry riverbed / tan / drop| / sand / boulders_sand dead_tree
     lost railway / earth / | / gravel / water_tank wire_poles rusty_wreck
     dust plain / tan / | / dirt / tumbleweed*2 skulls_posts""", "dusk sunset mist golden", "few overcast", "mesa low", "american", hills=5, climb=10, bridge="wood")
vibe("canyon", "RED CANYON", "Red Mesa, Dust Devil, Condor, Copper, Echo, "
     "Red Rock, Thunderbird, Sandstone, Painted Desert, Eagle Rock, Lost River, Big Drop, Hoodoo, Lizard, Sun Dance, "
     "Burnt Orange",
     "bush_dry prickly_pear agave saguaro boulders_red hoodoo slate_stacks butte adobe goats pickup camp dry_wall mesas striped_ridge",
     """canyon floor / redrock / cliff|cliff / asphalt / boulders_red*2
     rim road / redsand / |drop / asphalt / hoodoo bush_dry
     hoodoo garden / redrock / | / red_dirt / hoodoo*3
     river cut / redsand / cliff|lake / asphalt / boulders_red
     striped hills / ochre / | / gravel / striped_ridge*2""", WARM, "clear few", "mesa", "american", hills=10, climb=26, over="rock_arch")
vibe("oasis", "DUNES", "Sahara, Mirage, Caravan, Scorpion, Sirocco, "
     "Golden Dune, Desert Rose, Camel Train, Date Palm, Sandstorm, Fennec, Thousand Nights, Lost Well, Hot Sand, "
     "Starry Dune, Silk Tent",
     "date_palm dune_grass bush_dry dune boulders_sand arab_house white_dome earth_wall nomad_tents clay_pots camels robed_walkers goats earth_fort",
     """great dunes / sand / | / sand / dune*3
     oasis / sand / |lake / dirt / date_palm*3 reeds
     desert town / tan / | / stone_slab / arab_house white_dome town robed_walkers
     caravan camp / sand / | / sand / nomad_tents*2 camels
     old fortress / tan / | / gravel / great_kasbah earth_wall""", "morning golden sunset starry", "clear few none", "dunes", hills=6, climb=10, over="sand_gate")
vibe("savanna", "SAVANNA", "Lion, Acacia, Big Five, Dry Season, Baobab, "
     "Cheetah, Elephant Walk, Zebra, Watering Hole, Red Dust, Gazelle, Golden Grass, Rhino, Safari, Lion Rock, Hyena",
     "acacia bush_dry grass_gold boulders_sand boulders_red thatch_hut ranch_fence zebras antelopes pickup camp crows",
     """golden plain / steppe / | / dirt / acacia*2 zebras
     water hole / dry / |lake / dirt / flamingos antelopes reeds
     red track / redearth / | / red_dirt / acacia antelopes
     village / earth / | / dirt / thatch_hut*2 goats
     rocky hills / dry / | / gravel / boulders_red*2 acacia""", "morning golden sunset noon", "clear few", "low mesa", hills=5, climb=10, bridge="wood")
vibe("salt_flats", "SALT FLATS", "Mach One, White Line, Mirror, Land Speed, Bleach, "
     "Salt Devil, Blinding White, Horizon, Rocket Sled, Dead Straight, Thin Air, Heatwave, Bare Earth, White Heat, "
     "Top Speed, Endless",
     "salt_mounds bush_dry boulders_sand race_flags pit_boards pickup camp drums parked_classic crows",
     """speed strip / salt / | / salt / race_flags*2 pit_boards
     mirror lake / salt / lake|lake / salt / flamingos
     salt works / salt / | / concrete / salt_mounds*3 warehouse
     shore road / tan / |lake / gravel / boulders_sand
     racers' camp / salt / | / salt / camp*2 pickup parked_classic""", "dawn morning noon sunset", "clear few", "cones low", "racing", hills=1, climb=2, bridge="concrete", over="race_gantry")
# ---------------------------------------------------------------- the sea
vibe("tropical", "TROPICAL", "Coconut, Mango, Paradise, Hula, Barefoot, "
     "Papaya, Hibiscus, Rum Runner, Hammock, Palm Beach, Tiki, Pineapple, Trade Wind, Passionfruit, Tree Frog, "
     "Island Time",
     "coconut_palm fan_leaf_palm fern_tree banana bougainvillea fern palm_shelter thatch_hut surfboards parasols bathers parrots longtails canoes boulders_moss crag",
     """white beach / white / |sea / asphalt / coconut_palm*3 bathers
     beach huts / sand / |sea / sand / palm_shelter thatch_hut parasols
     green interior / jungle / | / dirt / jungle_tree banana*2
     volcano view / lush / | / asphalt / lone_volcano fan_leaf_palm
     surf village / sand / |sea / asphalt / surfboards*2 latin_blue latin_yellow town""", "noon morning golden sunset", "few broken", "islands", hills=5, bridge="wood")
vibe("lagoon", "BLUE LAGOON", "Aqua, Turquoise, Coral, Pearl Diver, Stingray, "
     "Manta, Sandbar, Blue Hole, Sea Turtle, Low Tide, Seahorse, Snorkel, Shell, Reef, Glass Water, Driftwood",
     "coconut_palm fan_palm bush dune_grass palm_shelter boardwalk longtails canoes white_sails deck_parasols flamingos gulls sea_rocks boulders_sand",
     """lagoon causeway / white / sea|sea / wood / longtails*2 coconut_palm
     palm island / white / sea| / sand / coconut_palm*3
     water villas / sand / |lake / wood / palm_shelter*2 boardwalk
     coral shore / white / |sea / asphalt / sea_rocks white_sails
     flamingo flats / sand / lake| / sand / flamingos*2 reeds""", "noon morning dawn sunset", "clear few", "islands sea", hills=2, climb=4, bridge="wood")
vibe("riviera", "RIVIERA", "Dolce Vita, Amalfi Dream, Limoncello, Azzurro, Bella, "
     "Gelato, La Dolce, Espresso, Villa Rosa, Bel Mare, Aperitivo, Lemon Grove, Porto Vecchio, Prosecco, "
     "Bougainvillea, Sunday Yacht",
     "cypress stone_pine olive citrus bougainvillea medit_ochre medit_cream medit_rose white_wall dry_wall deck_parasols scooters yacht white_sails iron_lamps strollers boulders",
     """coast road / dry / |sea / asphalt / stone_pine cypress yacht
     harbour village / paved / |sea / cobbles / medit_rose medit_ochre town fishing_boats
     lemon terraces / grass / |drop / asphalt / citrus*3 dry_wall
     olive hills / dry / | / asphalt / olive*3 medit_cream
     cliff bends / rock / cliff|sea / asphalt / bougainvillea*2 cypress""", WARM, "clear few", "sea hills", hills=9, climb=26, over="stone_gate")
vibe("white_island", "WHITE ISLAND", "Cyclades, Blue Dome, Meltemi, Aegean, "
     "White Wall, Olive Branch, Windmill, Odyssey, Sunset Terrace, Sleeping Cat, Octopus, Poseidon, Blue Shutter, "
     "Whitewash, Icarus",
     "olive cypress bougainvillea bush_dry prickly_pear white_cube white_dome white_wall dry_wall clay_pots goats strollers scooters fishing_boats white_sails boulders",
     """white village / tan / |sea / stone_slab / white_cube*2 white_dome town
     windmill ridge / dry / |drop / asphalt / white_mill dry_wall
     harbour / paved / |sea / cobbles / white_cube town fishing_boats
     marble ruins / dry / | / marble / white_temple broken_columns
     dry hills / tan / | / asphalt / olive*2 goats""", WARM, "clear few", "islands sea", hills=8, climb=22, over="stone_gate")
vibe("fishing_village", "FISHING VILLAGE", "Herring, Salty Dog, North Star, Lobster, Seagull, "
     "Codfish, Red Boathouse, Fisherman, Net Mender, Harbour Bell, Smoked Salmon, Old Skipper, Mackerel, Sea Shanty, "
     "Oilskin, Morning Catch",
     "birch pine heather grass_green boulders nordic_red nordic_white nordic_ochre picket_fence rowing_boats fishing_boats gulls drums crates sea_rocks sheep",
     """red cabins / rock / |sea / asphalt / nordic_red*2 fishing_boats
     lighthouse point / moss / sea|sea / gravel / lighthouse heather*2
     harbour town / paved / |sea / cobbles / nordic_white nordic_ochre town
     sheep hills / grass / | / asphalt / sheep dry_wall heather
     birch shore / lush / |lake / asphalt / birch*2 rowing_boats""", "morning overcast golden dawn", "broken overcast few", "fjord sea", hills=6, bridge="wood")
vibe("storm_cliffs", "STORM CLIFFS", "Tempest, Black Gale, Thunder, Siren, Shipwreck, "
     "Lightning, Kraken, Gale Force, Lost Lighthouse, Broken Mast, Sea Witch, Undertow, Cormorant, Grey Wave, "
     "Hurricane, Smuggler",
     "heather grass_green dune_grass boulders boulders_black boulders_moss sea_rocks gulls stone_cottage dry_wall sheep crows longship crag",
     """cliff edge / moss / |drop / wet_asphalt / heather*2
     wild shore / rock / |sea / wet_asphalt / boulders*2 sea_rocks
     ruined keep / grass / | / stone_slab / dark_castle dry_wall
     causeway / rock / sea|sea / concrete / lighthouse_stone sea_rocks*2
     moor / moss / | / gravel / standing_stones heather*3""", "storm overcast", "storm overcast", "sea fjord", effect="rain", hills=9, climb=22)
# ---------------------------------------------------------------- the cold
vibe("alpine", "ALPINE", "Edelweiss, Summit, Eagle, Granite, Cowbell, "
     "Sharp Peak, Glacier View, Yodel, Mountain Goat, High Pass, Gentian, Avalanche, Fondue, Snow Line, Chamois, "
     "Hairpin",
     "spruce pine larch_gold fern daisies grass_green boulders chalet log_cabin wood_fence cows hay_bales log_pile snow_crag snow_peaks crag",
     """chalet valley / grass / | / asphalt / chalet*2 cows
     pass road / rock / cliff|drop / asphalt / boulders*2
     blue lake / grass / |lake / asphalt / spruce*2 rowing_boats
     snow line / snow / | / asphalt / snow_pine snow_wall
     alpine village / grass / | / cobbles / village_church chalet town""", BRIGHT, "few broken", "alps", hills=12, climb=30, over="stone_gate")
vibe("aurora_tundra", "NORTHERN LIGHTS", "Aurora, Polar Star, Wolf Moon, Borealis, Reindeer, "
     "Green Sky, Snow Owl, Arctic Fox, Polar Night, Sled Dog, Northern Star, Frozen Lake, Lynx, Caribou, Solar Wind, "
     "Long Night",
     "snow_pine frost_tree snow_grass bush_snow boulders_snow log_cabin_snow nordic_red snow_poles reindeer camp snow_drift ice_blocks",
     """frozen plain / snow / | / snow / reindeer snow_drift*2
     cabin lights / snow / | / snow / log_cabin_snow*2
     ice lake / snow / |lake / ice / ice_blocks frost_tree
     dark forest / snow / | / snow / snow_pine*3
     fjord shore / snow / |sea / asphalt / nordic_red longship""", "aurora", "none", "fjord alps", effect="snow", hills=6, bridge="wood")
vibe("ice_world", "ICE WORLD", "Glacier, Absolute Zero, Frostbite, Crystal Palace, "
     "Penguin, Iceberg, Permafrost, Blue Ice, Snowblind, Black Ice, Cold Snap, Deep Freeze, Ice Age, Crevasse, "
     "Whiteout",
     "frost_tree snow_grass ice_blocks ice_spikes boulders_snow snow_drift icebergs penguins snow_crag crystals_blue",
     """ice palace / ice / | / ice / ice_castle ice_spikes
     penguin bay / snow / |sea / snow / penguins icebergs*2
     blue crevasse / ice / cliff|cliff / ice / ice_blocks*2
     snow fields / snow / | / snow / snow_drift*2 frost_tree
     berg road / ice / sea|sea / ice / icebergs*2""", "snow dawn aurora", "few broken", "alps spires", effect="snow", hills=7, over="ice_arch", bridge="steel")
vibe("fjord", "FJORD", "Viking, Valhalla, Longship, Midnight Sun, Rune, "
     "Thor's Hammer, Odin, Raven Banner, Waterfall, Troll, Deep Water, Shield Wall, Mead Hall, Berserker, Drakkar, "
     "Saga",
     "birch spruce fern grass_green heather boulders_moss boulders turf_house nordic_red nordic_ochre wood_fence goats sheep longship rowing_boats waterfall crag",
     """fjord road / lush / cliff|sea / asphalt / birch longship
     turf farm / grass / | / gravel / turf_house*2 goats
     waterfall bend / lush / cliff| / wet_asphalt / waterfall fern*2
     high plateau / moss / |drop / asphalt / boulders*2 cairns
     boat village / paved / |sea / asphalt / nordic_red nordic_ochre town""", "morning overcast mist afternoon", "broken overcast few", "fjord", hills=10, climb=30, bridge="stone")
# ---------------------------------------------------------------- fantasy
vibe("inferno", "INFERNO", "Brimstone, Devil's Horn, Purgatory, Hellfire, Sinner, "
     "Pitchfork, Lost Soul, Ninth Circle, Wildfire, Red Hot, Damnation, Fallen Angel, Hot Coal, Pandemonium, "
     "Black Flame, Styx",
     "burnt_tree dead_tree ember_grass horn_rocks obsidian boulders_black skulls_posts lava_vent crows ash_cone graves",
     """lake of fire / lava / lava|lava / lava / horn_rocks*2
     horned gate / lava / | / ash / great_horns skulls_posts
     burnt forest / lava / | / ash / burnt_tree*3
     black castle / black / |lava / lava_gravel / dark_castle obsidian
     vents / lava / cliff| / lava / lava_vent*2 great_vent""", "inferno", "storm overcast none", "spires cones", "racing", "embers", hills=9, climb=20, over="lava_arch", bridge="stone")
vibe("volcano", "VOLCANO", "Magma, Cinder, Black Rock, Ash, Furnace, "
     "Eruption, Lava Flow, Obsidian, Caldera, Smoke Ring, Ring of Fire, Sulphur, Molten, Hot Spring, Pumice, Rumble",
     "burnt_tree dead_tree ember_grass bush_dry boulders_black obsidian basalt lava_vent steam_vent ash_cone lone_volcano pickup camp",
     """lava field / black / |lava / lava_gravel / boulders_black*2
     basalt cliffs / black / cliff| / asphalt / basalt*2
     ash slope / dark / | / ash / ash_cone*2
     steam valley / ochre / | / gravel / steam_vent*2
     black beach / black / |sea / ash / sea_rocks basalt""", "sunset inferno dusk overcast", "broken overcast few", "cones", effect="embers", hills=10, climb=24, over="lava_arch")
vibe("heaven", "HEAVEN", "Cloud Nine, Seraph, Halo, Pearl, Archangel, "
     "Golden Gate, Harp, Silver Lining, Paradise Lost, White Dove, First Light, Cherub, Morning Star, Choir, Grace, "
     "Seventh Sky",
     "gold_tree blossom_white silver_tree lilies daisies cloud_puffs gold_rail doves old_columns cloud_wall",
     """pearl gates / clay / | / cloud / winged_statue gold_rail*2
     cloud road / white / | / cloud / cloud_puffs*3
     garden of columns / lush / | / marble / white_temple gold_tree*2 small_knoll tree_knoll
     sky lake / white / |lake / marble / swans lilies*2
     golden grove / clay / | / cloud / gold_tree*3 doves""", "heaven dawn", "few broken", "sky_islands", "green", hills=8, climb=20, over="pearl_gate", bridge="stone")
vibe("sky_islands", "SKY ISLANDS", "Skyhook, Floating Stone, Updraft, Windrider, Zephyr, "
     "High Wind, Cloud Hopper, Castaway, Jet Stream, Feather, Kite, Thin Air, Lost Anchor, Stratosphere, Swallow, "
     "Edge of the World",
     "jade_tree rose_tree blossom_white oak grass_green daisies boulders_moss small_knoll tree_knoll cloud_puffs doves dry_wall",
     """edge of the world / lush / drop|drop / stone_slab / small_knoll*2
     hanging gardens / lush / |drop / grass / great_knoll rose_tree*2
     wind meadow / grass / | / asphalt / white_mill daisies*2
     cloud falls / lush / |drop / asphalt / waterfall cloud_puffs
     sky temple / grass / drop| / marble / white_temple jade_tree""", "heaven morning noon golden", "few broken", "sky_islands", hills=10, climb=26, bridge="stone", over="pearl_gate")
vibe("crystal_valley", "CRYSTAL VALLEY", "Amethyst, Prism, Quartz, Geode, Sapphire, "
     "Diamond, Emerald Vein, Rose Quartz, Kaleidoscope, Facet, Opal, Moonstone, Glass Mountain, Topaz, Lapis, Gemstone",
     "violet_tree silver_tree glow_flowers crystals_violet crystals_blue crystals_rose slate_stacks boulders crystal_hill foxes",
     """violet geode / dark / cliff| / stone_slab / crystals_violet*3
     rose quartz / clay / | / gravel / crystals_rose*2 great_crystal
     sapphire shore / dark / |lake / asphalt / crystals_blue*3
     glowing wood / moss / | / dirt / violet_tree*2 glow_flowers*2
     shard hills / rock / | / asphalt / crystal_hill*2 slate_stacks""", "dusk starry dawn", "none few", "spires", "neon", "fireflies", hills=8, over="ice_arch", bridge="steel")
vibe("haunted", "HAUNTED", "Banshee, Raven, Black Cat, Witching Hour, Bogeyman, "
     "Poltergeist, Full Moon, Cobweb, Black Candle, Headless Rider, Midnight Bell, Crooked House, Pumpkin King, "
     "Howling, Skeleton, Nightmare",
     "witch_tree dead_tree willow bush_red grass_green boulders_moss crooked_house crooked_house_tall graves old_fence iron_lamps crows pumpkins skulls_posts",
     """graveyard / moss / | / dirt / graves*2 witch_tree
     crooked street / dark / | / cobbles / crooked_house crooked_house_tall town
     black lake / moss / |lake / wet_asphalt / witch_tree*2
     pumpkin field / autumn / | / dirt / pumpkin_patch*2 crows
     dark castle / dark / | / stone_slab / dark_castle dead_tree*2""", "night mist dusk", "broken overcast", "castles forest", effect="fireflies", hills=7, over="stone_gate")
# ---------------------------------------------------------------- the country
vibe("vineyards", "VINEYARDS", "Chianti, Barrel, Grand Cru, Vintage, Sommelier, "
     "Sangiovese, Old Vine, Grape Harvest, Cork, Sunday Lunch, Villa, Bacchus, Tuscan Sun, Olive Press, Rosso, Truffle",
     "cypress olive poplar stone_pine poppies vineyard medit_ochre medit_cream dry_wall wine_barrels ox_cart red_tractor strollers horses hay_bales",
     """vine rows / dry / | / asphalt / vineyard*2 cypress
     hill village / paved / | / cobbles / medit_ochre medit_cream town
     cypress road / grass / | / asphalt / cypress*3
     river mill / grass / |lake / asphalt / poplar*2 medit_cream
     poppy fields / grass / | / dirt / poppies*3 wheat""", WARM, "few clear", "hills castles", hills=9)
vibe("tulips", "TULIPS", "Windmill, Tulip, Clog, Dyke, Polder, "
     "Canal, Red Tulip, Bicycle, Flower Market, Gouda, Flat Country, Orange, Blue Tile, Spring Parade, Stork, Lowland",
     "poplar willow bush tulips_red tulips_yellow tulips_pink gabled_brick gabled_blue picket_fence hedge dairy_cows rowing_boats swans strollers scooters",
     """tulip rows / grass / | / brick / tulips_red tulips_yellow windmill
     canal / grass / |lake / brick / gabled_blue rowing_boats poplar
     dairy farm / lush / | / asphalt / dairy_cows windmill
     canal town / paved / |lake / brick / gabled_brick gabled_blue town
     flower market / paved / | / cobbles / market gabled_cream town""", BRIGHT + " dawn", "few broken", "low", hills=1, climb=3, bridge="wood")
vibe("lavender", "LAVENDER", "Provence, Violet Hour, Honeybee, Mistral, "
     "Bumblebee, Purple Haze, Cicada, Summer Field, Sun Hat, Old Abbey, Soap Maker, Sunflower, Long Lunch, Lilac, "
     "Warm Stone",
     "cypress olive oak lavender poppies medit_cream stone_cottage dry_wall ox_cart strollers sheep hay_bales wine_barrels boulders",
     """purple rows / dry / | / asphalt / lavender*3
     stone farm / tan / | / dirt / stone_cottage lavender dry_wall
     village on the hill / paved / | / cobbles / medit_cream stone_cottage town
     gorge road / rock / cliff|lake / asphalt / olive canoes
     sunflowers / grass / | / asphalt / sunflowers*3 wheat""", WARM, "clear few", "hills alps", hills=8)
vibe("rice_terraces", "RICE TERRACES", "Monsoon, Green Step, Lotus, Buffalo, "
     "Water Mirror, Straw Hat, Rice Bowl, Dragonfly, Emerald Stair, Morning Mist, Paddy, Golden Harvest, Gecko, "
     "Rain Drum, White Heron",
     "coconut_palm banana bamboo jungle_tree fern rice_steps thatch_hut china_house ox_cart field_hands scooters herons canoes boulders_moss",
     """green steps / lush / |drop / asphalt / rice_steps*3
     palm village / earth / | / dirt / thatch_hut*2 banana
     paddy flats / lush / |lake / asphalt / field_hands herons reeds
     jungle ridge / jungle / cliff| / mud / jungle_tree fern*2
     temple pond / lush / |lake / stone_slab / sunken_temple lilies""", "morning mist golden dawn", "few broken overcast", "karst forest", hills=10, climb=26, bridge="wood")
vibe("funfair", "FUNFAIR", "Carousel, Big Top, Candyfloss, Jackpot, Ringmaster, "
     "Ferris Wheel, Rollercoaster, Popcorn, Bumper Car, Hall of Mirrors, Fortune Teller, Merry-Go-Round, Fireworks, "
     "Toffee Apple, Clown, Ghost Train",
     "poplar oak bush daisies bulb_strings race_flags market fruit_stand parked_classic crowd strollers hoarding_retro picket_fence crates",
     """big wheel / grass / | / asphalt / big_wheel bulb_strings*2 crowd
     circus field / grass / | / dirt / big_top race_flags
     pier / sand / |sea / wood / carousel bulb_strings parasols
     toy town / paved / | / brick / latin_yellow latin_blue latin_red town
     balloon meadow / grass / | / asphalt / balloons poplar*2""", "dusk golden night", "few clear", "hills sea", "neon", hills=3, climb=6, over="bunting bulb_arch", bridge="wood")
vibe("green_hills", "GREEN HILLS", "Green Hill, Iron Meadow, Bull, Sunday Drive, Clover, "
     "Shepherd, Country Lane, Red Barn, Hay Bale, Buttercup, Village Green, Skylark, Picnic, Old Oak, Tractor, "
     "Hedgehog",
     "oak beech birch bush daisies boulders farmhouse stone_cottage barn_red wood_fence hedge dry_wall cows sheep horses hay_bales red_tractor wheat crops",
     """rolling farms / grass / | / asphalt / crops*2 farmhouse
     oak lanes / lush / | / asphalt / oak*2 hedge
     mill pond / grass / |lake / asphalt / white_mill swans
     sheep downs / grass / | / asphalt / sheep dry_wall
     country village / grass / | / asphalt / stone_cottage town village_church""", WARM, "few broken", "hills", hills=8)
vibe("grand_prix", "GRAND PRIX", "Speedway, Pole Position, Checkered, Full Throttle, Pit Lane, "
     "Slipstream, Chequered, Fastest Lap, Podium, Redline, Champion, Front Row, Hot Lap, Victory, Grandstand, "
     "Photo Finish",
     "poplar pine bush grass_green race_flags pit_boards hoarding white_fence parked_car city_bus crowd strollers street_lamps drums",
     """pit straight / grass / | / asphalt / pit_boards*2 crowd race_flags
     forest esses / lush / | / asphalt / pine*3
     lakeside / grass / |lake / asphalt / yacht hoarding
     stadium / grass / | / asphalt / crowd*2 hoarding flats
     infield / grass / | / concrete / race_flags white_fence""", BRIGHT + " golden night", "few broken clear", "hills skyline", "racing", hills=4, climb=10, over="race_gantry", bridge="concrete")
vibe("steppe", "STEPPE", "Nomad, Silk Road, Wild Horse, Blue Sky, Khan, "
     "Eagle Hunter, Endless Grass, Felt Tent, Golden Horde, Wandering, High Plain, Falcon, Lone Rider, Caravanserai, "
     "Wide Open, Thunder Hoof",
     "poplar grass_gold bush_dry boulders yurts horses camels sheep ox_cart ranch_fence snow_crag snow_peaks crag",
     """wide steppe / steppe / | / dirt / horses grass_gold*2
     yurt camp / grass / | / grass / yurts*2 sheep
     blue lake / steppe / |lake / gravel / grass_gold horses
     red canyon / redearth / cliff| / gravel / boulders_red striped_ridge
     high pass / rock / |drop / gravel / boulders*2 snow_crag""", "morning noon golden afternoon", "few clear", "alps low", hills=8, climb=24, bridge="wood")


def pick(rng, choices):
    return choices[int(rng.integers(0, len(choices)))]


def words(kit, vibe, scene, rng):
    """What one scene of a track is dressed with (placer.py): what must be there, and a few of each job from the
    vibe's pool. Things of the water only where there is water, and houses only if the scene is lived in."""
    must = scene["must"].split()
    names = {w.partition("*")[0] for w in must}
    have = {}
    for name in names - {"town"}:
        have[kit[name].job] = have.get(kit[name].job, 0) + 1
    wet = any(side in ("sea", "lake") for side in scene["land"].split("|"))
    out = list(must)
    for name in rng.permutation([w.partition("*")[0] for w in vibe.pool]):
        job = kit[str(name)].job
        if name in names or have.get(job, 0) >= KINDS.get(job, 0) or ((job == "water" or name == "rowing_boats") and not wet) or (job == "show" and rng.random() < 0.5):
            continue
        have[job] = have.get(job, 0) + 1
        out.append(str(name))
    return " ".join(out)
