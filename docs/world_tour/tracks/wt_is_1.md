# 8.1 Reynisfjara

Game id `wt_is_1`. Coordinates `63.4035, -19.0474`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** Black sand, basalt columns, white surf, sea stacks.

**Trackside.** Reynisdrangar stacks, basalt organ cliff, Vík's red-roofed church, puffins, turf houses, Skógafoss waterfall.

**Driving idea.** Beach sprint, sneaker waves as hazards.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 3 lanes' worth (15 m), 3 lanes' worth (15 m), 4 lanes' worth (19 m) |
| Height at the start, the two sector lines and the end | 0, 40, 0, 0 m |
| Sky | overcast, clouds: broken, horizon: cones |
| Season | summer |

## Sector 1: South coast farms

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: green cliffs. Built: a rock wall. Right. Required: waterfall. Built: open land with hills up to 14 m.
- Corners: 1000 m straight, a sweeper right, 800 m straight, a kink right, 370 m straight.
- Crossings: a bridge (steel).
- The country's own dressing: `grass_green`, `heather`, `boulders_moss`, `ranch_fence`, `turf_house`, `sheep`, `hay_bales`, `nordic_white`, `waterfall`.

### Skogafoss

Wide white curtain, 60 m, off a green cliff.

- Model: `tools/febbre/models/tracks/wt_is_1/skogafoss.npz` (this track only), 110 × 85.7 × 101 m, 6672 triangles near.
- Placement: one, right, 30 m from the road edge, 50% into the sector, facing the road.
- References: [Skógafoss Waterfall, Iceland, 20240720 1318 2975](https://commons.wikimedia.org/wiki/File:Sk%C3%B3gafoss_Waterfall,_Iceland,_20240720_1318_2975.jpg) (CC BY 4.0) · [Skógafoss Waterfall, Iceland, 20240720 1330 2993](https://commons.wikimedia.org/wiki/File:Sk%C3%B3gafoss_Waterfall,_Iceland,_20240720_1330_2993.jpg) (CC BY 4.0) · [Skógafoss Waterfall, Iceland, 20240720 1320 2981](https://commons.wikimedia.org/wiki/File:Sk%C3%B3gafoss_Waterfall,_Iceland,_20240720_1320_2981.jpg) (CC BY 4.0)

### Icelandic turf house

Gabled fronts under grass roofs.

- Model: `tools/febbre/models/tracks/wt_is_1/icelandic_turf_house.npz` (this track only), 23.8 × 6.55 × 9.42 m, 760 triangles near.
- Placement: one, right, 22 m from the road edge, 75% into the sector, facing the road.
- References: [SkogarMuseumOutside](https://commons.wikimedia.org/wiki/File:SkogarMuseumOutside.jpg) (CC BY-SA 4.0) · [Museo marítimo Ósvör, Bolungarvík, Vestfirðir, Islandia, 201](https://commons.wikimedia.org/wiki/File:Museo_mar%C3%ADtimo_%C3%93sv%C3%B6r,_Bolungarv%C3%ADk,_Vestfir%C3%B0ir,_Islandia,_2014-08-15,_DD_066.JPG) (CC BY-SA 4.0) · [Cabaña subterránea en la región de Búðahraun, Vesturland, Is](https://commons.wikimedia.org/wiki/File:Caba%C3%B1a_subterr%C3%A1nea_en_la_regi%C3%B3n_de_B%C3%BA%C3%B0ahraun,_Vesturland,_Islandia,_2014-08-14,_DD_046.JPG) (CC BY-SA 4.0)

### Icelandic horse

Small sturdy horse, long mane, 1.35 m.

- Model: `tools/febbre/models/tracks/wt_is_1/icelandic_horse.npz` (this track only), 6.32 × 1.91 × 4.3 m, 3208 triangles near.
- Placement: 8 scattered, both sides, 12 to 40 m from the road edge.
- References: [IcelandicHorseInWinter](https://commons.wikimedia.org/wiki/File:IcelandicHorseInWinter.jpg) (CC BY-SA 3.0) · [Búlandshöfði, Vesturland, Islandia, 2014-08-14, DD 085](https://commons.wikimedia.org/wiki/File:B%C3%BAlandsh%C3%B6f%C3%B0i,_Vesturland,_Islandia,_2014-08-14,_DD_085.JPG) (CC BY-SA 4.0) · [Grey dun icelandic horse-crop](https://commons.wikimedia.org/wiki/File:Grey_dun_icelandic_horse-crop.jpg) (Public domain)

## Sector 2: Vik village

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: lupins. Built: open land with hills up to 20 m. Right. Required: hills. Built: open land with hills up to 20 m.
- Corners: a huge bend that closes into a tight one right, 300 m straight, a square corner left, 410 m straight, a middling bend right, 490 m straight, a square corner left, a sweeper left.
- Crossings: none.
- The country's own dressing: `lupins`, `grass_green`, `birch`, `nordic_white`, `nordic_red`, `ranch_fence`, `horses`, `boulders_moss`.

### Vik church

White church, red roof, on a hill.

- Model: `tools/febbre/models/tracks/wt_is_1/vik_church.npz` (this track only), 7.1 × 16.7 × 12.5 m, 1236 triangles near.
- Placement: one, left, 34 m from the road edge, 50% into the sector, facing the road.
- References: [Church of light](https://commons.wikimedia.org/wiki/File:Church_of_light.jpg) (CC BY 4.0) · [Víkurkirkja in Iceland](https://commons.wikimedia.org/wiki/File:V%C3%ADkurkirkja_in_Iceland.jpg) (CC BY 2.5) · [Reyniskirkja Church,Vík í Mýrdal, Suðurland,Ísland](https://commons.wikimedia.org/wiki/File:Reyniskirkja_Church,V%C3%ADk_%C3%AD_M%C3%BDrdal,_Su%C3%B0urland,%C3%8Dsland.jpg) (CC BY-SA 4.0)

### Nootka lupin field

Purple flower spikes, 0.6 m.

- Model: `tools/febbre/models/kit/lupins.npz` (reusable), 5.9 × 1.34 × 4.06 m, 440 triangles near.
- Placement: 60 scattered, both sides, 9 to 24 m from the road edge.
- References: [Ingólfsfjall seen from Route 35 (Biskupstungnabraut)](https://commons.wikimedia.org/wiki/File:Ing%C3%B3lfsfjall_seen_from_Route_35_(Biskupstungnabraut).jpg) (CC BY-SA 4.0) · [Lupine Field in Winter (4334499789)](https://commons.wikimedia.org/wiki/File:Lupine_Field_in_Winter_(4334499789).jpg) (CC BY 2.0) · [20230728-FS-AB-Deer-Mountain-Lupines-0011 (53320432302)](https://commons.wikimedia.org/wiki/File:20230728-FS-AB-Deer-Mountain-Lupines-0011_(53320432302).jpg) (Public domain)

### Atlantic puffin

Black and white bird, orange beak.

- Model: `tools/febbre/models/tracks/wt_is_1/atlantic_puffin.npz` (this track only), 5.56 × 0.579 × 3.85 m, 2384 triangles near.
- Placement: 8 scattered, both sides, 10 to 22 m from the road edge.
- References: [Puffin Latrabjarg Iceland](https://commons.wikimedia.org/wiki/File:Puffin_Latrabjarg_Iceland.jpg) (CC BY 3.0) · [Fratercula arctica in flight, Borgarfjörður eystri, Iceland,](https://commons.wikimedia.org/wiki/File:Fratercula_arctica_in_flight,_Borgarfj%C3%B6r%C3%B0ur_eystri,_Iceland,_20240717_1136_1678.jpg) (CC BY 4.0) · [027 Atlantic puffin in flight with mouth full of fishes Phot](https://commons.wikimedia.org/wiki/File:027_Atlantic_puffin_in_flight_with_mouth_full_of_fishes_Photo_by_Giles_Laurent.jpg) (CC BY-SA 4.0)

## Sector 3: Black beach

- Road. Required: black sand. Built: **ash**.
- Left. Required: basalt wall. Built: a rock wall. Right. Required: surf. Built: the sea.
- Corners: 1300 m straight, a sweeper right, 470 m straight, a kink left, 400 m straight.
- Crossings: none.
- The country's own dressing: `dune_grass`, `basalt`, `boulders_black`, `sea_rocks`, `gulls`.

### Basalt column cliff

Stepped hexagonal dark columns.

- Model: `tools/febbre/models/tracks/wt_is_1/basalt_column_cliff.npz` (this track only), 17.3 × 13.9 × 7.06 m, 1632 triangles near.
- Placement: in a row, left, every 18 m, 16 m from the road edge.
- References: [Reynisfjara - Basalt columns - Iceland - panoramio](https://commons.wikimedia.org/wiki/File:Reynisfjara_-_Basalt_columns_-_Iceland_-_panoramio.jpg) (CC BY-SA 3.0) · [Rock columns at Reynisfjara Beach](https://commons.wikimedia.org/wiki/File:Rock_columns_at_Reynisfjara_Beach.jpg) (CC BY 3.0) · [Basalt Columns (9502391353)](https://commons.wikimedia.org/wiki/File:Basalt_Columns_(9502391353).jpg) (CC BY-SA 2.0)

### Reynisdrangar sea stacks

Three dark pointed rocks, 66 m.

- Model: `tools/febbre/models/tracks/wt_is_1/reynisdrangar_sea_stacks.npz` (this track only), 100 × 63 × 31.4 m, 1968 triangles near.
- Placement: backdrop on the right, 150 m out, 55% into the sector.
- References: [Reynisfjara and Reynisdrangar, Iceland](https://commons.wikimedia.org/wiki/File:Reynisfjara_and_Reynisdrangar,_Iceland.jpg) (CC BY-SA 4.0) · [Reynisdrangar Sea Stacks at Reynisfjara Beach](https://commons.wikimedia.org/wiki/File:Reynisdrangar_Sea_Stacks_at_Reynisfjara_Beach.jpg) (CC0) · [Reynisdrangar basalt rocks](https://commons.wikimedia.org/wiki/File:Reynisdrangar_basalt_rocks.jpg) (CC BY-SA 4.0)

### Sneaker waves

White surf running up black sand.

- Model: `tools/febbre/models/tracks/wt_is_1/sneaker_waves.npz` (this track only), 26 × 0.642 × 15.1 m, 380 triangles near.
- Placement: in a row, right, every 30 m, 17 m from the road edge.
- References: [Winter Waves (Unsplash)](https://commons.wikimedia.org/wiki/File:Winter_Waves_(Unsplash).jpg) (CC0) · [Sculptures Of The Sea (164183907)](https://commons.wikimedia.org/wiki/File:Sculptures_Of_The_Sea_(164183907).jpeg) (CC BY 3.0) · 1 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Reynisfjara+waves+black+beach&title=Special:MediaSearch&type=image)
