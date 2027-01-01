# 13.3 Shirakawa-go

Game id `wt_jp_3`. Coordinates `36.2575, 136.9067`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** Steep thatched farmhouses under deep snow, windows glowing.

**Trackside.** Gasshō-zukuri houses, rice fields, wooden suspension bridge, small shrine, snowmen, hill viewpoint.

**Driving idea.** Snowy night drift.

## Road and sky

| | |
|---|---|
| Layout | loop, 3 laps of about 2.7 km |
| Width, sector by sector | 2 lanes' worth (10.8 m), 3 lanes' worth (15 m), 2 lanes' worth (10.8 m) |
| Height at the start, the two sector lines and the end | 70, 30, 0, 70 m |
| Sky | night, clouds: overcast, horizon: alps |
| Season | winter, in the air: snow |

## Sector 1: Snow forest road

- Road. Required: snow. Built: **snow**.
- Left. Required: cedar trees. Built: open land with hills up to 20 m. Right. Required: river. Built: a lake or river.
- Corners: a middling bend right, a hairpin right, a middling bend left.
- Crossings: a tunnel.
- The country's own dressing: `snow_pine`, `frost_tree`, `bush_snow`, `snow_wall`, `boulders_snow`, `snow_poles`.

### Japanese cedar

Tall straight dark conifers.

