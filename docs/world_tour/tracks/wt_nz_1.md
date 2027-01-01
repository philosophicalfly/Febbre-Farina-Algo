# 20.1 Milford Sound

Game id `wt_nz_1`. Coordinates `-44.6481, 167.9056`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** Sheer green fjord walls, waterfalls and Mitre Peak.

**Trackside.** Mitre Peak, Homer Tunnel, one-lane bridges, waterfalls, kea parrots on the road, cruise boats.

**Driving idea.** Rain-soaked forest road ending at the water.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 3 lanes' worth (15 m), 3 lanes' worth (15 m), 3 lanes' worth (15 m) |
| Height at the start, the two sector lines and the end | 40, 130, 150, 0 m |
| Sky | storm, clouds: overcast, horizon: fjord |
| Season | summer, in the air: rain |

## Sector 1: Te Anau plains

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: tussock. Built: open land with hills up to 14 m. Right. Required: beech forest. Built: a lake or river.
- Corners: 1100 m straight, a sweeper left, 510 m straight, a kink left, 570 m straight.
- Crossings: a bridge (steel).
- The country's own dressing: `beech`, `grass_gold`, `fern`, `sheep`, `ranch_fence`, `bush`, `boulders_moss`.

### Mirror Lakes

Still pools reflecting peaks.

