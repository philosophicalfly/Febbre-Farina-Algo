# 3.2 Perito Moreno Glacier

Game id `wt_ar_2`. Coordinates `-50.5, -73.1333`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** A blue ice wall beside a lake. Blocks can collapse as the player passes.

**Trackside.** Steel viewing walkways, park ranger lodges, lenga beech forest, tour boats, condors, gaucho estancia.

**Driving idea.** Cold lakeside road with a scripted ice fall on the last lap.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 3 lanes' worth (15 m), 3 lanes' worth (15 m), 2 lanes' worth (10.8 m) |
| Height at the start, the two sector lines and the end | 0, 40, 90, 50 m |
| Sky | overcast, clouds: broken, horizon: alps |
| Season | autumn |

## Sector 1: Patagonian steppe

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: golden grass. Built: open land with hills up to 8 m. Right. Required: turquoise lake. Built: a lake or river.
- Corners: 900 m straight, a kink right, 700 m straight, a sweeper right, 570 m straight.
- Crossings: a bridge (steel).
- The country's own dressing: `grass_gold`, `poplar`, `bush_dry`, `ranch_fence`, `horses`, `farmhouse`, `boulders`, `sheep`.

### Gaucho estancia house

White wooden ranch house with red metal roof.

- Model: `tools/febbre/models/tracks/wt_ar_2/gaucho_estancia_house.npz` (this track only), 13 × 6.92 × 8.36 m, 518 triangles near.
- Placement: one, right, 24 m from the road edge, 40% into the sector, facing the road.
- References: [Edificio del Museo Municipal y Centro de Interpretación “El ](https://commons.wikimedia.org/wiki/File:Edificio_del_Museo_Municipal_y_Centro_de_Interpretaci%C3%B3n_%E2%80%9CEl_Charr%C3%BAa%E2%80%9D_en_Alumin%C3%A9,_Neuqu%C3%A9n,_Patagonia_Argentina.jpg) (CC BY-SA 4.0) · [Puerto de la Estancia Killik Aike Norte de Herbert Stanley F](https://commons.wikimedia.org/wiki/File:Puerto_de_la_Estancia_Killik_Aike_Norte_de_Herbert_Stanley_Felton._Fundada_en_1890_luego_administrada_por_su_hijo_Carlos_Felton.jpg) (Public domain) · [Abondoned buildings of Estancia San Gregorio Chile](https://commons.wikimedia.org/wiki/File:Abondoned_buildings_of_Estancia_San_Gregorio_Chile.jpg) (CC BY 2.0)

### Guanaco

Tan camelid, grey face, 1.8 m.

- Model: `tools/febbre/models/tracks/wt_ar_2/guanaco.npz` (this track only), 8.49 × 2.06 × 3.71 m, 2808 triangles near.
- Placement: 10 scattered, both sides, 12 to 60 m from the road edge.
- References: [Guanacos Parque Patagonia - Franco Bucci](https://commons.wikimedia.org/wiki/File:Guanacos_Parque_Patagonia_-_Franco_Bucci.jpg) (CC BY 4.0) · [Guanacos in Chacabuco valley Chilean Patagonia](https://commons.wikimedia.org/wiki/File:Guanacos_in_Chacabuco_valley_Chilean_Patagonia.jpg) (CC BY-SA 4.0) · [Parque Patagonia Choique guanaco Franco Bucci](https://commons.wikimedia.org/wiki/File:Parque_Patagonia_Choique_guanaco_Franco_Bucci.jpg) (CC BY 4.0)

### Lago Argentino shore

Milky turquoise water with brown hills.

- Model: `tools/febbre/models/tracks/wt_ar_2/lago_argentino_shore.npz` (this track only), 1.61 × 0.902 × 1.72 m, 32 triangles near.
- Placement: 140 scattered, both sides, 9.5 to 60 m from the road edge.
- References: [Lago Argentino El Calafate (27812332160)](https://commons.wikimedia.org/wiki/File:Lago_Argentino_El_Calafate_(27812332160).jpg) (CC BY-SA 2.0) · [Lago Argentino El Calafate (28058292026)](https://commons.wikimedia.org/wiki/File:Lago_Argentino_El_Calafate_(28058292026).jpg) (CC BY-SA 2.0) · [Lago Argentino El Calafate (27478112564)](https://commons.wikimedia.org/wiki/File:Lago_Argentino_El_Calafate_(27478112564).jpg) (CC BY-SA 2.0)

## Sector 2: Lenga forest

- Road. Required: gravel. Built: **gravel**.
- Left. Required: beech woods. Built: open land with hills up to 14 m. Right. Required: lake inlets. Built: a lake or river.
- Corners: esses right, 340 m straight, a huge bend that closes into a tight one left, a middling bend right, 500 m straight, a tight bend that opens into a huge one right, 300 m straight.
- Crossings: a bridge (wood).
- The country's own dressing: `maple_orange`, `maple_red`, `beech`, `bush_red`, `fern`, `crows`, `wood_fence`, `boulders_moss`.

### Lenga beech tree

Small-leaved tree, red and orange, 15 m.

- Model: `tools/febbre/models/tracks/wt_ar_2/lenga_beech_tree.npz` (this track only), 6.37 × 13.8 × 6.71 m, 522 triangles near.
- Placement: 90 scattered, both sides, 10.5 to 70 m from the road edge.
- References: [Lenga in Autumn Splendor (3328803692)](https://commons.wikimedia.org/wiki/File:Lenga_in_Autumn_Splendor_(3328803692).jpg) (CC BY 2.0) · [Lenga beech (Nothofagus pumilio) tree trunk, Tierra del Fueg](https://commons.wikimedia.org/wiki/File:Lenga_beech_(Nothofagus_pumilio)_tree_trunk,_Tierra_del_Fuego_National_Park,_Argentina.jpg) (CC BY-SA 4.0) · [Nothofagus pumilio](https://commons.wikimedia.org/wiki/File:Nothofagus_pumilio.jpg) (Public domain)

### Andean condor

Black wings 3 m span, white collar.

- Model: `tools/febbre/models/tracks/wt_ar_2/andean_condor.npz` (this track only), 21.1 × 2.38 × 15.6 m, 384 triangles near.
- Placement: 4 scattered, both sides, 14 to 40 m from the road edge.
- References: [RESERVA BIOLOGICA DE SAMA - CAMINO DEL INCA - INVIERNODSC047](https://commons.wikimedia.org/wiki/File:RESERVA_BIOLOGICA_DE_SAMA_-_CAMINO_DEL_INCA_-_INVIERNODSC04785.jpg) (CC BY-SA 4.0) · [Cañon Misión, ANMI El Palmar, Chuquisaca Bolivia 01](https://commons.wikimedia.org/wiki/File:Ca%C3%B1on_Misi%C3%B3n,_ANMI_El_Palmar,_Chuquisaca_Bolivia_01.jpg) (CC BY-SA 4.0) · [Condor des Andes mâle adulte](https://commons.wikimedia.org/wiki/File:Condor_des_Andes_m%C3%A2le_adulte.jpg) (CC BY-SA 3.0)

### Glacier tour catamaran

White passenger catamaran, 25 m.

- Model: `tools/febbre/models/tracks/wt_ar_2/glacier_tour_catamaran.npz` (this track only), 50.1 × 9.52 × 35.8 m, 656 triangles near.
- Placement: one, right, 44 m from the road edge, 60% into the sector, facing the road.
- References: [Perito Moreno Tour Boat (5451883907)](https://commons.wikimedia.org/wiki/File:Perito_Moreno_Tour_Boat_(5451883907).jpg) (CC BY 2.0) · [Boat that took us to the walk on the Perito Moreno Glacier (](https://commons.wikimedia.org/wiki/File:Boat_that_took_us_to_the_walk_on_the_Perito_Moreno_Glacier_(16544367548).jpg) (CC BY 2.0) · [Boat that took us to the walk on the Perito Moreno Glacier (](https://commons.wikimedia.org/wiki/File:Boat_that_took_us_to_the_walk_on_the_Perito_Moreno_Glacier_(16544364338).jpg) (CC BY 2.0)

## Sector 3: Ice front

- Road. Required: wet asphalt and ice. Built: **wet_asphalt**.
- Left. Required: viewing walkways. Built: open land with hills up to 12 m. Right. Required: blue ice wall. Built: a lake or river.
- Corners: a long carousel left, a hairpin right, a sweeper right, a huge bend that closes into a tight one left, 690 m straight.
- Crossings: a bridge (stone).
- The country's own dressing: `beech`, `maple_red`, `fern`, `bush`, `boulders`, `strollers`, `white_fence`.

### Perito Moreno ice wall

Jagged blue-white ice cliff, 60 m.

- Model: `tools/febbre/models/tracks/wt_ar_2/perito_moreno_ice_wall.npz` (this track only), 73.7 × 30.6 × 31.5 m, 2739 triangles near.
- Placement: backdrop on the right, 120 m out, 50% into the sector, repeated 4 times.
- References: [PeritoMoreno011](https://commons.wikimedia.org/wiki/File:PeritoMoreno011.jpg) (CC BY-SA 3.0) · [Perito moreno2](https://commons.wikimedia.org/wiki/File:Perito_moreno2.jpg) (CC BY-SA 3.0) · [Perito Moreno Glacier Front](https://commons.wikimedia.org/wiki/File:Perito_Moreno_Glacier_Front.jpg) (CC BY-SA 4.0)

### Steel viewing walkways

Grated metal boardwalks with railings.

- Model: `tools/febbre/models/tracks/wt_ar_2/steel_viewing_walkways.npz` (this track only), 22.1 × 4.52 × 2.6 m, 640 triangles near.
- Placement: in a row, right, every 27 m, 13 m from the road edge.
- References: [Glaciar Perito Moreno Argentina](https://commons.wikimedia.org/wiki/File:Glaciar_Perito_Moreno_Argentina.jpg) (CC BY-SA 4.0) · [Lago Argentino, témpanos 1994 10](https://commons.wikimedia.org/wiki/File:Lago_Argentino,_t%C3%A9mpanos_1994_10.jpg) (CC BY-SA 4.0) · [Ascensor al Glaciar](https://commons.wikimedia.org/wiki/File:Ascensor_al_Glaciar.jpg) (CC BY-SA 4.0)

### Floating icebergs

Irregular blue ice blocks in grey water.

- Model: `tools/febbre/models/tracks/wt_ar_2/floating_icebergs.npz` (this track only), 45.5 × 9.96 × 20.8 m, 408 triangles near.
- Placement: 20 scattered, right, 24 to 70 m from the road edge.
- References: [Glacial iceberg in Argentina](https://commons.wikimedia.org/wiki/File:Glacial_iceberg_in_Argentina.jpg) (CC BY 2.0) · [Upsala Glacier, Argentina](https://commons.wikimedia.org/wiki/File:Upsala_Glacier,_Argentina.jpg) (Public domain) · [Iceberg en equilibrio en el Lago Argentino](https://commons.wikimedia.org/wiki/File:Iceberg_en_equilibrio_en_el_Lago_Argentino.jpg) (CC BY-SA 4.0)
