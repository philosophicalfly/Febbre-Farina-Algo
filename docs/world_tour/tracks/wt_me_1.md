# 9.1 Kotor Serpentine

Game id `wt_me_1`. Coordinates `42.43, 18.77`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** Tight hairpins climbing more than 900 m above a fjord-like bay.

**Trackside.** Kotor old town walls, St Tryphon Cathedral, fortress zigzag, Our Lady of the Rocks island church, cruise ship in the bay, Njeguši stone houses.

**Driving idea.** Hill climb with the bay growing below.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 2 lanes' worth (10.8 m), 2 lanes' worth (10.8 m), 3 lanes' worth (15 m) |
| Height at the start, the two sector lines and the end | 0, 30, 250, 60 m |
| Sky | afternoon, clouds: few, horizon: fjord |
| Season | summer |

## Sector 1: Old town walls

- Road. Required: cobbles. Built: **cobbles**.
- Left. Required: city walls. Built: open land with hills up to 14 m. Right. Required: bay. Built: the sea.
- Corners: a square corner left, a square corner left, a chicane right, 300 m straight, a hairpin right, a double corner left, a sweeper right.
- Crossings: none.
- The country's own dressing: `medit_cream`, `medit_ochre`, `town`, `cypress`, `stone_pine`, `bougainvillea`, `iron_lamps`, `yacht`, `strollers`, `market`.

### Kotor city walls

Grey stone walls zigzagging up a mountain.

