# Assets

Written by `game/tools/febbre/world/docs.py`. Two sets that never mix:

- **Reusable** (`models/kit`): the only things the track generator may place. World Tour uses them too.
- **World Tour only** (`models/tracks/<track>`): landmarks and local things, each used by its one track.

`game/tests/tools/test_models.py` and `test_vibes.py` fail if a generated track could get a World Tour thing.

## Reusable (349)

### edge

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `boardwalk` | 16.1 × 2.92 × 3.2 | 408 | coast, harbour, swamp |
| `bulb_strings` | 27.2 × 5.32 × 0.305 | 764 | fair, festive, village |
| `castle_wall` | 10 × 4.92 × 1.58 | 1032 | medieval, village |
| `city_poles` | 0.587 × 8.24 × 2.2 | 376 | city, japan, village |
| `dry_wall` | 12 × 1.69 × 0.828 | 432 | meadow, medieval, medit, mountain, rustic, village |
| `earth_wall` | 12 × 2.1 × 0.819 | 600 | arab, desert, dry, latin, village |
| `gold_rail` | 12.2 × 1.48 × 0.209 | 436 | fantasy, holy, sky |
| `hedge` | 10 × 1.76 × 1.49 | 204 | city, cosy, meadow, village |
| `iron_lamps` | 0.722 × 5.46 × 0.722 | 178 | city, old, village |
| `long_banners` | 8.89 × 6.55 × 0.171 | 270 | china, fair, festive, japan, medieval, village |
| `mosaic_walk` | 16 × 0.35 × 4.1 | 312 | city, coast, latin |
| `neon_posts` | 0.7 × 5.7 × 0.57 | 104 | city, coast, future, neon |
| `old_fence` | 10.2 × 1.37 × 0.209 | 200 | eerie, hollow, lonely, swamp |
| `paper_lanterns` | 4.2 × 3.3 × 0.68 | 522 | china, city, festive, japan, village |
| `picket_fence` | 10.2 × 1.37 × 0.22 | 720 | cosy, rustic, village |
| `prayer_flags` | 10.3 × 4.01 × 0.817 | 666 | asia, holy, mountain |
| `race_flags` | 10.8 × 5.51 × 0.416 | 280 | city, coast, fair, harbour, meadow |
| `ranch_fence` | 12.2 × 1.58 × 0.209 | 228 | canyon, desert, savanna, west |
| `skulls_posts` | 10.2 × 2.11 × 0.209 | 200 | infernal, volcanic |
| `snow_poles` | 13.7 × 4.95 × 1.71 | 448 | cold, mountain, snow |
| `snow_wall` | 14 × 1.76 × 2.16 | 528 | cold, snow |
| `stone_lanterns` | 0.932 × 2.2 × 0.961 | 192 | forest, japan, mountain, village |
| `street_lamps` | 0.722 × 7.56 × 0.722 | 178 | city, harbour, modern |
| `white_fence` | 12.2 × 1.37 × 0.209 | 428 | coast, glam, meadow |
| `white_wall` | 12 × 1.6 × 0.819 | 456 | coast, hot, medit, village |
| `wire_poles` | 0.586 × 9.19 × 2.2 | 376 | canyon, desert, meadow, rustic, savanna, west |
| `wood_fence` | 12.2 × 1.37 × 0.209 | 332 | forest, meadow, mountain, rustic |

### far

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `balloons` | 142 × 42 × 61.1 | 1390 | canyon, day, fair, festive, meadow |
| `far_city` | 61.9 × 73.6 × 22.2 | 2776 | city, coast, harbour, modern, neon |
| `lone_volcano` | 225 × 78 × 219 | 264 | jungle, savanna, volcanic |
| `mesas` | 142 × 58 × 139 | 374 | canyon, desert, west |
| `snow_peaks` | 200 × 70.9 × 84 | 819 | alpine, meadow, mountain, snow |
| `snow_volcano` | 263 × 88 × 258 | 286 | japan, latin, mountain |

### field

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `agave_rows` | 10.6 × 1.81 × 8.85 | 918 | canyon, day, desert, dry, hot, latin |
| `crops` | 16 × 1.23 × 12 | 2220 | day, meadow, rustic, village |
| `lavender` | 16 × 1.13 × 12 | 2588 | day, meadow, medit |
| `pumpkin_patch` | 11.2 × 1.18 × 3.86 | 2200 | autumn, day, hollow, meadow, rustic |
| `rice_steps` | 30.2 × 13.2 × 30.6 | 1740 | asia, china, day, japan, mountain, village, wet |
| `tea_rows` | 16 × 1.34 × 14 | 2588 | asia, china, day, japan, mountain, village, wet |
| `tulips_pink` | 16 × 0.973 × 12 | 2220 | day, meadow, old, rustic, spring |
| `tulips_red` | 16 × 0.973 × 12 | 2220 | day, meadow, old, rustic, spring |
| `tulips_yellow` | 16 × 0.973 × 12 | 2220 | day, meadow, old, rustic, spring |
| `vineyard` | 16.1 × 2.35 × 12 | 2636 | day, meadow, medit, village |
| `wheat` | 16 × 1.44 × 12 | 2220 | day, dry, meadow, rustic |

### house

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `adobe` | 9.48 × 4.7 × 7.92 | 372 | canyon, desert, dry, latin, village, west |
| `adobe_pale` | 8.48 × 4.7 × 7.92 | 372 | arab, desert, dry, latin, village |
| `arab_house` | 8.48 × 4.7 × 8.92 | 588 | arab, city, desert, dry, village |
| `arab_house_white` | 7.48 × 4.7 × 7.92 | 492 | arab, city, coast, village |
| `barn_red` | 14 × 9.98 × 10.4 | 518 | meadow, rustic, west |
| `chalet` | 11 × 7.3 × 9.36 | 722 | alpine, cosy, meadow, mountain |
| `chalet_snow` | 11 × 7.3 × 9.36 | 722 | alpine, cold, cosy, snow |
| `china_house` | 9.9 × 6.78 × 8.36 | 432 | china, city, mountain, village |
| `china_shops` | 10.7 × 9.32 × 11.6 | 1748 | china, city, village |
| `crooked_house` | 14.6 × 17.9 × 10.6 | 836 | eerie, hollow |
| `crooked_house_tall` | 14.6 × 17.9 × 10.6 | 836 | eerie, hollow |
| `deco_lemon` | 15.8 × 16.2 × 13.4 | 1174 | city, coast, deco, glam, hot |
| `deco_lilac` | 13.8 × 16.2 × 13.4 | 1126 | city, coast, deco, glam, hot |
| `deco_mint` | 15.8 × 16.2 × 13.4 | 1198 | city, coast, deco, glam, hot |
| `deco_rose` | 15.8 × 16.2 × 13.4 | 1162 | city, coast, deco, glam, hot |
| `earth_fort` | 13.6 × 10.3 × 11.5 | 2810 | arab, canyon, desert, dry |
| `farmhouse` | 11 × 6.92 × 8.36 | 602 | cosy, meadow, rustic, village |
| `flats` | 14.5 × 18.9 × 12.4 | 3080 | city |
| `flats_brick` | 13.5 × 19.9 × 11.5 | 2828 | city, old |
| `future_block` | 14.5 × 42 × 14.5 | 302 | city, future, night |
| `gabled_blue` | 7 × 11.5 × 10.4 | 818 | city, harbour, old, village |
| `gabled_brick` | 7 × 11.5 × 10.4 | 818 | city, harbour, old, village |
| `gabled_cream` | 7.5 × 11.5 × 10.4 | 818 | city, harbour, old, village |
| `general_store` | 11.7 × 8.85 × 11.3 | 832 | canyon, desert, village, west |
| `ghost_saloon` | 11.7 × 8.85 × 11.3 | 844 | canyon, desert, eerie, lonely, west |
| `glass_tower` | 16.5 × 58.9 × 15.5 | 344 | city, glam, modern |
| `japan_house` | 9.9 × 6.78 × 8.36 | 432 | forest, japan, mountain, village |
| `japan_house_dark` | 8.9 × 6.78 × 8.36 | 720 | city, japan, village |
| `japan_house_snow` | 10 × 9.86 × 8.36 | 434 | cold, japan, snow, village |
| `japan_shops` | 13.4 × 8.38 × 8.78 | 2344 | city, japan, village |
| `latin_blue` | 8 × 7.3 × 9.36 | 578 | city, hot, latin, village |
| `latin_green` | 7.5 × 7.3 × 9.36 | 578 | city, hot, latin, village |
| `latin_red` | 9 × 7.3 × 9.36 | 434 | city, hot, latin, village |
| `latin_white` | 9 × 7.3 × 9.36 | 722 | city, latin, village |
| `latin_yellow` | 8 × 7.3 × 9.36 | 578 | city, hot, latin, village |
| `log_cabin` | 9 × 6.54 × 7.36 | 386 | cosy, forest, mountain |
| `log_cabin_snow` | 9 × 6.54 × 7.36 | 386 | cold, cosy, snow |
| `medit_cream` | 7.9 × 6.78 × 8.36 | 576 | coast, medit, village |
| `medit_ochre` | 8.9 × 6.78 × 8.36 | 1032 | coast, medit, village |
| `medit_rose` | 8.9 × 6.78 × 8.36 | 1032 | coast, medit, village |
| `neon_tower` | 15.5 × 61.2 × 14.5 | 362 | city, neon, night |
| `neon_tower_teal` | 13.5 × 46.8 × 13.5 | 326 | city, neon, night |
| `nordic_ochre` | 9 × 6.54 × 7.36 | 722 | coast, cold, harbour, nordic, snow, village |
| `nordic_red` | 9 × 6.54 × 7.36 | 434 | coast, cold, harbour, nordic, snow, village |
| `nordic_white` | 10 × 6.54 × 7.36 | 434 | coast, cold, harbour, nordic, snow, village |
| `office` | 15.5 × 32.9 × 13.5 | 260 | city, modern |
| `old_bank` | 9.7 × 8.85 × 11.3 | 832 | canyon, desert, village, west |
| `palm_shelter` | 9.19 × 3.91 × 7.55 | 588 | coast, cosy, hot, jungle |
| `pod_homes` | 21.4 × 17.1 × 12.1 | 1612 | city, crystal, future |
| `saloon` | 11.7 × 8.85 × 11.3 | 976 | canyon, desert, village, west |
| `shack` | 7 × 4.78 × 6.31 | 344 | desert, harbour, lonely, savanna, swamp |
| `stone_cottage` | 9 × 9.06 × 7.36 | 386 | cosy, meadow, medieval, mountain, rustic, village |
| `stone_tower` | 15.5 × 56.4 × 14.5 | 350 | city, glam, old |
| `thatch_hut` | 6.54 × 6.8 × 6.58 | 402 | africa, asia, coast, hot, jungle, savanna, village |
| `timbered` | 8 × 9.86 × 8.36 | 578 | alpine, cosy, medieval, village |
| `timbered_ochre` | 8 × 9.86 × 8.36 | 818 | alpine, cosy, medieval, village |
| `turf_house` | 9 × 6.44 × 7.36 | 458 | coast, cold, meadow, mountain, nordic |
| `warehouse` | 17.5 × 10.2 × 12.9 | 510 | city, harbour |
| `warehouse_brick` | 16 × 10.6 × 13.4 | 1010 | city, harbour, old |
| `white_cube` | 7.48 × 4.7 × 6.92 | 492 | coast, hot, medit, village |
| `white_dome` | 6.48 × 7.2 × 6.92 | 394 | coast, hot, medit, village |

### land

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `ash_cone` | 69.5 × 29 × 67.6 | 264 | infernal, volcanic |
| `butte` | 40.7 × 33 × 39.7 | 374 | canyon, desert, dry, west |
| `cloud_wall` | 45 × 6.98 × 18.7 | 976 | fantasy, holy, sky |
| `crag` | 56.7 × 26 × 23.3 | 264 | coast, mountain |
| `crystal_hill` | 17.8 × 17.5 × 16.6 | 495 | crystal, fantasy |
| `dune` | 72 × 13 × 37.4 | 96 | coast, desert, dry, hot |
| `green_karst` | 63.4 × 34.1 × 28.4 | 816 | asia, china, coast, hot, jungle, mountain, wet |
| `red_dune` | 80 × 16.1 × 41.6 | 96 | canyon, desert, dry, hot |
| `snow_crag` | 60.8 × 33 × 59.6 | 286 | cold, mountain, snow |
| `snow_drift` | 48 × 7.75 × 25 | 96 | cold, snow |
| `striped_ridge` | 68 × 23.4 × 37.4 | 1020 | canyon, desert, dry |
| `tree_knoll` | 62.8 × 32.2 × 63.6 | 1976 | fantasy, sky |