- Model: `tools/febbre/models/tracks/wt_nz_1/mirror_lakes.npz` (this track only), 41.8 × 0.255 × 20.6 m, 290 triangles near.
- Placement: in a row, right, every 70 m, 12 m from the road edge.
- References: [Fiordland National Park, Part II - Fiordland9048](https://commons.wikimedia.org/wiki/File:Fiordland_National_Park,_Part_II_-_Fiordland9048.jpg) (CC0) · [Mirror lakes (47028042984)](https://commons.wikimedia.org/wiki/File:Mirror_lakes_(47028042984).jpg) (CC BY 2.0) · [Mirror Lakes Fiordland NZ](https://commons.wikimedia.org/wiki/File:Mirror_Lakes_Fiordland_NZ.JPG) (CC BY-SA 4.0)

### Silver beech

Mossy small-leaved trees.

- Model: `tools/febbre/models/kit/beech.npz` (reusable), 7.86 × 14 × 8.29 m, 522 triangles near.
- Placement: 100 scattered, both sides, 11 to 70 m from the road edge.
- References: [Chordeumatida New Zealand](https://commons.wikimedia.org/wiki/File:Chordeumatida_New_Zealand.jpg) (CC BY 4.0) · [A moss-lined pool in Fiordland](https://commons.wikimedia.org/wiki/File:A_moss-lined_pool_in_Fiordland.jpg) (CC BY-SA 3.0) · 1 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=beech+forest+Fiordland+New+Zealand&title=Special:MediaSearch&type=image)

### Merino sheep

Woolly sheep, 70 cm.

- Model: `tools/febbre/models/kit/sheep.npz` (reusable), 11.4 × 1.21 × 5.09 m, 4590 triangles near.
- Placement: 7 scattered, both sides, 11 to 32 m from the road edge.
- References: [Arapawa merino](https://commons.wikimedia.org/wiki/File:Arapawa_merino.jpg) (Public domain) · [Merino sheep in the townland of Brackenragh West - geograph.](https://commons.wikimedia.org/wiki/File:Merino_sheep_in_the_townland_of_Brackenragh_West_-_geograph.org.uk_-_2410728.jpg) (CC BY-SA 2.0) · [Merino sheep DSC04025](https://commons.wikimedia.org/wiki/File:Merino_sheep_DSC04025.jpg) (CC BY-SA 1.0)

## Sector 2: Homer Tunnel

- Road. Required: wet asphalt. Built: **wet_asphalt**.
- Left. Required: rock walls. Built: a rock wall. Right. Required: snow. Built: a drop.
- Corners: 500 m straight, a huge bend that closes into a tight one left, 610 m straight, a hairpin right, a long carousel left, 390 m straight.
- Crossings: a bridge (stone), a tunnel, a tunnel.
- The country's own dressing: `beech`, `fern`, `snow_grass`, `boulders`, `snow_crag`, `waterfall`.

### Homer Tunnel

Rough rock tunnel mouth under huge wall.

- Model: `tools/febbre/models/tracks/wt_nz_1/homer_tunnel.npz` (this track only), 56.3 × 35.2 × 24.6 m, 738 triangles near.
- Placement: one, left, 22 m from the road edge, 55% into the sector, facing the road.
- References: [Homer Saddle LookingWest](https://commons.wikimedia.org/wiki/File:Homer_Saddle_LookingWest.jpg) (Public domain) · [Home Tunnel west portal](https://commons.wikimedia.org/wiki/File:Home_Tunnel_west_portal.jpg) (CC BY-SA 4.0) · [Lambton Station bound Tramcar, no.203 emerging from Hataitai](https://commons.wikimedia.org/wiki/File:Lambton_Station_bound_Tramcar,_no.203_emerging_from_Hataitai_Tunnel,_City_Portal.jpg) (Public domain)

### Kea

Olive-green parrot with orange underwing.

- Model: `tools/febbre/models/tracks/wt_nz_1/kea.npz` (this track only), 7.2 × 2.42 × 1.33 m, 1280 triangles near.
- Placement: 8 scattered, both sides, 8.8 to 12 m from the road edge.
- References: [Kea (Nestor notabilis) -on a car -NZ-4c](https://commons.wikimedia.org/wiki/File:Kea_(Nestor_notabilis)_-on_a_car_-NZ-4c.jpg) (CC BY 2.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=kea+parrot+car&title=Special:MediaSearch&type=image)

### One-lane bridge sign

Road sign with red and black arrows.

- Model: `tools/febbre/models/tracks/wt_nz_1/one_lane_bridge_sign.npz` (this track only), 1.65 × 3.75 × 0.224 m, 124 triangles near.
- Placement: in a row, right, every 150 m, 8.8 m from the road edge.
- References: [One Lane Bridge Sign](https://commons.wikimedia.org/wiki/File:One_Lane_Bridge_Sign.jpg) (CC BY 2.0) · [Pike County Wrought Iron Bridge](https://commons.wikimedia.org/wiki/File:Pike_County_Wrought_Iron_Bridge.jpg) (CC BY-SA 3.0) · [2 One Lane Bridge 2 sign, Sussex, NJ CR 626 wb, March 2025](https://commons.wikimedia.org/wiki/File:2_One_Lane_Bridge_2_sign,_Sussex,_NJ_CR_626_wb,_March_2025.jpg) (CC BY-SA 4.0)

## Sector 3: Fjord

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: waterfalls. Built: a rock wall. Right. Required: fjord. Built: the sea.
- Corners: a middling bend right, 380 m straight, esses right, a sweeper right, 560 m straight, a middling bend left, 360 m straight.
- Crossings: a bridge (steel).
- The country's own dressing: `beech`, `fern_tree`, `fern`, `jungle_tree`, `boulders_moss`, `sea_rocks`, `waterfall`.

### Mitre Peak

Sharp green pyramid from dark water.

- Model: `tools/febbre/models/tracks/wt_nz_1/mitre_peak.npz` (this track only), 200 × 70.9 × 84 m, 819 triangles near.
- Placement: backdrop on the right, 300 m out, 50% into the sector.
- References: [Milford Sound - Mitre Peak](https://commons.wikimedia.org/wiki/File:Milford_Sound_-_Mitre_Peak.jpg) (CC BY-SA 3.0) · [00 1367 New Zealand - Mitre Peak (Milford Sound)](https://commons.wikimedia.org/wiki/File:00_1367_New_Zealand_-_Mitre_Peak_(Milford_Sound).jpg) (CC BY-SA 4.0) · [Milford Sound in Fiordland National Park 05](https://commons.wikimedia.org/wiki/File:Milford_Sound_in_Fiordland_National_Park_05.jpg) (CC BY-SA 4.0)

### Stirling Falls

Tall fall into the fjord.

- Model: `tools/febbre/models/tracks/wt_nz_1/stirling_falls.npz` (this track only), 150 × 121 × 129 m, 8496 triangles near.
- Placement: one, right, 70 m from the road edge, 45% into the sector, facing the road.
- References: [Milford Sound - Piopiotahi, Part II - MilfordSound8969](https://commons.wikimedia.org/wiki/File:Milford_Sound_-_Piopiotahi,_Part_II_-_MilfordSound8969.jpg) (CC0) · [Milford Sound - Piopiotahi, Part II - MilfordSound8980](https://commons.wikimedia.org/wiki/File:Milford_Sound_-_Piopiotahi,_Part_II_-_MilfordSound8980.jpg) (CC0) · [Stirling Falls Milford Sound NZ - 53778972665](https://commons.wikimedia.org/wiki/File:Stirling_Falls_Milford_Sound_NZ_-_53778972665.jpg) (Public domain)

### Cruise boat

White and blue passenger boat.

- Model: `tools/febbre/models/tracks/wt_nz_1/cruise_boat.npz` (this track only), 22.1 × 8.73 × 7.73 m, 366 triangles near.
- Placement: 3 scattered, right, 30 to 70 m from the road edge.
- References: [Cruising on Milford Sound; 2014](https://commons.wikimedia.org/wiki/File:Cruising_on_Milford_Sound;_2014.jpg) (CC0) · [Milford Mariner cruise boat at Milford Sound wharf](https://commons.wikimedia.org/wiki/File:Milford_Mariner_cruise_boat_at_Milford_Sound_wharf.jpg) (Public domain) · [Milford Sound, New Zealand (Boat Cruise)](https://commons.wikimedia.org/wiki/File:Milford_Sound,_New_Zealand_(Boat_Cruise).jpg) (CC BY 2.0)
