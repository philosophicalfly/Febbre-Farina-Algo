# 10.1 Giza

Game id `wt_eg_1`. Coordinates `29.9761, 31.1328`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** The most recognisable skyline in history.

**Trackside.** The three great pyramids, the Sphinx, Grand Egyptian Museum, camel caravans, market tents, Cairo minarets on the horizon.

**Driving idea.** Desert road circling the plateau at sunset.

## Road and sky

| | |
|---|---|
| Layout | loop, 3 laps of about 2.7 km |
| Width, sector by sector | 4 lanes' worth (19 m), 4 lanes' worth (19 m), 4 lanes' worth (19 m) |
| Height at the start, the two sector lines and the end | 0, 0, 0, 0 m |
| Sky | sunset, clouds: clear, horizon: dunes |
| Season | summer |

## Sector 1: Cairo edge

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: market and palms. Built: open land with hills up to 1 m. Right. Required: minarets. Built: open land with hills up to 1 m.
- Corners: 550 m straight, a square corner right.
- Crossings: none.
- The country's own dressing: `town`, `arab_house`, `arab_house_white`, `flats_brick`, `date_palm`, `market`, `parked_car`, `strollers`, `city_poles`.

### Cairo minaret

Slim pencil minarets and domes.

- Model: `tools/febbre/models/tracks/wt_eg_1/cairo_minaret.npz` (this track only), 37.8 × 41.1 × 29.5 m, 7334 triangles near.
- Placement: one, right, 30 m from the road edge, 50% into the sector, facing the road.
- References: [Mosque of Muhammad Ali, Cairo Citadel](https://commons.wikimedia.org/wiki/File:Mosque_of_Muhammad_Ali,_Cairo_Citadel.jpg) (Public domain) · [Mosque of Muhammad Ali, Cairo2026 13](https://commons.wikimedia.org/wiki/File:Mosque_of_Muhammad_Ali,_Cairo2026_13.jpg) (Public domain) · [Mosque of Muhammad Ali, Cairo2026 49](https://commons.wikimedia.org/wiki/File:Mosque_of_Muhammad_Ali,_Cairo2026_49.jpg) (Public domain)

### Date palm

Rough trunk, grey-green fronds, 20 m.

- Model: `tools/febbre/models/kit/date_palm.npz` (reusable), 6.78 × 10.6 × 6.45 m, 678 triangles near.
- Placement: in a row, both sides, every 16 m, 10 m from the road edge.
- References: [Crate maker](https://commons.wikimedia.org/wiki/File:Crate_maker.jpg) (CC BY-SA 4.0) · [The Miracle of the Palm Tree on the Flight to Egypt MET DP14](https://commons.wikimedia.org/wiki/File:The_Miracle_of_the_Palm_Tree_on_the_Flight_to_Egypt_MET_DP144072.jpg) (CC0) · [Egypt and palm](https://commons.wikimedia.org/wiki/File:Egypt_and_palm.jpg) (CC BY 4.0)

### Market stall

Lamps, cloth and brass goods.

- Model: `tools/febbre/models/tracks/wt_eg_1/market_stall.npz` (this track only), 13.8 × 2.72 × 2.57 m, 4616 triangles near.
- Placement: in a row, right, every 40 m, 13 m from the road edge.
- References: [Jamones y bacalao en el Mercado Municipal de Sao Paulo](https://commons.wikimedia.org/wiki/File:Jamones_y_bacalao_en_el_Mercado_Municipal_de_Sao_Paulo.jpg) (CC BY-SA 4.0) · [Market Stall with Display of Smoked Fish](https://commons.wikimedia.org/wiki/File:Market_Stall_with_Display_of_Smoked_Fish.jpg) (CC0) · [Market stall - geograph.org.uk - 5543678](https://commons.wikimedia.org/wiki/File:Market_stall_-_geograph.org.uk_-_5543678.jpg) (CC BY-SA 2.0)

## Sector 2: Pyramid plateau

- Road. Required: packed sand. Built: **sand**.
- Left. Required: pyramids. Built: open land with hills up to 3 m. Right. Required: dunes. Built: open land with hills up to 3 m.
- Corners: a long carousel right, a square corner left, a kink left.
- Crossings: none.
- The country's own dressing: `dune`, `dune_grass`, `date_palm`, `camels`, `camp`, `boulders_sand`, `nomad_tents`.

### Great Pyramid

Tan stone pyramid, 139 m.

- Model: `tools/febbre/models/tracks/wt_eg_1/great_pyramid.npz` (this track only), 154 × 97 × 156 m, 216 triangles near.
- Placement: backdrop on the left, 200 m out, 45% into the sector.
- References: [Lepsius-Expedition-Cheops-Pyramide (full)](https://commons.wikimedia.org/wiki/File:Lepsius-Expedition-Cheops-Pyramide_(full).jpg) (Public domain) · [Spelterini Pyramids](https://commons.wikimedia.org/wiki/File:Spelterini_Pyramids.jpg) (Public domain) · [Great Sphinx of Giza (أبو الهول)](https://commons.wikimedia.org/wiki/File:Great_Sphinx_of_Giza_(%D8%A3%D8%A8%D9%88_%D8%A7%D9%84%D9%87%D9%88%D9%84).jpg) (CC BY-SA 4.0)

### Pyramid of Khafre

Pyramid with smooth casing cap, 136 m.

- Model: `tools/febbre/models/tracks/wt_eg_1/pyramid_of_khafre.npz` (this track only), 144 × 93 × 146 m, 216 triangles near.
- Placement: backdrop on the right, 280 m out, 65% into the sector.
- References: [Spelterini Pyramids](https://commons.wikimedia.org/wiki/File:Spelterini_Pyramids.jpg) (Public domain) · [The Great Pyramid & The Pyramid of Khafre with the Great Sph](https://commons.wikimedia.org/wiki/File:The_Great_Pyramid_%26_The_Pyramid_of_Khafre_with_the_Great_Sphinx_in_the_foreground.jpg) (CC BY-SA 4.0) · [Pyramid of Khafre, south-west corner](https://commons.wikimedia.org/wiki/File:Pyramid_of_Khafre,_south-west_corner.jpg) (CC BY 2.0)

### Camel and rider

Saddled dromedary with bright cloth, 2.2 m.

- Model: `tools/febbre/models/kit/camels.npz` (reusable), 10.2 × 3.71 × 8.62 m, 1926 triangles near.
- Placement: 9 scattered, both sides, 11 to 30 m from the road edge.
- References: [Camels resting at the Pyramids of Giza](https://commons.wikimedia.org/wiki/File:Camels_resting_at_the_Pyramids_of_Giza.jpg) (CC BY-SA 4.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=camel+Giza+pyramids&title=Special:MediaSearch&type=image)

## Sector 3: Sphinx finish

- Road. Required: stone paving. Built: **stone_slab**.
- Left. Required: temple ruins. Built: open land with hills up to 2 m. Right. Required: museum. Built: open land with hills up to 2 m.
- Corners: 350 m straight, a square corner right, a square corner right, a kink right.
- Crossings: none.
- The country's own dressing: `date_palm`, `bush_dry`, `arab_house`, `strollers`, `parked_car`, `street_lamps`, `old_columns`.

### Great Sphinx

Lion body with human head, 20 m high.

- Model: `tools/febbre/models/tracks/wt_eg_1/great_sphinx.npz` (this track only), 21.5 × 20.5 × 53.1 m, 1040 triangles near.
- Placement: one, right, 46 m from the road edge, 45% into the sector, facing the road.
- References: [Great Sphinx (أبو الهول)](https://commons.wikimedia.org/wiki/File:Great_Sphinx_(%D8%A3%D8%A8%D9%88_%D8%A7%D9%84%D9%87%D9%88%D9%84).jpg) (CC BY-SA 4.0) · [Great Sphinx of Giza (أبو الهول)](https://commons.wikimedia.org/wiki/File:Great_Sphinx_of_Giza_(%D8%A3%D8%A8%D9%88_%D8%A7%D9%84%D9%87%D9%88%D9%84).jpg) (CC BY-SA 4.0) · [Spelterini Pyramids](https://commons.wikimedia.org/wiki/File:Spelterini_Pyramids.jpg) (Public domain)

### Grand Egyptian Museum

Huge triangular stone-and-glass front.

- Model: `tools/febbre/models/tracks/wt_eg_1/grand_egyptian_museum.npz` (this track only), 110 × 24.6 × 47.5 m, 2102 triangles near.
- Placement: backdrop on the left, 85 m out, 60% into the sector.
- References: [Grand Egyptian Museum Facade 3](https://commons.wikimedia.org/wiki/File:Grand_Egyptian_Museum_Facade_3.jpg) (CC BY-SA 4.0) · [Grand Egyptian Museum Facade 2](https://commons.wikimedia.org/wiki/File:Grand_Egyptian_Museum_Facade_2.jpg) (CC BY-SA 4.0) · [Grand Egyptian Museum Facade](https://commons.wikimedia.org/wiki/File:Grand_Egyptian_Museum_Facade.jpg) (CC BY-SA 4.0)

### Obelisk

Tapering pink granite needle, 20 m.

- Model: `tools/febbre/models/tracks/wt_eg_1/obelisk.npz` (this track only), 4.4 × 22.4 × 4.4 m, 148 triangles near.
- Placement: one, right, 12 m from the road edge, 25% into the sector, facing the road.
- References: [Egyptian obelisk - geograph.org.uk - 6689877](https://commons.wikimedia.org/wiki/File:Egyptian_obelisk_-_geograph.org.uk_-_6689877.jpg) (CC BY-SA 2.0) · [-Egyptian Obelisk, "Cleopatra's Needle," in Alexandria, Egyp](https://commons.wikimedia.org/wiki/File:-Egyptian_Obelisk,_%22Cleopatra%27s_Needle,%22_in_Alexandria,_Egypt-_MET_DP147834.jpg) (CC0) · [Speculum Romanae Magnificentiae- The Egyptian Obelisk of Aug](https://commons.wikimedia.org/wiki/File:Speculum_Romanae_Magnificentiae-_The_Egyptian_Obelisk_of_Augustus_MET_DP870570.jpg) (CC0)