### life

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `antelopes` | 8.29 × 1.82 × 6.43 | 2106 | africa, day, hot, savanna |
| `bathers` | 10.1 × 1.32 × 3.95 | 1720 | coast, day, hot |
| `camels` | 10.2 × 3.71 × 8.62 | 1926 | arab, day, desert, hot |
| `cowhands` | 8.79 × 2.25 × 2.68 | 2364 | canyon, day, desert, west |
| `cows` | 7.34 × 2.24 × 6 | 2610 | alpine, day, meadow, mountain, rustic |
| `crowd` | 7.66 × 2 × 2.58 | 2208 | city, fair, festive, village |
| `crows` | 25.8 × 2.3 × 18 | 784 | eerie, hollow |
| `dairy_cows` | 7.34 × 2.12 × 6 | 2286 | day, meadow, rustic |
| `deer` | 7.16 × 2.1 × 5.79 | 2106 | forest, meadow |
| `doves` | 23.7 × 1.61 × 14.4 | 686 | holy, sky, village |
| `field_hands` | 8.39 × 1.92 × 3.01 | 1616 | asia, china, day, meadow, village, wet |
| `flamingos` | 9.94 × 1.12 × 6.16 | 1746 | coast, hot, savanna, swamp |
| `foxes` | 3.46 × 0.788 × 1 | 1464 | forest, meadow, snow |
| `goats` | 4.32 × 1.2 × 3.48 | 2466 | day, dry, medit, mountain, village |
| `gulls` | 27.5 × 1.76 × 16.6 | 686 | coast, harbour |
| `herons` | 10.3 × 1.11 × 5.99 | 776 | jungle, swamp, wet |
| `horses` | 14.7 × 2.81 × 9.35 | 2536 | day, meadow, savanna, steppe, west |
| `llamas` | 7.07 × 2.22 × 5.77 | 2286 | day, desert, latin, mountain |
| `parrots` | 20.9 × 1.18 × 9.72 | 640 | hot, jungle |
| `penguins` | 7.44 × 0.842 × 5.17 | 2384 | cold, snow |
| `pilgrims` | 5.3 × 1.9 × 2.12 | 1448 | holy, japan, mountain |
| `reindeer` | 7.16 × 1.98 × 5.75 | 2106 | cold, snow |
| `robed_walkers` | 5.06 × 1.91 × 1.73 | 1304 | arab, desert, village |
| `sheep` | 11.4 × 1.21 × 5.09 | 4590 | coast, day, meadow, mountain |
| `strollers` | 5.33 × 2 × 2 | 1840 | city, coast, day, village |
| `zebras` | 7.13 × 1.96 × 2.24 | 2484 | africa, day, hot, savanna |

### over

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `bulb_arch` | 47.4 × 13 × 2.2 | 316 | city, fair, festive, night |
| `bunting` | 41.3 × 10.8 × 0.593 | 1124 | fair, festive, meadow, village |
| `ice_arch` | 66.5 × 19.3 × 11.9 | 490 | cold, crystal, snow |
| `lava_arch` | 71.4 × 20 × 14 | 490 | infernal, volcanic |
| `neon_arch` | 47.4 × 13 × 2.2 | 316 | city, coast, future, neon, night |
| `paifang` | 46.8 × 17.9 × 6.15 | 1488 | china, city, mountain, village |
| `paper_flags` | 41.3 × 10.8 × 0.593 | 1124 | city, festive, latin, village |
| `pearl_gate` | 65.2 × 22.7 × 4.42 | 1296 | fantasy, holy, sky |
| `race_gantry` | 46.8 × 13.6 × 2.82 | 216 | city, coast, fair, harbour, meadow, modern |
| `rock_arch` | 71.4 × 17.7 × 14 | 274 | canyon, coast, desert |
| `sand_gate` | 47.2 × 14.6 × 2.37 | 744 | arab, desert, village |
| `stone_gate` | 53.6 × 17.4 × 4.6 | 888 | meadow, medieval, medit, old, village |
| `timber_gate` | 46.8 × 13.6 × 2.82 | 256 | alpine, canyon, forest, mountain, rustic, west |
| `torii` | 49.6 × 15.7 × 2.82 | 504 | coast, forest, holy, japan, mountain, village |

### prop

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `broken_columns` | 9.8 × 6.35 × 8.69 | 568 | coast, holy, lonely, meadow, medit |
| `camp` | 11.8 × 1.96 × 4.55 | 52 | forest, meadow, mountain |
| `city_bus` | 4.48 × 3.09 × 19 | 574 | city, modern |
| `clay_pots` | 6.13 × 1.36 × 2.08 | 924 | arab, desert, latin, medit, village |
| `containers` | 12.2 × 7.5 × 5.1 | 72 | harbour |
| `crates` | 6.45 × 1.02 × 2.06 | 168 | city, harbour |
| `deck_parasols` | 19.2 × 2.75 × 5.62 | 204 | coast, glam, hot, medit |
| `drums` | 5.75 × 1.05 × 1.86 | 792 | desert, harbour, volcanic |
| `fox_shrine` | 8.83 × 3.5 × 2.03 | 1088 | forest, holy, japan, mountain |
| `fruit_stand` | 6.8 × 2.72 × 2.57 | 2308 | asia, hot, jungle, village |
| `graves` | 11.6 × 1.97 × 4.06 | 648 | eerie, hollow |
| `hay_bales` | 3.56 × 1.87 × 3.44 | 96 | autumn, meadow, rustic |
| `hoarding` | 9 × 6.8 × 0.265 | 564 | canyon, city, desert, modern, west |
| `hoarding_retro` | 9 × 6.8 × 0.265 | 492 | city, coast, deco, west |
| `log_pile` | 4 × 2.4 × 2.78 | 168 | forest, mountain, rustic |
| `market` | 6.8 × 2.72 × 2.57 | 2308 | arab, city, festive, latin, medit, old, village |
| `neon_board` | 4.47 × 9.9 × 0.778 | 672 | city, coast, neon, night |
| `neon_board_teal` | 4.09 × 8.92 × 0.778 | 744 | city, neon, night |
| `nomad_tents` | 22.8 × 2.39 × 8.61 | 1000 | arab, desert, dry |
| `ox_cart` | 1.82 × 2.41 × 5.15 | 1650 | asia, latin, meadow, rustic, village |
| `parasols` | 19.2 × 2.75 × 5.62 | 272 | coast, festive, hot |
| `parked_car` | 1.97 × 1.49 × 4.3 | 432 | city, modern, village |
| `parked_classic` | 1.97 × 1.49 × 4.64 | 522 | city, coast, deco, glam, latin |
| `pickup` | 2.04 × 2.39 × 5.86 | 724 | canyon, desert, harbour, west |
| `pit_boards` | 5 × 2.3 × 0.265 | 492 | city, coast, fair, meadow |
| `red_tractor` | 2.32 × 2.86 × 3.54 | 888 | meadow, rustic |
| `rowing_boats` | 6.32 × 1.33 × 3.79 | 2092 | coast, harbour, village |
| `rusty_wreck` | 1.97 × 1.53 × 4.2 | 432 | canyon, desert, lonely, savanna, swamp |
| `scooters` | 0.85 × 1.29 × 1.91 | 694 | asia, city, hot, medit, village |
| `snowman` | 2.84 × 2.72 × 1.87 | 715 | cold, cosy, festive, snow |
| `stone_lions` | 9.59 × 3.92 × 2.67 | 2732 | china, city, holy, village |
| `surfboards` | 3.04 × 2.5 × 0.26 | 92 | coast, hot |
| `vending` | 2.9 × 1.9 × 0.839 | 1202 | city, japan, neon, night, village |
| `white_crosses` | 8.98 × 1.3 × 1.77 | 1320 | holy, latin, meadow, mountain |
| `wine_barrels` | 6.01 × 1.25 × 2.12 | 1056 | meadow, medit, village, west |
| `yurts` | 22.8 × 3.62 × 8.59 | 984 | meadow, mountain, steppe |

### rock

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `basalt` | 6.47 × 5.33 × 2.65 | 1632 | coast, volcanic |
| `boulders` | 6.04 × 2.72 × 3.91 | 179 | canyon, coast, forest, meadow, mountain |
| `boulders_black` | 6.38 × 2.87 × 4.13 | 179 | infernal, volcanic |
| `boulders_moss` | 6.04 × 2.72 × 3.91 | 179 | forest, jungle, swamp, wet |
| `boulders_red` | 6.72 × 3.02 × 4.34 | 179 | canyon, desert, dry |
| `boulders_sand` | 6.04 × 2.72 × 3.91 | 179 | coast, desert, savanna |
| `boulders_snow` | 6.38 × 2.87 × 4.13 | 179 | cold, mountain, snow |
| `cairns` | 5.93 × 1.22 × 1.86 | 448 | coast, lonely, mountain, nordic |
| `cloud_puffs` | 12.9 × 2.83 × 7.2 | 610 | fantasy, holy, sky |
| `crystals_blue` | 5.82 × 7.38 × 5.21 | 351 | crystal, fantasy |
| `crystals_rose` | 5.45 × 5.38 × 5.21 | 351 | crystal, fantasy, sky |
| `crystals_violet` | 5.51 × 6.41 × 5.78 | 399 | crystal, fantasy, hollow |
| `hoodoo` | 5.92 × 6.2 × 5.92 | 188 | canyon, desert, dry |
| `horn_rocks` | 9.98 × 8.26 × 3.22 | 448 | infernal, volcanic |
| `ice_blocks` | 9.44 × 4.32 × 3.83 | 258 | cold, snow |
| `ice_spikes` | 5.31 × 5.4 × 5.57 | 399 | cold, crystal, snow |
| `lava_vent` | 7.18 × 4.48 × 7.28 | 296 | infernal, night, volcanic |
| `obsidian` | 5.26 × 4.38 × 5.21 | 351 | infernal, volcanic |
| `salt_mounds` | 16 × 1.04 × 4.9 | 432 | desert, latin, lonely |
| `slate_stacks` | 9.29 × 10 × 6.03 | 480 | coast, mountain |
| `small_knoll` | 13.7 × 8.19 × 13.9 | 1976 | fantasy, sky |
| `standing_stones` | 17.1 × 4.08 × 2.11 | 80 | eerie, hollow, meadow, medieval, nordic |
| `steam_vent` | 5.41 × 0.84 × 7.15 | 192 | volcanic |

### show

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `big_top` | 34.5 × 16.3 × 22.4 | 1368 | fair, festive |
| `big_wheel` | 32.6 × 34.8 × 6.14 | 2644 | city, coast, fair, festive |
| `carousel` | 14.6 × 9.45 × 14.4 | 2860 | fair, festive |
| `castle` | 28.4 × 26.4 × 13.4 | 1628 | meadow, medieval, mountain, village |
| `colossus` | 4.4 × 22.4 × 4.4 | 148 | arab, desert, holy |
| `dark_castle` | 33.5 × 31.1 × 15.7 | 1724 | eerie, hollow, infernal, volcanic |
| `dark_pagoda` | 9.68 × 26.7 × 9.68 | 4084 | city, japan, village |
| `dome_colony` | 72 × 29.7 × 21.2 | 3052 | city, crystal, desert, future |
| `domed_chapel` | 8.1 × 13.7 × 12.8 | 1156 | coast, holy, hot, medit, village |
| `giant_toadstools` | 14.7 × 10.2 × 13.9 | 3120 | fantasy, forest |
| `great_crystal` | 14.1 × 20.5 × 15 | 495 | crystal, fantasy |
| `great_horns` | 26.7 × 20.6 × 8.51 | 784 | infernal, volcanic |
| `great_kasbah` | 24.6 × 17.2 × 18.6 | 3390 | arab, canyon, desert, dry |
| `great_knoll` | 49 × 25.1 × 49.7 | 1976 | fantasy, sky |
| `great_statue` | 15.5 × 18.7 × 6.72 | 618 | coast, holy, jungle, latin, mountain |
| `great_tree` | 23.1 × 26.3 × 19.6 | 246 | fantasy, forest, meadow |
| `great_vent` | 21.4 × 13.4 × 21.8 | 296 | infernal, volcanic |
| `harbour_crane` | 9.6 × 31.1 × 22.7 | 204 | harbour |
| `ice_castle` | 33.5 × 31.1 × 15.7 | 1724 | cold, crystal, fantasy, snow |
| `jade_pagoda` | 10.4 × 35.3 × 10.4 | 5612 | china, coast, mountain, village |
| `lighthouse` | 7.74 × 33.6 × 7.74 | 918 | coast, harbour |
| `lighthouse_stone` | 7.74 × 29.6 × 7.74 | 862 | coast, lonely, wild |
| `longship_ashore` | 18.3 × 10.6 × 8.16 | 934 | coast, cold, nordic |
| `mission` | 9.32 × 17.1 × 16.2 | 2352 | canyon, desert, latin, village, west |
| `mosque` | 25.9 × 24.9 × 19.1 | 6138 | arab, city, desert, holy, village |
| `neon_motel` | 8.35 × 11.6 × 0.69 | 1254 | canyon, desert, neon, night, west |
| `neon_palace` | 5.52 × 15.7 × 0.778 | 612 | city, coast, glam, neon, night |
| `observatory` | 34.3 × 10.1 × 12.8 | 1860 | mountain, snow |
| `old_columns` | 20.2 × 11.1 × 8.68 | 1472 | coast, holy, meadow, medit |
| `old_steamer` | 41.4 × 9.65 × 4.04 | 2551 | canyon, desert, savanna, west |
| `red_pagoda` | 10.3 × 27.2 × 10.3 | 4084 | forest, japan, mountain, village |
| `rocket` | 7.05 × 22 × 8.14 | 172 | city, crystal, desert, future |
| `snow_church` | 9.1 × 26.2 × 18.1 | 1956 | alpine, cold, nordic, snow, village |
| `space_port` | 55.6 × 10.1 × 12.8 | 2468 | city, desert, future, mountain |
| `stone_circle` | 20.7 × 6.16 × 18.8 | 204 | eerie, hollow, meadow, medieval, nordic |
| `sunken_temple` | 37.3 × 25.4 × 37.3 | 1484 | jungle, wild |
| `tiled_temple` | 19.8 × 8.65 × 11.8 | 1848 | china, holy, mountain, village |
| `toadstools_blue` | 11.8 × 9.23 × 12.1 | 2600 | crystal, fantasy, forest, hollow |
| `village_church` | 9.1 × 21 × 18.1 | 1926 | alpine, meadow, mountain, rustic, village |
| `water_tank` | 8.2 × 20.3 × 8.18 | 816 | canyon, desert, savanna, west |
| `waterfall` | 52 × 43.8 × 45.6 | 4536 | forest, jungle, mountain, wet |
| `white_mill` | 11.6 × 16.2 × 7.32 | 1222 | coast, medit |
| `white_temple` | 21.8 × 13.5 × 13.8 | 1864 | coast, holy, medit, mountain |
| `wind_pump` | 7.49 × 12.9 × 5.95 | 1044 | canyon, desert, savanna, west |
| `wind_turbine` | 32 × 50.6 × 5.48 | 194 | coast, meadow, modern, mountain |
| `windmill` | 14.4 × 20.1 × 9.12 | 1222 | meadow, old, rustic |
| `winged_statue` | 9.34 × 11.1 × 5.26 | 808 | holy, sky |