- Model: `tools/febbre/models/kit/snow_pine.npz` (reusable), 5.09 × 13.1 × 5.09 m, 376 triangles near.
- Placement: 100 scattered, both sides, 11 to 70 m from the road edge.
- References: [Japanese cedar bark rough 8k (Charlotte Baglioni via Poly Ha](https://commons.wikimedia.org/wiki/File:Japanese_cedar_bark_rough_8k_(Charlotte_Baglioni_via_Poly_Haven).jpg) (CC0) · [Japanese cedar bark diff 8k (Charlotte Baglioni via Poly Hav](https://commons.wikimedia.org/wiki/File:Japanese_cedar_bark_diff_8k_(Charlotte_Baglioni_via_Poly_Haven).jpg) (CC0) · [Japanese cedar bark arm 8k (Charlotte Baglioni via Poly Have](https://commons.wikimedia.org/wiki/File:Japanese_cedar_bark_arm_8k_(Charlotte_Baglioni_via_Poly_Haven).jpg) (CC0)

### Snow poles and marker

Red-white arrow posts above the road.

- Model: `tools/febbre/models/tracks/wt_jp_3/snow_poles_and_marker.npz` (this track only), 29.8 × 4.95 × 1.91 m, 1120 triangles near.
- Placement: in a row, both sides, every 40 m, 8.3 m from the road edge.
- References: [Snow poles in Japan - panoramio.](https://commons.wikimedia.org/wiki/File:Snow_poles_in_Japan_-_panoramio..jpg) (CC BY 3.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=snow+pole+road+Japan&title=Special:MediaSearch&type=image)

### Japanese macaque

Grey monkey with red face.

- Model: `tools/febbre/models/tracks/wt_jp_3/japanese_macaque.npz` (this track only), 8.49 × 2.42 × 6.51 m, 2484 triangles near.
- Placement: 6 scattered, both sides, 9.5 to 20 m from the road edge.
- References: [Japanese macaque also called snow monkey 04](https://commons.wikimedia.org/wiki/File:Japanese_macaque_also_called_snow_monkey_04.jpg) (CC BY-SA 4.0) · [Japanese macaque also called snow monkey 03](https://commons.wikimedia.org/wiki/File:Japanese_macaque_also_called_snow_monkey_03.jpg) (CC BY-SA 4.0) · [Japanese macaque also called snow monkey 01](https://commons.wikimedia.org/wiki/File:Japanese_macaque_also_called_snow_monkey_01.jpg) (CC BY-SA 4.0)

## Sector 2: Suspension bridge

- Road. Required: packed snow. Built: **snow**.
- Left. Required: river. Built: a lake or river. Right. Required: bridge. Built: open land with hills up to 8 m.
- Corners: 400 m straight, a long carousel right.
- Crossings: a bridge (steel).
- The country's own dressing: `snow_pine`, `frost_tree`, `bush_snow`, `japan_house_snow`, `boulders_snow`, `snow_wall`.

### Deai suspension bridge

Long footbridge with concrete towers.

- Model: `tools/febbre/models/tracks/wt_jp_3/deai_suspension_bridge.npz` (this track only), 80.6 × 19.6 × 5.4 m, 2084 triangles near.
- Placement: one, left, 36 m from the road edge, 45% into the sector, facing the road.
- References: [Deai-bashi Bridge in Winter, Shirakawa-go 2015](https://commons.wikimedia.org/wiki/File:Deai-bashi_Bridge_in_Winter,_Shirakawa-go_2015.jpg) (CC BY-SA 4.0) · [Winter @Shirakawa-gō ,So Beautiful, Village of Shirakawa,Gif](https://commons.wikimedia.org/wiki/File:Winter_@Shirakawa-g%C5%8D_,So_Beautiful,_Village_of_Shirakawa,Gifu_Prefecture,Japan_-_panoramio.jpg) (CC BY-SA 3.0) · [Shirakawa in winter; Gifu Prefecture; February 2018 (17)](https://commons.wikimedia.org/wiki/File:Shirakawa_in_winter;_Gifu_Prefecture;_February_2018_(17).jpg) (CC BY 2.0)

### Shogawa river

Green water between snow banks.

- Model: `tools/febbre/models/tracks/wt_jp_3/shogawa_river.npz` (this track only), 9.28 × 2.4 × 5.91 m, 75 triangles near.
- Placement: in a row, left, every 40 m, 14 m from the road edge.
- References: [庄川 Shogawa River - panoramio (1)](https://commons.wikimedia.org/wiki/File:%E5%BA%84%E5%B7%9D_Shogawa_River_-_panoramio_(1).jpg) (CC BY 3.0) · [庄川 Shogawa River - panoramio](https://commons.wikimedia.org/wiki/File:%E5%BA%84%E5%B7%9D_Shogawa_River_-_panoramio.jpg) (CC BY 3.0) · [Shogawa River from Deaibashi Bridge (north)](https://commons.wikimedia.org/wiki/File:Shogawa_River_from_Deaibashi_Bridge_(north).JPG) (CC BY-SA 4.0)

### Snowman

Two-ball snowman, 1.5 m.

- Model: `tools/febbre/models/tracks/wt_jp_3/snowman.npz` (this track only), 2.84 × 2.72 × 1.87 m, 715 triangles near.
- Placement: 10 scattered, both sides, 9 to 18 m from the road edge.
- References: [Creative Snowman Christmas Decoration from Paper](https://commons.wikimedia.org/wiki/File:Creative_Snowman_Christmas_Decoration_from_Paper.jpg) (CC BY 2.0) · [Snowman in CP (40920)](https://commons.wikimedia.org/wiki/File:Snowman_in_CP_(40920).jpg) (CC BY-SA 4.0) · [The Snowman No. 2](https://commons.wikimedia.org/wiki/File:The_Snowman_No._2.jpg) (Public domain)

## Sector 3: Thatched village

- Road. Required: snow and ice. Built: **ice**.
- Left. Required: farmhouses. Built: open land with hills up to 8 m. Right. Required: fields. Built: open land with hills up to 8 m.
- Corners: a double corner left, a square corner right, a kink right.
- Crossings: none.
- The country's own dressing: `town`, `japan_house_snow`, `snow_pine`, `frost_tree`, `bush_snow`, `stone_lanterns`, `snowman`, `snow_wall`.

### Gassho-zukuri house

Very steep thick thatch roof, 12 m.

- Model: `tools/febbre/models/tracks/wt_jp_3/gassho_zukuri_house.npz` (this track only), 13.7 × 13.1 × 14.8 m, 580 triangles near.
- Placement: 16 scattered, left, 18 to 75 m from the road edge.
- References: [Triplets Gassho-zukuri houses (Shirakawa-go) Gifu (499081882](https://commons.wikimedia.org/wiki/File:Triplets_Gassho-zukuri_houses_(Shirakawa-go)_Gifu_(49908188231).jpg) (CC BY-SA 2.0) · [Gassho-zukuri 2](https://commons.wikimedia.org/wiki/File:Gassho-zukuri_2.jpg) (CC BY-SA 3.0) · [View of houses near Ogimachi Bus Stop from Deaibashi Bridge](https://commons.wikimedia.org/wiki/File:View_of_houses_near_Ogimachi_Bus_Stop_from_Deaibashi_Bridge.JPG) (CC BY-SA 4.0)

### Myozenji bell tower

Thatched temple gate with bell.

- Model: `tools/febbre/models/tracks/wt_jp_3/myozenji_bell_tower.npz` (this track only), 8.24 × 11.6 × 7 m, 484 triangles near.
- Placement: one, right, 14 m from the road edge, 55% into the sector, facing the road.
- References: [Myozenji Temple (Shirakawa Village, Gifu Prefecture) 01](https://commons.wikimedia.org/wiki/File:Myozenji_Temple_(Shirakawa_Village,_Gifu_Prefecture)_01.jpg) (CC BY-SA 4.0) · [Myozenji Temple (Shirakawa Village, Gifu Prefecture) 03](https://commons.wikimedia.org/wiki/File:Myozenji_Temple_(Shirakawa_Village,_Gifu_Prefecture)_03.jpg) (CC BY-SA 4.0) · [Myozenji Temple (Shirakawa Village, Gifu Prefecture) 02](https://commons.wikimedia.org/wiki/File:Myozenji_Temple_(Shirakawa_Village,_Gifu_Prefecture)_02.jpg) (CC BY-SA 4.0)

### Lit village at night

Glowing windows under deep snow.

- Model: `tools/febbre/models/tracks/wt_jp_3/lit_village_at_night.npz` (this track only), 25.7 × 11.6 × 15.9 m, 1160 triangles near.
- Placement: 6 scattered, right, 16 to 60 m from the road edge.
- References: [Colourfully lit Balzan Church Belfry](https://commons.wikimedia.org/wiki/File:Colourfully_lit_Balzan_Church_Belfry.jpg) (CC BY-SA 4.0) · [Jaya Bageshwori Temple Jaya Bageshwori Chabahil Kathmandu Ne](https://commons.wikimedia.org/wiki/File:Jaya_Bageshwori_Temple_Jaya_Bageshwori_Chabahil_Kathmandu_Nepal_Rajesh_Dhungana_(4).jpg) (CC BY-SA 4.0) · [Jaya Bageshwori Temple Jaya Bageshwori Chabahil Kathmandu Ne](https://commons.wikimedia.org/wiki/File:Jaya_Bageshwori_Temple_Jaya_Bageshwori_Chabahil_Kathmandu_Nepal_Rajesh_Dhungana_(5).jpg) (CC BY-SA 4.0)
