# 5.3 Copper Canyon

Game id `wt_mx_3`. Coordinates `27.5161, -107.7658`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** A canyon system larger and greener than the Grand Canyon, crossed by a famous railway.

**Trackside.** El Chepe train racing alongside, Divisadero lookout, suspension bridge, cable car, Creel wooden station, pine forest, balancing rock.

**Driving idea.** Rim-to-floor descent, race the train.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 3 lanes' worth (15 m), 3 lanes' worth (15 m), 2 lanes' worth (10.8 m) |
| Height at the start, the two sector lines and the end | 330, 300, 200, 0 m |
| Sky | noon, clouds: few, horizon: mesa |
| Season | summer |

## Sector 1: Creel pine plateau

- Road. Required: dirt. Built: **dirt**.
- Left. Required: pine forest. Built: open land with hills up to 14 m. Right. Required: log houses. Built: open land with hills up to 14 m.
- Corners: 600 m straight, a sweeper right, a kink right, 500 m straight, esses right, a square corner right.
- Crossings: none.
- The country's own dressing: `pine_tall`, `oak`, `fern`, `log_cabin`, `hoodoo`, `log_pile`, `horses`, `wood_fence`, `boulders_red`.

### Creel railway station

Low station building by the track.

- Model: `tools/febbre/models/tracks/wt_mx_3/creel_railway_station.npz` (this track only), 13 × 6.54 × 7.36 m, 518 triangles near.
- Placement: one, right, 16 m from the road edge, 35% into the sector, facing the road.
- References: [Estación Creel del Tren Chepe](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Creel_del_Tren_Chepe.jpg) (CC0) · [Estación de ferrocarril, El Chepe, Creel](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_de_ferrocarril,_El_Chepe,_Creel.jpg) (CC BY-SA 4.0) · [Creel-Station](https://commons.wikimedia.org/wiki/File:Creel-Station.jpg) (CC BY-SA 4.0)

### Balancing rock

Tall knobbly stone pillars.

- Model: `tools/febbre/models/tracks/wt_mx_3/balancing_rock.npz` (this track only), 20.7 × 13.3 × 6 m, 1620 triangles near.
- Placement: one, left, 20 m from the road edge, 65% into the sector, facing the road.
- References: [Balancing rock, Atsgara Valley, Mount Zagedan, Caucasus Moun](https://commons.wikimedia.org/wiki/File:Balancing_rock,_Atsgara_Valley,_Mount_Zagedan,_Caucasus_Mountains.jpg) (CC BY 4.0) · [Balancing rock - geograph.org.uk - 6170799](https://commons.wikimedia.org/wiki/File:Balancing_rock_-_geograph.org.uk_-_6170799.jpg) (CC BY-SA 2.0) · [Balancing rock below Beinn Nuis - geograph.org.uk - 3063636](https://commons.wikimedia.org/wiki/File:Balancing_rock_below_Beinn_Nuis_-_geograph.org.uk_-_3063636.jpg) (CC BY-SA 2.0)

### Mexican pine

Tall pine with red-brown trunk.

- Model: `tools/febbre/models/kit/pine_tall.npz` (reusable), 6.04 × 19.6 × 6.03 m, 376 triangles near.
- Placement: 90 scattered, both sides, 11 to 70 m from the road edge.
- References: [Mexican pine](https://commons.wikimedia.org/wiki/File:Mexican_pine.jpg) (CC BY 2.0) · [Mexican pine branch](https://commons.wikimedia.org/wiki/File:Mexican_pine_branch.jpg) (CC0) · [Pinotaeda in Mexico](https://commons.wikimedia.org/wiki/File:Pinotaeda_in_Mexico.jpg) (CC0)

## Sector 2: Railway rim

- Road. Required: gravel. Built: **gravel**.
- Left. Required: track and bridges. Built: a rock wall. Right. Required: canyon. Built: a drop.
- Corners: a huge bend that closes into a tight one left, 420 m straight, a middling bend right, a huge bend that closes into a tight one left, a hairpin right, 730 m straight.
- Crossings: a bridge (wood), a tunnel.
- The country's own dressing: `pine`, `oak`, `bush_dry`, `boulders_red`, `ranch_fence`, `market`, `goats`.

### El Chepe train

Diesel passenger train in green and red livery.

- Model: `tools/febbre/models/tracks/wt_mx_3/el_chepe_train.npz` (this track only), 65 × 3.8 × 3 m, 3396 triangles near.
- Placement: one, right, 28 m from the road edge, 30% into the sector, facing the road.
- References: [Copper Canyon Railway](https://commons.wikimedia.org/wiki/File:Copper_Canyon_Railway.jpg) (CC BY 2.0) · [El Chepe Train](https://commons.wikimedia.org/wiki/File:El_Chepe_Train.jpg) (CC BY-SA 2.5) · [Estación de ferrocarril, El Chepe, Creel](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_de_ferrocarril,_El_Chepe,_Creel.jpg) (CC BY-SA 4.0)

### Chepe railway bridge

Steel and concrete viaduct over a gorge.

- Model: `tools/febbre/models/tracks/wt_mx_3/chepe_railway_bridge.npz` (this track only), 88.8 × 23.9 × 4.8 m, 2364 triangles near.
- Placement: one, right, 46 m from the road edge, 55% into the sector, facing the road.
- References: [Puente Agua Caliente (55247117154)](https://commons.wikimedia.org/wiki/File:Puente_Agua_Caliente_(55247117154).jpg) (CC BY 4.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Chepe+railway+bridge+Chihuahua&title=Special:MediaSearch&type=image)

### Divisadero lookout

Railed platform above layered canyon.

- Model: `tools/febbre/models/tracks/wt_mx_3/divisadero_lookout.npz` (this track only), 12.2 × 3.12 × 5.2 m, 336 triangles near.
- Placement: one, right, 12 m from the road edge, 80% into the sector, facing the road.
- References: [Divisadero, Barrancas del Cobre, Chihuahua](https://commons.wikimedia.org/wiki/File:Divisadero,_Barrancas_del_Cobre,_Chihuahua.jpg) (CC BY-SA 2.0) · [Divisadero](https://commons.wikimedia.org/wiki/File:Divisadero.JPG) (Public domain) · [Cañón del Cobre, CHH](https://commons.wikimedia.org/wiki/File:Ca%C3%B1%C3%B3n_del_Cobre,_CHH.jpg) (CC BY-SA 4.0)

## Sector 3: Canyon descent

- Road. Required: rocky dirt. Built: **lava_gravel**.
- Left. Required: rock walls. Built: a rock wall. Right. Required: river. Built: a lake or river.
- Corners: 6 hairpins one above the other, a square corner right, 390 m straight, a middling bend left, 420 m straight.
- Crossings: a bridge (stone).
- The country's own dressing: `fan_palm`, `prickly_pear`, `saguaro`, `bush_dry`, `adobe`, `boulders_red`, `goats`, `citrus`, `dry_wall`.

### Copper Canyon walls

Deep green and ochre ravines.

- Model: `tools/febbre/models/tracks/wt_mx_3/copper_canyon_walls.npz` (this track only), 228 × 49.1 × 133 m, 1334 triangles near.
- Placement: backdrop on the left, 120 m out, 50% into the sector.
- References: [Cañón del Cobre, CHH](https://commons.wikimedia.org/wiki/File:Ca%C3%B1%C3%B3n_del_Cobre,_CHH.jpg) (CC BY-SA 4.0) · [Barranca del Cobre-El Divisadero17-10-2005CIMG3344](https://commons.wikimedia.org/wiki/File:Barranca_del_Cobre-El_Divisadero17-10-2005CIMG3344.jpg) (CC BY-SA 3.0) · [Barranca del cobre 4](https://commons.wikimedia.org/wiki/File:Barranca_del_cobre_4.jpg) (Public domain)

### ZipRider cable car

Red cabin on a long cable.

- Model: `tools/febbre/models/tracks/wt_mx_3/ziprider_cable_car.npz` (this track only), 108 × 28 × 5.19 m, 914 triangles near.
- Placement: one, right, 40 m from the road edge, 50% into the sector, facing the road.
- References: [Teleférico Barrancas Cobre](https://commons.wikimedia.org/wiki/File:Telef%C3%A9rico_Barrancas_Cobre.jpg) (CC BY 2.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Teleferico+Barrancas+del+Cobre&title=Special:MediaSearch&type=image)

### Urique mission church

Lone brick mission with domed tower.

- Model: `tools/febbre/models/tracks/wt_mx_3/urique_mission_church.npz` (this track only), 8.1 × 16.7 × 14.8 m, 1348 triangles near.
- Placement: one, right, 17 m from the road edge, 75% into the sector, facing the road.
- References: [STS120LaunchHiRes-edit1](https://commons.wikimedia.org/wiki/File:STS120LaunchHiRes-edit1.jpg) (Public domain) · [Solar Orbiter’s widest high-res view of the Sun ESA508430](https://commons.wikimedia.org/wiki/File:Solar_Orbiter%E2%80%99s_widest_high-res_view_of_the_Sun_ESA508430.jpg) (CC BY-SA 3.0 igo) · [Misión de Santa Rosalía Mulegé](https://commons.wikimedia.org/wiki/File:Misi%C3%B3n_de_Santa_Rosal%C3%ADa_Muleg%C3%A9.jpg) (CC0)