### tree

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `acacia` | 11.1 × 8.29 × 10.5 | 532 | africa, dry, hot, savanna |
| `bamboo` | 4.36 × 10.9 × 5.62 | 1020 | asia, china, japan, jungle, village |
| `beech` | 7.86 × 14 × 8.29 | 522 | forest, meadow |
| `birch` | 4.12 × 9.79 × 4.34 | 522 | cold, forest, meadow, snow |
| `birch_gold` | 4.31 × 9.82 × 4.54 | 522 | autumn, cold, forest, meadow |
| `blossom_white` | 4.87 × 5.87 × 5.13 | 522 | meadow, spring, village |
| `burnt_tree` | 2.44 × 6.31 × 2.71 | 232 | infernal, volcanic |
| `citrus` | 3.74 × 4.51 × 3.95 | 522 | hot, latin, medit, village |
| `coconut_palm` | 8.42 × 11 × 8.66 | 552 | coast, hot, jungle |
| `cypress` | 1.42 × 12.1 × 1.41 | 88 | coast, meadow, medit, village |
| `date_palm` | 6.78 × 10.6 × 6.45 | 678 | arab, desert, hot |
| `dead_tree` | 2.13 × 5.52 × 2.37 | 232 | desert, lonely, savanna, swamp |
| `fan_leaf_palm` | 10.6 × 7.06 × 0.57 | 452 | hot, jungle, wet |
| `fan_palm` | 4.26 × 11.6 × 4.21 | 454 | desert, hot, savanna, swamp |
| `fern_tree` | 4.76 × 5.45 × 4.78 | 284 | jungle, wet |
| `frost_tree` | 5.62 × 8.24 × 5.92 | 522 | cold, snow |
| `ginkgo` | 2.63 × 10.1 × 2.6 | 88 | autumn, china, city, japan, village |
| `gold_tree` | 6.37 × 8.37 × 6.71 | 522 | fantasy, holy, sky |
| `gum` | 7.59 × 16.5 × 7.56 | 374 | coast, hot, savanna |
| `jade_tree` | 8.24 × 11.4 × 8.68 | 522 | crystal, fantasy, forest |
| `jungle_giant` | 13.6 × 21.2 × 11.6 | 246 | hot, jungle, wet, wild |
| `jungle_tree` | 8.61 × 12.3 × 9.07 | 522 | hot, jungle, wet |
| `larch_gold` | 4.34 × 14.2 × 4.33 | 376 | autumn, cold, forest, mountain |
| `maple_orange` | 5.99 × 7.4 × 6.31 | 522 | autumn, forest, mountain, village |
| `maple_red` | 5.99 × 7.4 × 6.31 | 522 | autumn, forest, mountain, village |
| `oak` | 6.74 × 9.33 × 7.1 | 522 | cosy, forest, meadow, village |
| `oak_gold` | 6.93 × 9.36 × 7.3 | 522 | autumn, cosy, forest, meadow, village |
| `olive` | 5.06 × 5.45 × 5.33 | 522 | coast, dry, meadow, medit |
| `pine` | 5.09 × 12 × 5.09 | 376 | forest, meadow, mountain |
| `pine_tall` | 6.04 × 19.6 × 6.03 | 376 | forest, mountain, wild |
| `poplar` | 2.08 × 15.1 × 2.06 | 88 | meadow, village |
| `redwood` | 8.49 × 34.5 × 8.48 | 456 | forest, wild |
| `rose_tree` | 10.2 × 9.63 × 9.67 | 532 | crystal, fantasy, forest, sky |
| `royal_palm` | 9.38 × 14.9 × 9.65 | 580 | city, coast, glam, hot |
| `sakura` | 6.37 × 7.02 × 6.71 | 522 | japan, meadow, mountain, spring, village |
| `sakura_pale` | 5.62 × 8.24 × 5.92 | 522 | japan, meadow, mountain, spring, village |
| `silver_tree` | 2.19 × 11.1 × 2.17 | 88 | fantasy, holy, sky |
| `snow_pine` | 5.09 × 13.1 × 5.09 | 376 | cold, mountain, snow |
| `spruce` | 3.4 × 16.4 × 3.39 | 376 | cold, forest, mountain |
| `stone_pine` | 9.3 × 9.54 × 8.83 | 532 | coast, medit, village |
| `swamp_snag` | 2.74 × 7.1 × 3.05 | 232 | lonely, swamp, wet |
| `violet_tree` | 7.11 × 9.39 × 7.5 | 522 | crystal, fantasy, forest |
| `willow` | 8.06 × 8.51 × 7.98 | 372 | meadow, swamp, wet |
| `witch_tree` | 3.35 × 8.68 × 3.73 | 232 | eerie, hollow |

### under

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `agave` | 2.48 × 1.82 × 2.29 | 132 | canyon, desert, dry, hot, latin |
| `azalea` | 1.55 × 1.31 × 2.05 | 366 | japan, mountain, spring, village |
| `banana` | 4.01 × 3.14 × 3.66 | 354 | hot, jungle, village, wet |
| `bougainvillea` | 2.02 × 1.7 × 2.67 | 366 | coast, hot, latin, medit, village |
| `bush` | 1.74 × 1.43 × 2.32 | 168 | coast, forest, meadow, mountain, village |
| `bush_dry` | 1.42 × 1.17 × 1.9 | 168 | canyon, desert, dry, savanna |
| `bush_red` | 1.58 × 1.3 × 2.11 | 168 | autumn, forest, mountain |
| `bush_snow` | 1.58 × 1.3 × 2.11 | 168 | cold, snow |
| `daisies` | 5.01 × 0.576 × 2.95 | 400 | day, meadow, mountain |
| `dune_grass` | 1.38 × 1.13 × 1.32 | 18 | coast, desert |
| `ember_grass` | 1.38 × 0.902 × 1.32 | 18 | infernal, volcanic |
| `fern` | 1.84 × 1.01 × 1.97 | 24 | forest, jungle, swamp, wet |
| `glow_flowers` | 4.99 × 1.49 × 3.8 | 400 | crystal, fantasy, forest, night, sky |
| `grass_gold` | 1.38 × 1.01 × 1.32 | 18 | canyon, dry, meadow, savanna |
| `grass_green` | 1.38 × 0.789 × 1.32 | 18 | coast, forest, meadow, mountain, swamp |
| `heather` | 1.24 × 1.05 × 1.64 | 366 | coast, cold, meadow, mountain |
| `hydrangea` | 1.4 × 1.18 × 1.85 | 366 | coast, village, wet |
| `lilies` | 5.13 × 0.768 × 3.93 | 400 | fantasy, holy, sky |
| `lupins` | 5.9 × 1.34 × 4.06 | 440 | cold, day, meadow, mountain |
| `pampas` | 2.07 × 2.48 × 1.98 | 18 | meadow, savanna |
| `poppies` | 5.95 × 0.576 × 4.12 | 440 | day, meadow, medit |
| `prickly_pear` | 1.29 × 2.64 × 0.534 | 374 | canyon, desert, dry, hot |
| `pumpkins` | 3.47 × 1.18 × 2.59 | 1100 | autumn, hollow, village |
| `reeds` | 1.61 × 2.14 × 1.72 | 24 | coast, swamp, wet |
| `sagebrush` | 1.64 × 1.07 × 1.56 | 224 | canyon, desert, dry, west |
| `saguaro` | 2.49 × 6.04 × 0.922 | 830 | canyon, desert, dry, hot, latin, west |
| `small_toadstools` | 1.51 × 1.71 × 2.16 | 1560 | fantasy, forest, hollow |
| `snow_grass` | 1.15 × 0.677 × 1.1 | 18 | cold, snow |
| `sunflowers` | 6.74 × 1.92 × 3.75 | 400 | day, meadow, rustic |
| `tumbleweed` | 1.65 × 1.63 × 1.55 | 570 | canyon, desert, dry, lonely, west |

### water

| Asset | Size (m) | Triangles near | Tags |
|---|---|---|---|
| `canoes` | 8.93 × 1.33 × 6.18 | 2092 | forest, jungle, swamp |
| `cargo_ship` | 44.2 × 14.9 × 11.1 | 1426 | harbour, modern |
| `dhows` | 10 × 11.6 × 3.51 | 774 | arab, coast, desert |
| `fishing_boats` | 14.3 × 3.7 × 10.2 | 956 | coast, harbour |
| `icebergs` | 40.3 × 7.35 × 18.1 | 693 | cold, snow |
| `junks` | 14.1 × 13.5 × 4.92 | 698 | asia, china, coast, harbour |
| `longship` | 18.3 × 10.6 × 8.16 | 934 | coast, cold, nordic |
| `longtails` | 15.5 × 2.14 × 8.6 | 972 | asia, coast, hot, jungle |
| `sea_rocks` | 14.8 × 11 × 8.88 | 480 | coast, wild |
| `swans` | 13.4 × 0.535 × 7.74 | 584 | forest, meadow, swamp |
| `white_sails` | 16.4 × 9.83 × 11.7 | 1572 | coast, day, deco, glam, harbour, medit |
| `yacht` | 18.1 × 7.14 × 6.33 | 366 | coast, deco, glam, harbour, medit |

## World Tour only (514)