- Model: `tools/febbre/models/tracks/wt_me_1/kotor_city_walls.npz` (this track only), 34.1 × 35.7 × 4.5 m, 864 triangles near.
- Placement: backdrop on the left, 70 m out, 45% into the sector, repeated 3 times.
- References: [Kotor City Walls, Montenegro](https://commons.wikimedia.org/wiki/File:Kotor_City_Walls,_Montenegro.jpg) (CC BY 4.0) · [Kotor City Wall](https://commons.wikimedia.org/wiki/File:Kotor_City_Wall.jpg) (CC BY-SA 4.0) · [Kotor, City Walls](https://commons.wikimedia.org/wiki/File:Kotor,_City_Walls.jpg) (CC BY-SA 4.0)

### Cathedral of Saint Tryphon

Pale stone front with two towers.

- Model: `tools/febbre/models/tracks/wt_me_1/cathedral_of_saint_tryphon.npz` (this track only), 13.5 × 22.2 × 18.4 m, 3236 triangles near.
- Placement: one, right, 22 m from the road edge, 55% into the sector, facing the road.
- References: [Cathedral of Saint Tryphon in Kotor 9-2-2022 (7) DxOVP (5263](https://commons.wikimedia.org/wiki/File:Cathedral_of_Saint_Tryphon_in_Kotor_9-2-2022_(7)_DxOVP_(52632274980).jpg) (CC BY 2.0) · [Cathedral of Saint Tryphon, Kotor, Montenegro, 2012](https://commons.wikimedia.org/wiki/File:Cathedral_of_Saint_Tryphon,_Kotor,_Montenegro,_2012.jpg) (CC0) · [Cathedral of Saint Tryphon 2025](https://commons.wikimedia.org/wiki/File:Cathedral_of_Saint_Tryphon_2025.jpg) (CC0)

### Sea Gate

Stone arched city gate with carvings.

- Model: `tools/febbre/models/tracks/wt_me_1/sea_gate.npz` (this track only), 32.9 × 17.8 × 4.59 m, 1806 triangles near.
- Placement: spans the road, 20% into the sector; posts outside the drivable space.
- References: [Kotor Sea-Gate-T 20250604 140754](https://commons.wikimedia.org/wiki/File:Kotor_Sea-Gate-T_20250604_140754.jpg) (CC BY-SA 4.0) · [Sea Gate in Kotor, Montenegro](https://commons.wikimedia.org/wiki/File:Sea_Gate_in_Kotor,_Montenegro.jpg) (CC BY-SA 4.0) · [D02.13 Kotor, Haupttor](https://commons.wikimedia.org/wiki/File:D02.13_Kotor,_Haupttor.jpg) (CC BY-SA 4.0)

## Sector 2: The serpentine

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: limestone and scrub. Built: a rock wall. Right. Required: bay below. Built: a drop.
- Corners: 9 hairpins one above the other, 360 m straight.
- Crossings: a bridge (stone).
- The country's own dressing: `cypress`, `olive`, `bush_dry`, `boulders`, `dry_wall`, `medit_cream`, `goats`.

### Kotor serpentine bends

Narrow hairpins with stone edge blocks.

- Model: `tools/febbre/models/tracks/wt_me_1/kotor_serpentine_bends.npz` (this track only), 70 × 47.4 × 44.8 m, 1281 triangles near.
- Placement: backdrop on the left, 150 m out, 50% into the sector.
- References: [Kotorske kanice 1](https://commons.wikimedia.org/wiki/File:Kotorske_kanice_1.jpg) (CC BY-SA 4.0) · [Kotorske kanice 2](https://commons.wikimedia.org/wiki/File:Kotorske_kanice_2.jpg) (CC BY-SA 4.0) · [Cetinje-Njeguši-Kotor, regionalni put R-1, Crna Gora 02](https://commons.wikimedia.org/wiki/File:Cetinje-Njegu%C5%A1i-Kotor,_regionalni_put_R-1,_Crna_Gora_02.jpg) (CC BY-SA 4.0)

### Italian cypress

Thin dark column, 15 m.

- Model: `tools/febbre/models/kit/cypress.npz` (reusable), 1.42 × 12.1 × 1.41 m, 88 triangles near.
- Placement: 46 scattered, both sides, 11 to 40 m from the road edge.
- References: [Lone tree. Bar, Montenegro](https://commons.wikimedia.org/wiki/File:Lone_tree._Bar,_Montenegro.jpg) (CC BY-SA 4.0) · [Tbilisi; area of an abondoned factory (390844399)](https://commons.wikimedia.org/wiki/File:Tbilisi;_area_of_an_abondoned_factory_(390844399).jpg) (CC BY-SA 2.0) · 1 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Cupressus+sempervirens+Montenegro&title=Special:MediaSearch&type=image)

### Njegusi stone house

Grey stone cottage, steep roof.

- Model: `tools/febbre/models/tracks/wt_me_1/njegusi_stone_house.npz` (this track only), 9 × 9.86 × 7.36 m, 386 triangles near.
- Placement: 8 scattered, both sides, 16 to 40 m from the road edge.
- References: [Njegusi - Street](https://commons.wikimedia.org/wiki/File:Njegusi_-_Street.jpg) (CC BY 2.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Njegusi+village+stone+house&title=Special:MediaSearch&type=image)

## Sector 3: Bay shore

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: island churches. Built: open land with hills up to 10 m. Right. Required: mountains. Built: the sea.
- Corners: 3 hairpins one above the other, 450 m straight, a huge bend that closes into a tight one right, 540 m straight, a middling bend left, 440 m straight.
- Crossings: a bridge (stone).
- The country's own dressing: `cypress`, `stone_pine`, `olive`, `medit_cream`, `medit_ochre`, `bougainvillea`, `fishing_boats`, `yacht`, `dry_wall`.

### Our Lady of the Rocks

Island church with blue-green dome.

- Model: `tools/febbre/models/tracks/wt_me_1/our_lady_of_the_rocks.npz` (this track only), 48 × 21.7 × 26 m, 2662 triangles near.
- Placement: one, right, 70 m from the road edge, 45% into the sector, facing the road.
- References: [Wyspa św. Jerzego w Peraście 02](https://commons.wikimedia.org/wiki/File:Wyspa_%C5%9Bw._Jerzego_w_Pera%C5%9Bcie_02.jpg) (CC BY-SA 4.0) · [Bay of Kotor from Lepetani's road](https://commons.wikimedia.org/wiki/File:Bay_of_Kotor_from_Lepetani%27s_road.jpg) (CC BY-SA 4.0) · [Nuestra Señora de las Rocas, Perast, Bahía de Kotor, Montene](https://commons.wikimedia.org/wiki/File:Nuestra_Se%C3%B1ora_de_las_Rocas,_Perast,_Bah%C3%ADa_de_Kotor,_Montenegro,_2014-04-19,_DD_42.JPG) (CC BY-SA 3.0)

### Perast bell tower

Tall stone campanile, 55 m.

- Model: `tools/febbre/models/tracks/wt_me_1/perast_bell_tower.npz` (this track only), 6.6 × 43.2 × 6.6 m, 1198 triangles near.
- Placement: one, left, 22 m from the road edge, 60% into the sector, facing the road.
- References: [Tower of St. Nikolas in Perast](https://commons.wikimedia.org/wiki/File:Tower_of_St._Nikolas_in_Perast.jpg) (CC BY-SA 3.0) · [Perast, Bay of Kotor, Montenegro (38105080686)](https://commons.wikimedia.org/wiki/File:Perast,_Bay_of_Kotor,_Montenegro_(38105080686).jpg) (CC BY 2.0) · 1 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Perast+St+Nicholas+tower&title=Special:MediaSearch&type=image)

### Bay cruise ship

Large white ship dwarfed by mountains.

- Model: `tools/febbre/models/tracks/wt_me_1/bay_cruise_ship.npz` (this track only), 90.3 × 30.4 × 22.7 m, 2650 triangles near.
- Placement: backdrop on the right, 190 m out, 75% into the sector.
- References: [Cruise ship in the Bay of Kotor 03](https://commons.wikimedia.org/wiki/File:Cruise_ship_in_the_Bay_of_Kotor_03.jpg) (CC BY-SA 4.0) · [Cruise ship in the Bay of Kotor 01](https://commons.wikimedia.org/wiki/File:Cruise_ship_in_the_Bay_of_Kotor_01.jpg) (CC BY-SA 4.0) · [Cruise ship in the Bay of Kotor 04](https://commons.wikimedia.org/wiki/File:Cruise_ship_in_the_Bay_of_Kotor_04.jpg) (CC BY-SA 4.0)