| Asset | Track | Size (m) | Triangles near |
|---|---|---|---|
| Copacabana wave promenade | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 20 × 0.35 × 5.27 | 200 |
| Copacabana lifeguard post | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 4.8 × 10.3 × 3.6 | 384 |
| Coconut palm kiosk | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 17.9 × 10.1 × 8.63 | 1444 |
| Lapa Arches | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 79 × 19.9 × 4.8 | 6996 |
| Selaron Steps | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 11.6 × 10.2 × 14.5 | 2880 |
| Santa Teresa yellow tram | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 12 × 5.03 × 2.94 | 2202 |
| Christ the Redeemer | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 29.1 × 37.2 × 12.6 | 618 |
| Sugarloaf cable car | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 118 × 36 × 5.98 | 1052 |
| Sugarloaf granite dome | [Rio de Janeiro, Sugarloaf](tracks/wt_br_1.md) | 225 × 131 × 107 | 2380 |
| Brazilian wooden farmhouse | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 10 × 6.92 × 8.36 | 434 |
| Santa Catarina highland cattle fence | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 14 × 2.1 × 0.819 | 696 |
| Serra road hairpins | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 70 × 47.4 × 44.8 | 1281 |
| Road waterfall | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 68 × 61.5 × 57.1 | 8988 |
| Coati | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 3.94 × 0.904 × 2.44 | 2736 |
| Rio do Rastro lookout | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 18.6 × 10.9 × 26.2 | 1069 |
| Plateau wind turbines | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 48 × 75.4 × 8.32 | 194 |
| Curitiba-style roadside chapel | [Serra do Rio do Rastro](tracks/wt_br_2.md) | 6.1 × 13.5 × 11.2 | 1012 |
| Preguicas lighthouse | [Lencois Maranhenses](tracks/wt_br_3.md) | 8.26 × 43 × 8.26 | 918 |
| Buriti palm | [Lencois Maranhenses](tracks/wt_br_3.md) | 6.81 × 18.4 × 6.73 | 454 |
| Palm-thatched hut | [Lencois Maranhenses](tracks/wt_br_3.md) | 9.19 × 4.32 × 7.55 | 588 |
| White dune field | [Lencois Maranhenses](tracks/wt_br_3.md) | 110 × 24.4 × 57.2 | 96 |
| Rain lagoon | [Lencois Maranhenses](tracks/wt_br_3.md) | 46.4 × 0.255 × 27.5 | 290 |
| Toyota sand truck | [Lencois Maranhenses](tracks/wt_br_3.md) | 2.14 × 2.79 × 5.51 | 1916 |
| Kite surfer | [Lencois Maranhenses](tracks/wt_br_3.md) | 15.6 × 15.6 × 2.6 | 758 |
| Jangada fishing boat | [Lencois Maranhenses](tracks/wt_br_3.md) | 7.03 × 2.56 × 2.38 | 768 |
| Beach goat | [Lencois Maranhenses](tracks/wt_br_3.md) | 7.07 × 0.977 × 3.22 | 4110 |
| Rusted steam locomotive | [Salar de Uyuni](tracks/wt_bo_1.md) | 11.7 × 4.3 × 4.88 | 2453 |
| Colchani salt brick house | [Salar de Uyuni](tracks/wt_bo_1.md) | 13.5 × 5.26 × 7.02 | 360 |
| Llama | [Salar de Uyuni](tracks/wt_bo_1.md) | 8.01 × 2.1 × 3.94 | 3810 |
| Dakar salt monument | [Salar de Uyuni](tracks/wt_bo_1.md) | 8.8 × 6.8 × 4.2 | 1212 |
| Flags plaza | [Salar de Uyuni](tracks/wt_bo_1.md) | 9 × 6.19 × 9.09 | 720 |
| Tunupa volcano | [Salar de Uyuni](tracks/wt_bo_1.md) | 266 × 78 × 258 | 264 |
| Giant cardon cactus | [Salar de Uyuni](tracks/wt_bo_1.md) | 3.27 × 8.02 × 3.18 | 1426 |
| Incahuasi rock island | [Salar de Uyuni](tracks/wt_bo_1.md) | 71.6 × 24.4 × 76.6 | 2681 |
| Salt hexagons and mounds | [Salar de Uyuni](tracks/wt_bo_1.md) | 33.8 × 1.17 × 9.81 | 756 |
| Andean market stall | [Yungas Road](tracks/wt_bo_2.md) | 10.3 × 2.72 × 2.57 | 3444 |
| Andean alpaca | [Yungas Road](tracks/wt_bo_2.md) | 5.9 × 1.75 × 4 | 2376 |
| La Cumbre Christ statue | [Yungas Road](tracks/wt_bo_2.md) | 7.76 × 12.1 × 3.36 | 618 |
| Roadside memorial crosses | [Yungas Road](tracks/wt_bo_2.md) | 8.98 × 1.3 × 1.77 | 1056 |
| Waterfall over the road | [Yungas Road](tracks/wt_bo_2.md) | 80 × 70.7 × 69 | 8550 |
| Death Road ledge | [Yungas Road](tracks/wt_bo_2.md) | 27.4 × 29 × 17.6 | 1280 |
| Banana plants | [Yungas Road](tracks/wt_bo_2.md) | 4.01 × 3.14 × 3.66 | 354 |
| Rope suspension bridge | [Yungas Road](tracks/wt_bo_2.md) | 44.2 × 13.5 × 3.6 | 1772 |
| Coroico village houses | [Yungas Road](tracks/wt_bo_2.md) | 32 × 16.5 × 22.4 | 4716 |
| Arbol de Piedra | [Laguna Colorada](tracks/wt_bo_3.md) | 10.4 × 7.6 × 5.04 | 576 |
| Vicuna | [Laguna Colorada](tracks/wt_bo_3.md) | 7.75 × 1.85 × 3.73 | 3210 |
| Paja brava grass tufts | [Laguna Colorada](tracks/wt_bo_3.md) | 1.26 × 0.789 × 1.35 | 28 |
| James flamingo | [Laguna Colorada](tracks/wt_bo_3.md) | 14 × 1.23 × 7.77 | 2716 |
| Laguna Colorada borax islands | [Laguna Colorada](tracks/wt_bo_3.md) | 55 × 1.51 × 19.2 | 378 |
| Altiplano volcano | [Laguna Colorada](tracks/wt_bo_3.md) | 243 × 83 × 238 | 286 |
| Sol de Manana geysers | [Laguna Colorada](tracks/wt_bo_3.md) | 12.5 × 0.84 × 10.8 | 384 |
| Adobe refuge | [Laguna Colorada](tracks/wt_bo_3.md) | 11 × 5.94 × 7.36 | 362 |
| Thermal pool | [Laguna Colorada](tracks/wt_bo_3.md) | 13.9 × 0.255 × 10.3 | 290 |
| Hill of Seven Colours | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 260 × 71.1 × 143 | 1020 |
| Purmamarca adobe church | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 8.1 × 14.4 × 15.8 | 1342 |
| Textile market stall | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 13.8 × 2.72 × 2.57 | 4616 |
| Pucara de Tilcara | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 34 × 15.8 × 37.2 | 5842 |
| Cardon cactus | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 2.66 × 6.53 × 2.58 | 1426 |
| Painter's Palette mountains | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 224 × 51 × 218 | 374 |
| Independence Monument | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 16.6 × 23.2 × 17.5 | 3100 |
| Hornocal mountain | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 300 × 99.5 × 165 | 1020 |
| Humahuaca bell tower | [Quebrada de Humahuaca](tracks/wt_ar_1.md) | 5.02 × 23.2 × 5.02 | 1364 |
| Gaucho estancia house | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 13 × 6.92 × 8.36 | 518 |
| Guanaco | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 8.49 × 2.06 × 3.71 | 2808 |
| Lago Argentino shore | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 1.61 × 0.902 × 1.72 | 32 |
| Lenga beech tree | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 6.37 × 13.8 × 6.71 | 522 |
| Andean condor | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 21.1 × 2.38 × 15.6 | 384 |
| Glacier tour catamaran | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 50.1 × 9.52 × 35.8 | 656 |
| Perito Moreno ice wall | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 73.7 × 30.6 × 31.5 | 2739 |
| Steel viewing walkways | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 22.1 × 4.52 × 2.6 | 640 |
| Floating icebergs | [Perito Moreno Glacier](tracks/wt_ar_2.md) | 45.5 × 9.96 × 20.8 | 408 |
| Bariloche Civic Centre | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 22.4 × 16.5 × 10.4 | 1764 |
| San Bernardo dog | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 5.25 × 1.12 × 1.58 | 1524 |
| Bariloche Cathedral | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 11.1 × 34.6 × 22.6 | 2316 |
| Llao Llao Hotel | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 36.7 × 21.1 × 12.6 | 4342 |
| San Eduardo chapel | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 6.1 × 8.2 × 9.76 | 560 |
| Patagonian cypress | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 5.28 × 21.7 × 5.27 | 376 |
| Cerro Catedral ski lift | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 88 × 24 × 5.3 | 1088 |
| Alpine wooden chalet | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 10 × 10.5 × 9.36 | 362 |
| Cerro Tronador peak | [Bariloche, Nahuel Huapi](tracks/wt_ar_3.md) | 385 × 127 × 158 | 264 |
| Art Deco hotel | [Miami, South Beach](tracks/wt_us_1.md) | 15.8 × 16.2 × 13.4 | 1174 |
| Lifeguard tower | [Miami, South Beach](tracks/wt_us_1.md) | 7.73 × 6.95 × 4.45 | 444 |
| Cruise ship | [Miami, South Beach](tracks/wt_us_1.md) | 110 × 37.1 × 27.7 | 2626 |
| Luxury yacht | [Miami, South Beach](tracks/wt_us_1.md) | 26.3 × 7.93 × 31.5 | 1098 |
| MacArthur Causeway | [Miami, South Beach](tracks/wt_us_1.md) | 111 × 15.3 × 8 | 2856 |
| Freedom Tower | [Miami, South Beach](tracks/wt_us_1.md) | 20 × 46.6 × 15 | 6778 |
| Miami Metromover | [Miami, South Beach](tracks/wt_us_1.md) | 91.6 × 11.9 × 4.4 | 342 |
| Miami skyline | [Miami, South Beach](tracks/wt_us_1.md) | 61.9 × 73.6 × 22.2 | 2776 |
| Old gas station | [Monument Valley](tracks/wt_us_2.md) | 16 × 7.37 × 11.7 | 1228 |
| Water tower | [Monument Valley](tracks/wt_us_2.md) | 8.2 × 20.3 × 8.18 | 816 |
| Freight train | [Monument Valley](tracks/wt_us_2.md) | 88.6 × 3.8 × 3 | 4724 |
| West and East Mitten Buttes | [Monument Valley](tracks/wt_us_2.md) | 227 × 73.6 × 108 | 768 |
| Merrick Butte | [Monument Valley](tracks/wt_us_2.md) | 422 × 73.6 × 134 | 912 |
| Forrest Gump Point road | [Monument Valley](tracks/wt_us_2.md) | 162 × 52.5 × 77.3 | 768 |
| Roadside motel sign | [Monument Valley](tracks/wt_us_2.md) | 8.35 × 11.6 × 0.69 | 1470 |
| Roadside diner | [Big Sur](tracks/wt_us_3.md) | 13 × 4.78 × 13 | 748 |
| Wooden split-rail fence | [Big Sur](tracks/wt_us_3.md) | 14.2 × 1.26 × 0.209 | 384 |
| Bixby Creek Bridge | [Big Sur](tracks/wt_us_3.md) | 110 × 43.8 × 8.4 | 1588 |
| McWay Falls | [Big Sur](tracks/wt_us_3.md) | 48 × 42 × 42.6 | 8424 |
| Humpback whale | [Big Sur](tracks/wt_us_3.md) | 9.52 × 12.4 × 15.9 | 498 |
| Point Sur lighthouse | [Big Sur](tracks/wt_us_3.md) | 47.1 × 41.6 × 47.8 | 831 |
| California condor | [Big Sur](tracks/wt_us_3.md) | 22.2 × 2.33 × 15.8 | 512 |
| Monterey cypress | [Big Sur](tracks/wt_us_3.md) | 10.5 × 10.2 × 8.92 | 246 |
| Guanajuato road tunnel | [Guanajuato](tracks/wt_mx_1.md) | 53 × 17.4 × 10.1 | 1542 |
| Alley of the Kiss | [Guanajuato](tracks/wt_mx_1.md) | 16.2 × 12 × 9.92 | 2952 |
| Coloured hillside houses | [Guanajuato](tracks/wt_mx_1.md) | 32 × 16.5 × 22.4 | 4716 |
| Basilica of Guanajuato | [Guanajuato](tracks/wt_mx_1.md) | 18.4 × 25.4 × 23.4 | 1638 |
| Juarez Theatre | [Guanajuato](tracks/wt_mx_1.md) | 23.9 × 17.2 × 16.9 | 7880 |
| University of Guanajuato stairway | [Guanajuato](tracks/wt_mx_1.md) | 26.3 × 30.5 × 25.4 | 3352 |
| El Pipila statue | [Guanajuato](tracks/wt_mx_1.md) | 14 × 29.4 × 10 | 586 |
| Papel picado banners | [Guanajuato](tracks/wt_mx_1.md) | 41.3 × 10.8 × 0.593 | 1124 |
| Mariachi band | [Guanajuato](tracks/wt_mx_1.md) | 7.66 × 1.84 × 1.43 | 3500 |
| Santo Domingo church | [Hierve el Agua](tracks/wt_mx_2.md) | 16.3 × 26.9 × 25.7 | 2848 |
| Monte Alban pyramids | [Hierve el Agua](tracks/wt_mx_2.md) | 57.6 × 13.3 × 37.2 | 1036 |
| Mezcal distillery oven | [Hierve el Agua](tracks/wt_mx_2.md) | 13.7 × 3.3 × 9.99 | 2400 |
| Organ pipe cactus | [Hierve el Agua](tracks/wt_mx_2.md) | 2.44 × 5.09 × 2.57 | 1092 |
| Petrified waterfall | [Hierve el Agua](tracks/wt_mx_2.md) | 54.3 × 32 × 27 | 1700 |
| Cliff-edge pool | [Hierve el Agua](tracks/wt_mx_2.md) | 24.8 × 5.02 × 14.6 | 1480 |
| Mexican burro | [Hierve el Agua](tracks/wt_mx_2.md) | 5.5 × 1.6 × 1.84 | 1532 |
| Creel railway station | [Copper Canyon](tracks/wt_mx_3.md) | 13 × 6.54 × 7.36 | 518 |
| Balancing rock | [Copper Canyon](tracks/wt_mx_3.md) | 20.7 × 13.3 × 6 | 1620 |
| El Chepe train | [Copper Canyon](tracks/wt_mx_3.md) | 65 × 3.8 × 3 | 3396 |
| Chepe railway bridge | [Copper Canyon](tracks/wt_mx_3.md) | 88.8 × 23.9 × 4.8 | 2364 |
| Divisadero lookout | [Copper Canyon](tracks/wt_mx_3.md) | 12.2 × 3.12 × 5.2 | 336 |
| Copper Canyon walls | [Copper Canyon](tracks/wt_mx_3.md) | 228 × 49.1 × 133 | 1334 |
| ZipRider cable car | [Copper Canyon](tracks/wt_mx_3.md) | 108 × 28 × 5.19 | 914 |
| Urique mission church | [Copper Canyon](tracks/wt_mx_3.md) | 8.1 × 16.7 × 14.8 | 1348 |
| Positano houses | [Amalfi Coast](tracks/wt_it_1.md) | 32 × 16.5 × 22.4 | 4716 |
| Santa Maria Assunta dome | [Amalfi Coast](tracks/wt_it_1.md) | 17.7 × 19.1 × 14.6 | 1700 |
| Vespa scooter | [Amalfi Coast](tracks/wt_it_1.md) | 0.85 × 1.29 × 1.91 | 694 |
| Saracen watchtower | [Amalfi Coast](tracks/wt_it_1.md) | 9.12 × 17.1 × 8.67 | 456 |
| Lemon pergola | [Amalfi Coast](tracks/wt_it_1.md) | 17 × 4.3 × 6.14 | 2316 |
| Gozzo fishing boat | [Amalfi Coast](tracks/wt_it_1.md) | 9.81 × 2.77 × 14 | 1434 |
| Amalfi Cathedral | [Amalfi Coast](tracks/wt_it_1.md) | 18 × 19 × 28.9 | 1520 |
| Majolica bell tower | [Amalfi Coast](tracks/wt_it_1.md) | 6.9 × 30.1 × 6.9 | 2348 |
| Ceramic shop stall | [Amalfi Coast](tracks/wt_it_1.md) | 8 × 4.4 × 3.62 | 2474 |
| Alpine wooden barn | [Stelvio Pass](tracks/wt_it_2.md) | 11 × 8.72 × 8.86 | 506 |
| Trafoi village church | [Stelvio Pass](tracks/wt_it_2.md) | 9.1 × 26.2 × 16.1 | 1820 |
| Stelvio hairpins | [Stelvio Pass](tracks/wt_it_2.md) | 70 × 47.4 × 44.8 | 1281 |
| Hairpin number sign | [Stelvio Pass](tracks/wt_it_2.md) | 1.7 × 2.55 × 0.6 | 1042 |
| Road cyclist | [Stelvio Pass](tracks/wt_it_2.md) | 1.36 × 1.61 × 3.48 | 1704 |
| Summit hotels and stalls | [Stelvio Pass](tracks/wt_it_2.md) | 31.5 × 16.9 × 15.1 | 7804 |
| Ortler peak | [Stelvio Pass](tracks/wt_it_2.md) | 200 × 70.9 × 84 | 819 |
| Gravina suspension bridge | [Matera](tracks/wt_it_3.md) | 60.3 × 15.5 × 4.2 | 1916 |
| Rock cave church | [Matera](tracks/wt_it_3.md) | 22.3 × 14 × 10.3 | 720 |
| Prickly pear cactus | [Matera](tracks/wt_it_3.md) | 1.42 × 2.9 × 0.588 | 374 |
| Sassi houses | [Matera](tracks/wt_it_3.md) | 32 × 16.5 × 22.4 | 4716 |
| Santa Maria de Idris | [Matera](tracks/wt_it_3.md) | 19.3 × 22.1 × 20.3 | 671 |
| Ape three-wheeler | [Matera](tracks/wt_it_3.md) | 1.32 × 1.64 × 2.74 | 804 |
| Matera Cathedral | [Matera](tracks/wt_it_3.md) | 20.6 × 31.8 × 18.8 | 2070 |
| Stone fountain | [Matera](tracks/wt_it_3.md) | 7.6 × 7.1 × 4.2 | 848 |
| Iron street lantern | [Matera](tracks/wt_it_3.md) | 1.89 × 4.5 × 1.76 | 906 |
| Red rorbu cabin | [Reine, Lofoten](tracks/wt_no_1.md) | 7 × 7.96 × 6.86 | 470 |
| Cod drying rack | [Reine, Lofoten](tracks/wt_no_1.md) | 15 × 5.77 × 5.15 | 1112 |
| Fishing boat | [Reine, Lofoten](tracks/wt_no_1.md) | 14.8 × 5.08 × 9.53 | 956 |
| Fredvang bridge | [Reine, Lofoten](tracks/wt_no_1.md) | 70.1 × 24 × 20.7 | 1106 |
| Reinebringen peaks | [Reine, Lofoten](tracks/wt_no_1.md) | 200 × 70.9 × 84 | 819 |
| White-tailed eagle | [Reine, Lofoten](tracks/wt_no_1.md) | 18.4 × 2 × 13.6 | 384 |
| Flakstad church | [Reine, Lofoten](tracks/wt_no_1.md) | 10.1 × 21.8 × 18.3 | 1484 |
| Lofoten lighthouse | [Reine, Lofoten](tracks/wt_no_1.md) | 4.64 × 14.8 × 4.64 | 750 |
| Aurora borealis | [Reine, Lofoten](tracks/wt_no_1.md) | 280 × 70 × 57.9 | 624 |
| Norwegian boathouse | [Atlantic Ocean Road](tracks/wt_no_2.md) | 8.69 × 8.2 × 16.9 | 630 |
| Kvernes stave church | [Atlantic Ocean Road](tracks/wt_no_2.md) | 18.4 × 22 × 13.8 | 826 |
| Grey seal | [Atlantic Ocean Road](tracks/wt_no_2.md) | 10.9 × 2.12 × 3.92 | 1563 |
| Storseisundet Bridge | [Atlantic Ocean Road](tracks/wt_no_2.md) | 70.1 × 24 × 20.7 | 1106 |
| Storm waves | [Atlantic Ocean Road](tracks/wt_no_2.md) | 13.8 × 9.57 × 9.08 | 1133 |
| Fishing walkway | [Atlantic Ocean Road](tracks/wt_no_2.md) | 20.1 × 3.12 × 2.4 | 480 |
| Eldhusoya viewpoint path | [Atlantic Ocean Road](tracks/wt_no_2.md) | 33.8 × 6.19 × 23.9 | 2751 |
| Sea navigation marker | [Atlantic Ocean Road](tracks/wt_no_2.md) | 8.91 × 9.35 × 7.4 | 449 |
| Turf-roof cabin | [Trollstigen](tracks/wt_no_3.md) | 9 × 6.44 × 7.36 | 506 |
| Troll warning sign | [Trollstigen](tracks/wt_no_3.md) | 2.2 × 3.85 × 0.314 | 148 |
| Stigfossen waterfall | [Trollstigen](tracks/wt_no_3.md) | 140 × 110 × 122 | 7386 |
| Stigfoss stone bridge | [Trollstigen](tracks/wt_no_3.md) | 23.5 × 6.33 × 2.15 | 1500 |
| Stone guard blocks | [Trollstigen](tracks/wt_no_3.md) | 19.4 × 1.34 × 0.924 | 128 |
| Trollstigen viewing platform | [Trollstigen](tracks/wt_no_3.md) | 18.6 × 10.9 × 26.2 | 1069 |
| Trollstigen visitor centre | [Trollstigen](tracks/wt_no_3.md) | 38 × 7.5 × 15 | 306 |
| Stone cairns | [Trollstigen](tracks/wt_no_3.md) | 14.4 × 1.22 × 3.55 | 1024 |
| Skogafoss | [Reynisfjara](tracks/wt_is_1.md) | 110 × 85.7 × 101 | 6672 |
| Icelandic turf house | [Reynisfjara](tracks/wt_is_1.md) | 23.8 × 6.55 × 9.42 | 760 |
| Icelandic horse | [Reynisfjara](tracks/wt_is_1.md) | 6.32 × 1.91 × 4.3 | 3208 |
| Vik church | [Reynisfjara](tracks/wt_is_1.md) | 7.1 × 16.7 × 12.5 | 1236 |
| Atlantic puffin | [Reynisfjara](tracks/wt_is_1.md) | 5.56 × 0.579 × 3.85 | 2384 |
| Basalt column cliff | [Reynisfjara](tracks/wt_is_1.md) | 17.3 × 13.9 × 7.06 | 1632 |
| Reynisdrangar sea stacks | [Reynisfjara](tracks/wt_is_1.md) | 100 × 63 × 31.4 | 1968 |
| Sneaker waves | [Reynisfjara](tracks/wt_is_1.md) | 26 × 0.642 × 15.1 | 380 |
| Moss lava field | [Jokulsarlon](tracks/wt_is_2.md) | 6.72 × 2.59 × 4.65 | 228 |
| Hof turf church | [Jokulsarlon](tracks/wt_is_2.md) | 15.5 × 7.9 × 12.6 | 342 |
| Jokulsarlon suspension bridge | [Jokulsarlon](tracks/wt_is_2.md) | 61 × 19.6 × 5.4 | 1940 |
| Lagoon icebergs | [Jokulsarlon](tracks/wt_is_2.md) | 45.8 × 8.82 × 20.9 | 858 |
| Amphibious tour boat | [Jokulsarlon](tracks/wt_is_2.md) | 3 × 4.43 × 10.5 | 2556 |
| Diamond Beach ice | [Jokulsarlon](tracks/wt_is_2.md) | 10.5 × 2.66 × 4.85 | 333 |
| Harbour seal | [Jokulsarlon](tracks/wt_is_2.md) | 10.9 × 2.12 × 3.92 | 1689 |
| Glacier tongue | [Jokulsarlon](tracks/wt_is_2.md) | 73.7 × 30.6 × 31.5 | 3480 |
| Hekla volcano | [Landmannalaugar](tracks/wt_is_3.md) | 486 × 79.5 × 200 | 264 |
| Super jeep | [Landmannalaugar](tracks/wt_is_3.md) | 2.92 × 3.25 × 5.16 | 1110 |
| Route F marker post | [Landmannalaugar](tracks/wt_is_3.md) | 1 × 2 × 0.26 | 48 |
| River ford crossing | [Landmannalaugar](tracks/wt_is_3.md) | 34.8 × 0.255 × 13.8 | 290 |
| Cotton grass | [Landmannalaugar](tracks/wt_is_3.md) | 1.03 × 0.564 × 1.11 | 24 |
| Obsidian lava flow | [Landmannalaugar](tracks/wt_is_3.md) | 10.3 × 5.18 × 6.97 | 277 |
| Rhyolite mountains | [Landmannalaugar](tracks/wt_is_3.md) | 200 × 65.4 × 110 | 1020 |
| Mountain hut | [Landmannalaugar](tracks/wt_is_3.md) | 19.8 × 9.86 × 16.3 | 490 |
| Hot spring steam | [Landmannalaugar](tracks/wt_is_3.md) | 9.94 × 0.84 × 8.61 | 384 |
| Kotor city walls | [Kotor Serpentine](tracks/wt_me_1.md) | 34.1 × 35.7 × 4.5 | 864 |
| Cathedral of Saint Tryphon | [Kotor Serpentine](tracks/wt_me_1.md) | 13.5 × 22.2 × 18.4 | 3236 |
| Sea Gate | [Kotor Serpentine](tracks/wt_me_1.md) | 32.9 × 17.8 × 4.59 | 1806 |
| Kotor serpentine bends | [Kotor Serpentine](tracks/wt_me_1.md) | 70 × 47.4 × 44.8 | 1281 |
| Njegusi stone house | [Kotor Serpentine](tracks/wt_me_1.md) | 9 × 9.86 × 7.36 | 386 |
| Our Lady of the Rocks | [Kotor Serpentine](tracks/wt_me_1.md) | 48 × 21.7 × 26 | 2662 |
| Perast bell tower | [Kotor Serpentine](tracks/wt_me_1.md) | 6.6 × 43.2 × 6.6 | 1198 |
| Bay cruise ship | [Kotor Serpentine](tracks/wt_me_1.md) | 90.3 × 30.4 × 22.7 | 2650 |
| Budva citadel | [Sveti Stefan](tracks/wt_me_2.md) | 53.8 × 30.9 × 18.8 | 4472 |
| Budva dancer statue | [Sveti Stefan](tracks/wt_me_2.md) | 4.03 × 4.77 × 3.94 | 408 |
| Sailing boats | [Sveti Stefan](tracks/wt_me_2.md) | 21.2 × 8.74 × 18.3 | 3930 |
| Ancient olive tree | [Sveti Stefan](tracks/wt_me_2.md) | 7.6 × 6.46 × 7.09 | 942 |
| Praskvica monastery | [Sveti Stefan](tracks/wt_me_2.md) | 8.1 × 12.7 × 13.8 | 1292 |
| Pine-covered headland | [Sveti Stefan](tracks/wt_me_2.md) | 11.1 × 12.6 × 10.5 | 532 |
| Sveti Stefan island | [Sveti Stefan](tracks/wt_me_2.md) | 101 × 30.9 × 64.8 | 5743 |
| Beach umbrellas | [Sveti Stefan](tracks/wt_me_2.md) | 25.2 × 2.75 × 5.62 | 408 |
| Seaside stone tower | [Sveti Stefan](tracks/wt_me_2.md) | 11.4 × 10.4 × 10.8 | 400 |
| Black Lake | [Tara Canyon](tracks/wt_me_3.md) | 51.1 × 0.255 × 34.4 | 290 |
| Wooden katun cabin | [Tara Canyon](tracks/wt_me_3.md) | 6.84 × 7.45 × 7.9 | 216 |
| Durdevica Tara Bridge | [Tara Canyon](tracks/wt_me_3.md) | 110 × 43.8 × 8.4 | 3436 |
| Zip line tower | [Tara Canyon](tracks/wt_me_3.md) | 53.2 × 18.5 × 10.9 | 803 |
| Rafting boats | [Tara Canyon](tracks/wt_me_3.md) | 4.01 × 1.51 × 5.11 | 2776 |
| Bobotov Kuk peaks | [Tara Canyon](tracks/wt_me_3.md) | 170 × 140 × 61 | 480 |
| Sedlo pass road | [Tara Canyon](tracks/wt_me_3.md) | 2.55 × 1.06 × 0.675 | 132 |
| Grazing sheep flock | [Tara Canyon](tracks/wt_me_3.md) | 18.7 × 1.82 × 10.1 | 7404 |
| Cairo minaret | [Giza](tracks/wt_eg_1.md) | 37.8 × 41.1 × 29.5 | 7334 |
| Market stall | [Giza](tracks/wt_eg_1.md) | 13.8 × 2.72 × 2.57 | 4616 |
| Great Pyramid | [Giza](tracks/wt_eg_1.md) | 154 × 97 × 156 | 216 |
| Pyramid of Khafre | [Giza](tracks/wt_eg_1.md) | 144 × 93 × 146 | 216 |
| Great Sphinx | [Giza](tracks/wt_eg_1.md) | 21.5 × 20.5 × 53.1 | 1040 |
| Grand Egyptian Museum | [Giza](tracks/wt_eg_1.md) | 110 × 24.6 × 47.5 | 2102 |
| Obelisk | [Giza](tracks/wt_eg_1.md) | 4.4 × 22.4 × 4.4 | 148 |
| Nubian house | [Abu Simbel](tracks/wt_eg_2.md) | 10.1 × 6.2 × 8.18 | 502 |
| Felucca | [Abu Simbel](tracks/wt_eg_2.md) | 10 × 11.6 × 3.51 | 774 |
| Nile crocodile | [Abu Simbel](tracks/wt_eg_2.md) | 8.26 × 0.902 × 2.56 | 1108 |
| Philae temple | [Abu Simbel](tracks/wt_eg_2.md) | 52 × 19 × 40 | 2590 |
| Desert rock hills | [Abu Simbel](tracks/wt_eg_2.md) | 122 × 31.7 × 50 | 264 |
| Egrets | [Abu Simbel](tracks/wt_eg_2.md) | 7.55 × 0.784 × 5.13 | 1552 |
| Abu Simbel Great Temple | [Abu Simbel](tracks/wt_eg_2.md) | 60.8 × 30.9 × 36 | 4975 |
| Small Temple of Nefertari | [Abu Simbel](tracks/wt_eg_2.md) | 40.5 × 16.5 × 21.8 | 3092 |
| Ram-headed sphinx row | [Abu Simbel](tracks/wt_eg_2.md) | 15.4 × 3.18 × 4.35 | 3992 |
| Bahariya oasis palms | [White Desert](tracks/wt_eg_3.md) | 11.5 × 14.1 × 12.3 | 2034 |
| Mud-brick ruins | [White Desert](tracks/wt_eg_3.md) | 31.9 × 11.3 × 12.1 | 1381 |
| Bedouin tent camp | [White Desert](tracks/wt_eg_3.md) | 28.8 × 2.39 × 10.1 | 1500 |
| Black Desert hills | [White Desert](tracks/wt_eg_3.md) | 85.1 × 29 × 83.4 | 286 |
| Crystal Mountain | [White Desert](tracks/wt_eg_3.md) | 35.5 × 10.1 × 14.8 | 1034 |
| Off-road 4x4 | [White Desert](tracks/wt_eg_3.md) | 2.22 × 2.31 × 5.28 | 572 |
| Mushroom rock | [White Desert](tracks/wt_eg_3.md) | 4.93 × 5.2 × 4.94 | 188 |
| Chicken and tree formation | [White Desert](tracks/wt_eg_3.md) | 12.4 × 5.83 × 5.65 | 536 |
| Fennec fox | [White Desert](tracks/wt_eg_3.md) | 4.79 × 0.579 × 1.11 | 1188 |
| Rif mountains | [Chefchaouen](tracks/wt_ma_1.md) | 170 × 140 × 61 | 480 |
| Spanish Mosque | [Chefchaouen](tracks/wt_ma_1.md) | 5.72 × 23.2 × 5.72 | 1774 |
| Laden donkey | [Chefchaouen](tracks/wt_ma_1.md) | 0.945 × 1.67 × 1.82 | 718 |
| Blue stairway | [Chefchaouen](tracks/wt_ma_1.md) | 9.4 × 9.6 × 13.2 | 1700 |
| Blue wooden door | [Chefchaouen](tracks/wt_ma_1.md) | 9.4 × 6.3 × 2.3 | 1320 |
| Hanging rugs and pots | [Chefchaouen](tracks/wt_ma_1.md) | 9.4 × 6.3 × 2.42 | 1824 |
| Chefchaouen Kasbah | [Chefchaouen](tracks/wt_ma_1.md) | 19.7 × 15 × 15.7 | 3130 |
| Great Mosque minaret | [Chefchaouen](tracks/wt_ma_1.md) | 5.93 × 29.3 × 5.64 | 692 |
| Ras el-Maa washhouse | [Chefchaouen](tracks/wt_ma_1.md) | 15 × 5.18 × 7.55 | 1288 |
| Mud-brick kasbah | [Dades Gorges](tracks/wt_ma_2.md) | 19.7 × 15 × 15.7 | 3130 |
| Monkey Fingers rocks | [Dades Gorges](tracks/wt_ma_2.md) | 45.4 × 35 × 23.3 | 960 |
| Berber village | [Dades Gorges](tracks/wt_ma_2.md) | 32 × 16.5 × 22.4 | 4716 |
| Dades hairpin road | [Dades Gorges](tracks/wt_ma_2.md) | 70 × 47.4 × 44.8 | 1281 |
| Gorge-edge cafe | [Dades Gorges](tracks/wt_ma_2.md) | 23.2 × 13.8 × 25 | 2431 |
| Black goats | [Dades Gorges](tracks/wt_ma_2.md) | 7.24 × 1.13 × 3.33 | 3270 |
| Tizi n'Tichka road | [Ait Benhaddou](tracks/wt_ma_3.md) | 12 × 1.46 × 1.08 | 324 |
| Fossil and pottery stall | [Ait Benhaddou](tracks/wt_ma_3.md) | 8 × 4.4 × 3.62 | 2474 |
| Snowy High Atlas | [Ait Benhaddou](tracks/wt_ma_3.md) | 466 × 127 × 192 | 264 |
| Atlas Studios gate statues | [Ait Benhaddou](tracks/wt_ma_3.md) | 22.2 × 15 × 9.5 | 2436 |
| Taourirt Kasbah | [Ait Benhaddou](tracks/wt_ma_3.md) | 19.7 × 15 × 15.7 | 3130 |
| Ait Benhaddou ksar | [Ait Benhaddou](tracks/wt_ma_3.md) | 55.7 × 35 × 56.5 | 5661 |
| Hilltop granary | [Ait Benhaddou](tracks/wt_ma_3.md) | 8.48 × 8.5 × 8.92 | 648 |
| Carved kasbah tower | [Ait Benhaddou](tracks/wt_ma_3.md) | 6 × 17.3 × 6.12 | 1120 |
| Rusty car wrecks | [Sossusvlei](tracks/wt_na_1.md) | 10.5 × 2.42 × 5.62 | 1572 |
| Solitaire fuel pump | [Sossusvlei](tracks/wt_na_1.md) | 12.8 × 4.8 × 12.1 | 1398 |
| Quiver tree | [Sossusvlei](tracks/wt_na_1.md) | 5.48 × 5.55 × 3.52 | 1692 |
| Dune 45 | [Sossusvlei](tracks/wt_na_1.md) | 159 × 45.7 × 151 | 624 |
| Oryx | [Sossusvlei](tracks/wt_na_1.md) | 6.19 × 2.04 × 4.24 | 2808 |
| Camelthorn tree | [Sossusvlei](tracks/wt_na_1.md) | 8.84 × 8.76 × 9.81 | 670 |
| Deadvlei trees | [Sossusvlei](tracks/wt_na_1.md) | 5.53 × 8.03 × 6.53 | 432 |
| Hot-air balloon | [Sossusvlei](tracks/wt_na_1.md) | 107 × 52.9 × 77.4 | 834 |
| Sesriem canyon | [Sossusvlei](tracks/wt_na_1.md) | 26 × 13.4 × 14.9 | 430 |
| Felsenkirche | [Kolmanskop](tracks/wt_na_2.md) | 10.1 × 28.4 × 18.3 | 1956 |
| Goerke House | [Kolmanskop](tracks/wt_na_2.md) | 26.4 × 20.2 × 27.6 | 1154 |
| Cape fur seals | [Kolmanskop](tracks/wt_na_2.md) | 11.1 × 2.12 × 4.55 | 2605 |
| Forbidden area sign | [Kolmanskop](tracks/wt_na_2.md) | 2.6 × 3.4 × 0.26 | 84 |
| Rusted mine cart | [Kolmanskop](tracks/wt_na_2.md) | 15.1 × 1.56 × 2.11 | 1386 |
| Ghost town houses | [Kolmanskop](tracks/wt_na_2.md) | 19.2 × 12.6 × 14.6 | 621 |
| Sand-filled rooms | [Kolmanskop](tracks/wt_na_2.md) | 20 × 6.8 × 11.4 | 735 |
| Old water tower | [Kolmanskop](tracks/wt_na_2.md) | 23.8 × 14.2 × 16.8 | 809 |
| Quiver Tree Forest | [Fish River Canyon](tracks/wt_na_3.md) | 18.9 × 5.88 × 6.62 | 3664 |
| Giants Playground boulders | [Fish River Canyon](tracks/wt_na_3.md) | 31.3 × 8.57 × 6.35 | 836 |
| Fish River Canyon vista | [Fish River Canyon](tracks/wt_na_3.md) | 228 × 49.1 × 133 | 1334 |
| Rim viewpoint shelter | [Fish River Canyon](tracks/wt_na_3.md) | 9.19 × 4.32 × 7.55 | 612 |
| Ai-Ais resort | [Fish River Canyon](tracks/wt_na_3.md) | 37 × 12.2 × 19.9 | 2144 |
| Road warning sign | [Fish River Canyon](tracks/wt_na_3.md) | 1.75 × 2.98 × 0.205 | 40 |
| Japanese vending machines | [Mount Fuji](tracks/wt_jp_1.md) | 4.03 × 1.9 × 0.839 | 1756 |
| Honcho street shops | [Mount Fuji](tracks/wt_jp_1.md) | 26.2 × 8.38 × 8.78 | 4688 |
| Japanese utility pole | [Mount Fuji](tracks/wt_jp_1.md) | 30.2 × 9.23 × 0.513 | 1488 |
| Chureito Pagoda | [Mount Fuji](tracks/wt_jp_1.md) | 11.5 × 28.8 × 11.5 | 4084 |
| Shinkansen | [Mount Fuji](tracks/wt_jp_1.md) | 83 × 10.5 × 5 | 1414 |
| Mount Fuji | [Mount Fuji](tracks/wt_jp_1.md) | 599 × 193 × 622 | 416 |
| Lake torii gate | [Mount Fuji](tracks/wt_jp_1.md) | 16.8 × 10.8 × 1.6 | 504 |
| Swan pedal boat | [Mount Fuji](tracks/wt_jp_1.md) | 8.77 × 3.48 × 5.54 | 2476 |
| Machiya teahouse | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 21.2 × 7.48 × 10.6 | 1836 |
| Yasaka Pagoda | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 10.3 × 27.2 × 10.3 | 4084 |
| Paper lantern | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 3.2 × 3.3 × 0.68 | 522 |
| Brushwood fence | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 8.05 × 2.08 × 0.378 | 300 |
| Jinrikisha | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 1.51 × 2.5 × 3.18 | 1630 |
| Senbon torii | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 46.2 × 12.9 × 1.83 | 504 |
| Kitsune fox statue | [Kyoto, Fushimi Inari](tracks/wt_jp_2.md) | 8.83 × 3.5 × 2.03 | 1088 |
| Snow poles and marker | [Shirakawa-go](tracks/wt_jp_3.md) | 29.8 × 4.95 × 1.91 | 1120 |
| Japanese macaque | [Shirakawa-go](tracks/wt_jp_3.md) | 8.49 × 2.42 × 6.51 | 2484 |
| Deai suspension bridge | [Shirakawa-go](tracks/wt_jp_3.md) | 80.6 × 19.6 × 5.4 | 2084 |
| Shogawa river | [Shirakawa-go](tracks/wt_jp_3.md) | 9.28 × 2.4 × 5.91 | 75 |
| Snowman | [Shirakawa-go](tracks/wt_jp_3.md) | 2.84 × 2.72 × 1.87 | 715 |
| Gassho-zukuri house | [Shirakawa-go](tracks/wt_jp_3.md) | 13.7 × 13.1 × 14.8 | 580 |
| Myozenji bell tower | [Shirakawa-go](tracks/wt_jp_3.md) | 8.24 × 11.6 × 7 | 484 |
| Lit village at night | [Shirakawa-go](tracks/wt_jp_3.md) | 25.7 × 11.6 × 15.9 | 1160 |
| Lang Co fishing boats | [Hai Van Pass](tracks/wt_vn_1.md) | 13.2 × 1.9 × 15.2 | 1458 |
| Water buffalo | [Hai Van Pass](tracks/wt_vn_1.md) | 4.89 × 1.83 × 4.27 | 1962 |
| Reunification Express train | [Hai Van Pass](tracks/wt_vn_1.md) | 65 × 3.8 × 3 | 3396 |
| Scooter riders | [Hai Van Pass](tracks/wt_vn_1.md) | 0.85 × 1.81 × 1.91 | 1092 |
| Traveller's palm and ferns | [Hai Van Pass](tracks/wt_vn_1.md) | 10.6 × 7.06 × 0.57 | 452 |
| Hai Van Gate | [Hai Van Pass](tracks/wt_vn_1.md) | 63.8 × 21 × 5.36 | 1272 |
| Military bunkers | [Hai Van Pass](tracks/wt_vn_1.md) | 14.5 × 6.03 × 9.07 | 444 |
| Dragon Bridge | [Hai Van Pass](tracks/wt_vn_1.md) | 122 × 23.9 × 30 | 2998 |
| Junk boat | [Ha Long Bay](tracks/wt_vn_2.md) | 18.1 × 17.3 × 6.33 | 698 |
| Bai Chay Bridge | [Ha Long Bay](tracks/wt_vn_2.md) | 130 × 45.7 × 7.48 | 1628 |
| Sun Wheel Ha Long | [Ha Long Bay](tracks/wt_vn_2.md) | 38.4 × 40.7 × 6.3 | 2644 |
| Floating village | [Ha Long Bay](tracks/wt_vn_2.md) | 36.6 × 4.7 × 12.9 | 2076 |
| Round basket boat | [Ha Long Bay](tracks/wt_vn_2.md) | 12.7 × 1.8 × 3.61 | 2106 |
| Limestone islet | [Ha Long Bay](tracks/wt_vn_2.md) | 149 × 40.2 × 42 | 1224 |
| Fighting Cocks islets | [Ha Long Bay](tracks/wt_vn_2.md) | 28.6 × 11.1 × 17.2 | 536 |
| Cave entrance | [Ha Long Bay](tracks/wt_vn_2.md) | 30.2 × 23 × 11 | 1002 |
| Brahminy kite | [Ha Long Bay](tracks/wt_vn_2.md) | 17.4 × 1.73 × 11.3 | 512 |
| Hmong rammed-earth house | [Ma Pi Leng](tracks/wt_vn_3.md) | 16.9 × 6.38 × 12 | 1410 |
| Ha Giang market | [Ma Pi Leng](tracks/wt_vn_3.md) | 20.4 × 3.05 × 4.67 | 4448 |
| Buckwheat flowers | [Ma Pi Leng](tracks/wt_vn_3.md) | 22.4 × 1.27 × 9.2 | 3130 |
| Lung Cu flag tower | [Ma Pi Leng](tracks/wt_vn_3.md) | 15.1 × 32.2 × 9.42 | 484 |
| Ma Pi Leng road | [Ma Pi Leng](tracks/wt_vn_3.md) | 27.4 × 29 × 17.6 | 1280 |
| Nho Que River | [Ma Pi Leng](tracks/wt_vn_3.md) | 69.6 × 0.255 × 16 | 290 |
| Roadside stone markers | [Ma Pi Leng](tracks/wt_vn_3.md) | 10.8 × 1.37 × 0.6 | 1032 |
| Tianmen cable car | [Tianmen Mountain](tracks/wt_cn_1.md) | 108 × 42 × 5.98 | 1052 |
| Chinese paifang arch | [Tianmen Mountain](tracks/wt_cn_1.md) | 46.1 × 16.5 × 6.15 | 1488 |
| Tianmen 99 bends | [Tianmen Mountain](tracks/wt_cn_1.md) | 70 × 47.4 × 44.8 | 1281 |
| Misty limestone cliffs | [Tianmen Mountain](tracks/wt_cn_1.md) | 177 × 85.4 × 75.4 | 1632 |
| Heaven's Gate arch | [Tianmen Mountain](tracks/wt_cn_1.md) | 190 × 135 × 50.8 | 328 |
| Cliff glass walkway | [Tianmen Mountain](tracks/wt_cn_1.md) | 32.9 × 24.2 × 10.7 | 3326 |
| Rhesus macaque | [Zhangjiajie](tracks/wt_cn_2.md) | 5.81 × 0.657 × 2.61 | 2970 |
| Chinese pavilion | [Zhangjiajie](tracks/wt_cn_2.md) | 7.39 × 6.2 × 7.4 | 896 |
| Golden Whip Stream | [Zhangjiajie](tracks/wt_cn_2.md) | 24 × 1.77 × 15.4 | 368 |
| Sandstone pillars | [Zhangjiajie](tracks/wt_cn_2.md) | 130 × 90.9 × 66.5 | 3006 |
| Bailong Elevator | [Zhangjiajie](tracks/wt_cn_2.md) | 28.4 × 84.8 × 35.4 | 1158 |
| Huangshan-style pine | [Zhangjiajie](tracks/wt_cn_2.md) | 9.7 × 8.16 × 6.3 | 1087 |
| Zhangjiajie glass bridge | [Zhangjiajie](tracks/wt_cn_2.md) | 132 × 41.7 × 12 | 2492 |
| First Bridge Under Heaven | [Zhangjiajie](tracks/wt_cn_2.md) | 67.7 × 50.4 × 21.5 | 774 |
| Padlock ribbon railings | [Zhangjiajie](tracks/wt_cn_2.md) | 10.2 × 1.47 × 0.209 | 544 |
| Yangshuo West Street | [Yangshuo](tracks/wt_cn_3.md) | 29.9 × 9.82 × 11.6 | 6992 |
| Chinese stone lion | [Yangshuo](tracks/wt_cn_3.md) | 9.59 × 3.92 × 2.67 | 2732 |
| Electric tricycle | [Yangshuo](tracks/wt_cn_3.md) | 1.46 × 1.89 × 3.02 | 750 |
| Yulong Bridge | [Yangshuo](tracks/wt_cn_3.md) | 48.8 × 9.24 × 3.73 | 1500 |
| Water buffalo in paddy | [Yangshuo](tracks/wt_cn_3.md) | 16 × 2.6 × 10 | 3308 |
| Cormorant fisherman | [Yangshuo](tracks/wt_cn_3.md) | 6.98 × 3.91 × 1.4 | 1320 |
| Moon Hill | [Yangshuo](tracks/wt_cn_3.md) | 79.2 × 63.1 × 34.7 | 264 |
| Li River karst | [Yangshuo](tracks/wt_cn_3.md) | 166 × 66.6 × 61.5 | 2040 |
| Wadi Musa houses | [Petra](tracks/wt_jo_1.md) | 32 × 16.5 × 22.4 | 4716 |
| Djinn Blocks | [Petra](tracks/wt_jo_1.md) | 17.2 × 7.9 × 5.35 | 714 |
| Arabian horse cart | [Petra](tracks/wt_jo_1.md) | 5.15 × 2.41 × 1.82 | 1650 |
| The Siq | [Petra](tracks/wt_jo_1.md) | 26 × 22.4 × 14.9 | 430 |
| Camel in Petra | [Petra](tracks/wt_jo_1.md) | 1.26 × 3.29 × 3.62 | 810 |
| Obelisk Tomb | [Petra](tracks/wt_jo_1.md) | 36.5 × 26.3 × 21.4 | 1238 |
| The Treasury | [Petra](tracks/wt_jo_1.md) | 42.4 × 41 × 25.8 | 4278 |
| The Monastery | [Petra](tracks/wt_jo_1.md) | 65.3 × 44.3 × 27.5 | 1194 |
| Hejaz steam train | [Wadi Rum](tracks/wt_jo_2.md) | 53.2 × 9.65 × 4.04 | 3209 |
| Seven Pillars of Wisdom | [Wadi Rum](tracks/wt_jo_2.md) | 145 × 77 × 138 | 938 |
| Desert police fort | [Wadi Rum](tracks/wt_jo_2.md) | 31.3 × 13.6 × 26.1 | 3197 |
| Um Fruth rock bridge | [Wadi Rum](tracks/wt_jo_2.md) | 33.6 × 17 × 9.73 | 274 |
| Bedouin tent | [Wadi Rum](tracks/wt_jo_2.md) | 18.8 × 2.39 × 8.61 | 1000 |
| 4x4 pickup | [Wadi Rum](tracks/wt_jo_2.md) | 2.14 × 2.79 × 5.51 | 1916 |
| Martian dome camp | [Wadi Rum](tracks/wt_jo_2.md) | 5.45 × 2.95 × 5.54 | 190 |
| Mushroom rock | [Wadi Rum](tracks/wt_jo_2.md) | 8.88 × 9.2 × 8.88 | 188 |
| Madaba mosaic church | [Dead Sea](tracks/wt_jo_3.md) | 16.7 × 17.4 × 23.4 | 2264 |
| Mount Nebo serpent cross | [Dead Sea](tracks/wt_jo_3.md) | 3.2 × 7.15 × 1.75 | 336 |
| Wadi Mujib bridge | [Dead Sea](tracks/wt_jo_3.md) | 42.9 × 8.41 × 3.26 | 1500 |
| Lot's Wife rock | [Dead Sea](tracks/wt_jo_3.md) | 24.7 × 19.1 × 25.1 | 590 |
| Nubian ibex | [Dead Sea](tracks/wt_jo_3.md) | 10.9 × 3.62 × 3 | 3705 |
| Salt formations | [Dead Sea](tracks/wt_jo_3.md) | 20.7 × 1.65 × 10 | 2242 |
| Floating bather | [Dead Sea](tracks/wt_jo_3.md) | 12 × 1.45 × 6.63 | 876 |
| Dead Sea resort | [Dead Sea](tracks/wt_jo_3.md) | 38.9 × 10.8 × 27.8 | 5604 |
| Uchisar Castle | [Cappadocia](tracks/wt_tr_1.md) | 69.1 × 55 × 56.9 | 5648 |
| Cave hotel | [Cappadocia](tracks/wt_tr_1.md) | 30.9 × 20 × 18.7 | 3412 |
| Pottery jars | [Cappadocia](tracks/wt_tr_1.md) | 4.52 × 5.05 × 4.05 | 2608 |
| Fairy chimneys | [Cappadocia](tracks/wt_tr_1.md) | 27.5 × 16.4 × 10.9 | 712 |
| Rock church | [Cappadocia](tracks/wt_tr_1.md) | 19.6 × 18 × 19 | 1348 |
| ATV quad | [Cappadocia](tracks/wt_tr_1.md) | 2.17 × 1.84 × 2.48 | 1064 |
| Hot-air balloons | [Cappadocia](tracks/wt_tr_1.md) | 227 × 58.1 × 99.8 | 1390 |
| Pasabag chimneys | [Cappadocia](tracks/wt_tr_1.md) | 18.5 × 17.7 × 10.2 | 872 |
| Cotton field | [Pamukkale](tracks/wt_tr_2.md) | 18 × 1.13 × 12 | 2436 |
| Turkish tractor | [Pamukkale](tracks/wt_tr_2.md) | 2.32 × 2.86 × 3.54 | 888 |
| Roman theatre | [Pamukkale](tracks/wt_tr_2.md) | 91.1 × 16.2 × 53.6 | 1411 |
| Frontinus Gate | [Pamukkale](tracks/wt_tr_2.md) | 32.4 × 13 × 6.38 | 2084 |
| Necropolis tombs | [Pamukkale](tracks/wt_tr_2.md) | 17 × 2.95 × 4.2 | 1456 |
| Travertine pools | [Pamukkale](tracks/wt_tr_2.md) | 40.2 × 10.8 × 35.6 | 2088 |
| Paraglider | [Pamukkale](tracks/wt_tr_2.md) | 48.3 × 14.9 × 19.6 | 1088 |
| Antique pool columns | [Pamukkale](tracks/wt_tr_2.md) | 20.9 × 4.8 × 13.7 | 1046 |
| Hagia Sophia | [Istanbul](tracks/wt_tr_3.md) | 41.3 × 46.3 × 31.3 | 7924 |
| Blue Mosque | [Istanbul](tracks/wt_tr_3.md) | 38.8 × 43.4 × 28.8 | 7728 |
| Heritage red tram | [Istanbul](tracks/wt_tr_3.md) | 14.8 × 5.24 × 3 | 734 |
| Galata Tower | [Istanbul](tracks/wt_tr_3.md) | 17.7 × 57.6 × 17.3 | 862 |
| Bosphorus ferry | [Istanbul](tracks/wt_tr_3.md) | 30.1 × 8.63 × 7.56 | 1582 |
| Maiden's Tower | [Istanbul](tracks/wt_tr_3.md) | 19.3 × 23.1 × 19.5 | 989 |
| Bosphorus Bridge | [Istanbul](tracks/wt_tr_3.md) | 230 × 54.2 × 60 | 2820 |
| Ortakoy Mosque | [Istanbul](tracks/wt_tr_3.md) | 37.8 × 41.1 × 29.5 | 7334 |
| Camlica Mosque | [Istanbul](tracks/wt_tr_3.md) | 43.1 × 47.8 × 33 | 8040 |
| Issyk-Kul shore | [Skazka Canyon](tracks/wt_kg_1.md) | 200 × 70.9 × 84 | 819 |
| Honey stall trailer | [Skazka Canyon](tracks/wt_kg_1.md) | 7.6 × 4.1 × 5.24 | 3158 |
| Soviet bus stop | [Skazka Canyon](tracks/wt_kg_1.md) | 7 × 7 × 6.98 | 564 |
| Eagle hunter | [Skazka Canyon](tracks/wt_kg_1.md) | 2.77 × 3.52 × 2.78 | 1380 |
| Manas statue | [Skazka Canyon](tracks/wt_kg_1.md) | 7.37 × 18.3 × 5.2 | 762 |
| Skazka red ridges | [Skazka Canyon](tracks/wt_kg_1.md) | 43.5 × 14.9 × 11.3 | 978 |
| Castle-like pinnacles | [Skazka Canyon](tracks/wt_kg_1.md) | 65.2 × 29.7 × 15 | 978 |
| Saxaul scrub | [Skazka Canyon](tracks/wt_kg_1.md) | 13.9 × 4.17 × 5.39 | 1248 |
| Kalmak-Ashuu road | [Song-Kol](tracks/wt_kg_2.md) | 1 × 1.9 × 0.26 | 48 |
| Yak | [Song-Kol](tracks/wt_kg_2.md) | 8.36 × 1.92 × 4.07 | 1948 |
| Kamaz truck | [Song-Kol](tracks/wt_kg_2.md) | 2.8 × 2.39 × 8.33 | 724 |
| Song-Kol lake | [Song-Kol](tracks/wt_kg_2.md) | 128 × 0.255 × 68.8 | 290 |
| Yurt camp | [Song-Kol](tracks/wt_kg_2.md) | 38.8 × 3.62 × 10.1 | 2460 |
| Kok-boru riders | [Song-Kol](tracks/wt_kg_2.md) | 7.3 × 2.25 × 2.41 | 2364 |
| Petroglyph stones | [Song-Kol](tracks/wt_kg_2.md) | 13.2 × 3.39 × 4.64 | 1068 |
| Sheep flock and shepherd | [Song-Kol](tracks/wt_kg_2.md) | 25 × 2.63 × 13.1 | 9962 |
| Burana Tower | [Tash Rabat](tracks/wt_kg_3.md) | 10.5 × 25.9 × 10.5 | 648 |
| Balbal statues | [Tash Rabat](tracks/wt_kg_3.md) | 14.3 × 2.13 × 2.47 | 1092 |
| Bactrian camel | [Tash Rabat](tracks/wt_kg_3.md) | 7.15 × 3.22 × 5.7 | 2760 |
| Naryn river canyon | [Tash Rabat](tracks/wt_kg_3.md) | 24 × 1.77 × 15.4 | 368 |
| Roadside kurgan tombs | [Tash Rabat](tracks/wt_kg_3.md) | 29.3 × 4.9 × 29.3 | 804 |
| Tash Rabat caravanserai | [Tash Rabat](tracks/wt_kg_3.md) | 25.7 × 10.9 × 25.5 | 2050 |
| Marmot | [Tash Rabat](tracks/wt_kg_3.md) | 7.11 × 1.41 × 3.86 | 2057 |
| At-Bashy snow range | [Tash Rabat](tracks/wt_kg_3.md) | 200 × 70.9 × 84 | 819 |
| Surfer with board | [Great Ocean Road](tracks/wt_au_1.md) | 1.07 × 2.15 × 0.511 | 410 |
| Memorial Arch | [Great Ocean Road](tracks/wt_au_1.md) | 49.6 × 13.4 × 2.44 | 1836 |
| Split Point Lighthouse | [Great Ocean Road](tracks/wt_au_1.md) | 8.77 × 38.5 × 8.77 | 862 |
| Koala | [Great Ocean Road](tracks/wt_au_1.md) | 7.73 × 7.62 × 4.52 | 1472 |
| Twelve Apostles | [Great Ocean Road](tracks/wt_au_1.md) | 187 × 40 × 73.9 | 2836 |
| London Arch | [Great Ocean Road](tracks/wt_au_1.md) | 126 × 31.8 × 53.2 | 932 |
| Kangaroo road sign | [Great Ocean Road](tracks/wt_au_1.md) | 1.56 × 3.03 × 0.224 | 124 |
| Road train | [Uluru](tracks/wt_au_2.md) | 45.8 × 4.09 × 2.97 | 5724 |
| Outback roadhouse | [Uluru](tracks/wt_au_2.md) | 27.6 × 7.1 × 15.7 | 2192 |
| Windmill and tank | [Uluru](tracks/wt_au_2.md) | 7.49 × 12.9 × 5.95 | 1044 |
| Termite mound | [Uluru](tracks/wt_au_2.md) | 13 × 3.51 × 4.86 | 1260 |
| Red kangaroo | [Uluru](tracks/wt_au_2.md) | 10.8 × 2.35 × 2.91 | 2244 |
| Desert oak | [Uluru](tracks/wt_au_2.md) | 5.24 × 7.85 × 5.19 | 372 |
| Uluru | [Uluru](tracks/wt_au_2.md) | 310 × 66.4 × 93.2 | 440 |
| Kata Tjuta | [Uluru](tracks/wt_au_2.md) | 292 × 68.4 × 123 | 1170 |
| Spinifex | [Uluru](tracks/wt_au_2.md) | 2.29 × 0.902 × 2.32 | 40 |
| Bondi Pavilion | [Sydney Harbour](tracks/wt_au_3.md) | 37.2 × 15.3 × 9.5 | 5124 |
| Bondi Icebergs pool | [Sydney Harbour](tracks/wt_au_3.md) | 62.4 × 15.7 × 37.2 | 2356 |
| Lifesaver flags | [Sydney Harbour](tracks/wt_au_3.md) | 6.8 × 3.84 × 2.19 | 1352 |
| Luna Park entrance | [Sydney Harbour](tracks/wt_au_3.md) | 22 × 20.6 × 4.45 | 3152 |
| Jacaranda tree | [Sydney Harbour](tracks/wt_au_3.md) | 7.86 × 8.62 × 8.29 | 522 |
| Sydney ferry | [Sydney Harbour](tracks/wt_au_3.md) | 26.1 × 7.48 × 6.55 | 1582 |
| Sydney Harbour Bridge | [Sydney Harbour](tracks/wt_au_3.md) | 201 × 56.2 × 16.5 | 3900 |
| Sydney Opera House | [Sydney Harbour](tracks/wt_au_3.md) | 162 × 45.4 × 90 | 4129 |
| Fireworks | [Sydney Harbour](tracks/wt_au_3.md) | 109 × 79.2 × 37.4 | 6636 |
| Mirror Lakes | [Milford Sound](tracks/wt_nz_1.md) | 41.8 × 0.255 × 20.6 | 290 |
| Homer Tunnel | [Milford Sound](tracks/wt_nz_1.md) | 56.3 × 35.2 × 24.6 | 738 |
| Kea | [Milford Sound](tracks/wt_nz_1.md) | 7.2 × 2.42 × 1.33 | 1280 |
| One-lane bridge sign | [Milford Sound](tracks/wt_nz_1.md) | 1.65 × 3.75 × 0.224 | 124 |
| Mitre Peak | [Milford Sound](tracks/wt_nz_1.md) | 200 × 70.9 × 84 | 819 |
| Stirling Falls | [Milford Sound](tracks/wt_nz_1.md) | 150 × 121 × 129 | 8496 |
| Cruise boat | [Milford Sound](tracks/wt_nz_1.md) | 22.1 × 8.73 × 7.73 | 366 |
| Church of the Good Shepherd | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 8.1 × 12.4 × 14.8 | 1342 |
| Mount John observatory | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 34.3 × 10.1 × 12.8 | 1860 |
| Lake Pukaki road | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 26 × 0.642 × 15.1 | 380 |
| Salmon farm sheds | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 15.2 × 6.28 × 10.1 | 924 |
| Tussock grass | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 2.03 × 0.959 × 2.06 | 40 |
| Aoraki summit | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 200 × 70.9 × 84 | 819 |
| Swing bridge | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 40.2 × 10.5 × 2.7 | 1748 |
| The Hermitage Hotel | [Aoraki / Mount Cook](tracks/wt_nz_2.md) | 41.5 × 13.9 × 13.4 | 4792 |
| Rotorua Museum bath house | [Rotorua](tracks/wt_nz_3.md) | 34.9 × 18 × 11.4 | 4140 |
| Black swan | [Rotorua](tracks/wt_nz_3.md) | 10.9 × 1.68 × 4.73 | 1340 |
| Lakeland Queen paddle steamer | [Rotorua](tracks/wt_nz_3.md) | 34.4 × 14 × 6.66 | 2086 |
| Silver fern | [Rotorua](tracks/wt_nz_3.md) | 13.2 × 6.03 × 5.49 | 852 |
| Treetop walkway | [Rotorua](tracks/wt_nz_3.md) | 51.3 × 31.2 × 11.7 | 5568 |
| Pohutu geyser | [Rotorua](tracks/wt_nz_3.md) | 10.4 × 0.84 × 10.9 | 96 |
| Champagne Pool | [Rotorua](tracks/wt_nz_3.md) | 35 × 0.839 × 21.5 | 636 |
| Boiling mud pool | [Rotorua](tracks/wt_nz_3.md) | 14.1 × 1.69 × 8.75 | 1479 |
| Port Lockroy station | [Lemaire Channel](tracks/wt_aq_1.md) | 9 × 6.34 × 7.36 | 410 |
| Whale bones | [Lemaire Channel](tracks/wt_aq_1.md) | 14.5 × 2.11 × 7.09 | 1900 |
| Tabular iceberg | [Lemaire Channel](tracks/wt_aq_1.md) | 55.7 × 19 × 35.5 | 75 |
| Expedition ship | [Lemaire Channel](tracks/wt_aq_1.md) | 60.2 × 20.3 × 15.1 | 1426 |
| Zodiac boat | [Lemaire Channel](tracks/wt_aq_1.md) | 3.28 × 1.59 × 5.11 | 2658 |
| Lemaire Channel cliffs | [Lemaire Channel](tracks/wt_aq_1.md) | 43.6 × 51.7 × 11.1 | 1048 |
| Humpback tail | [Lemaire Channel](tracks/wt_aq_1.md) | 5.76 × 4.68 × 4.11 | 358 |
| Crabeater seal | [Lemaire Channel](tracks/wt_aq_1.md) | 6.5 × 2.57 × 4.14 | 333 |
| Neptune's Bellows | [Deception Island](tracks/wt_aq_2.md) | 80 × 42.2 × 49.1 | 240 |
| Chinstrap penguin | [Deception Island](tracks/wt_aq_2.md) | 12.9 × 0.789 × 7.97 | 4768 |
| Sea stack Petrel rock | [Deception Island](tracks/wt_aq_2.md) | 18.6 × 39 × 19.4 | 160 |
| Rusted whaling tanks | [Deception Island](tracks/wt_aq_2.md) | 37.9 × 8.18 × 17.2 | 3512 |
| Derelict huts | [Deception Island](tracks/wt_aq_2.md) | 13 × 7.12 × 8.36 | 446 |
| Abandoned wooden boats | [Deception Island](tracks/wt_aq_2.md) | 16 × 2.23 × 5.06 | 2004 |
| Ash-striped glacier | [Deception Island](tracks/wt_aq_2.md) | 73.7 × 30.6 × 31.5 | 3480 |
| Antarctic fur seal | [Deception Island](tracks/wt_aq_2.md) | 11.1 × 2.12 × 4.55 | 2605 |
| Spanish base huts | [Deception Island](tracks/wt_aq_2.md) | 6.48 × 4.3 × 4.92 | 324 |
| McMurdo Station | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 38.4 × 9.9 × 13.1 | 2310 |
| Tracked snow vehicle | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 10.5 × 5.05 × 4.8 | 1474 |
| Scott's hut | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 19 × 6.56 × 12.7 | 1084 |
| Frozen lake ice | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 40 × 1.9 × 16 | 1962 |
| Blood Falls | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 55.6 × 21 × 41.6 | 698 |
| Field camp tents | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 21 × 3 × 6.28 | 72 |
| Ventifact boulders | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 13.3 × 3.78 × 4.74 | 1232 |
| Mount Erebus | [McMurdo Dry Valleys](tracks/wt_aq_3.md) | 532 × 163 × 517 | 360 |
