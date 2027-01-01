# 4.1 Miami, South Beach

Game id `wt_us_1`. Coordinates `25.7819, -80.1363`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** The arcade postcard: pastel Art Deco, neon, palms, turquoise water.

**Trackside.** Ocean Drive hotels, painted lifeguard towers, MacArthur Causeway, cruise ships, downtown skyline, classic convertibles, yachts.

**Driving idea.** Neon night street race.

## Road and sky

| | |
|---|---|
| Layout | loop, 3 laps of about 2.7 km |
| Width, sector by sector | 4 lanes' worth (19 m), 5 lanes' worth (24 m), 4 lanes' worth (19 m) |
| Height at the start, the two sector lines and the end | 0, 0, 0, 0 m |
| Sky | neon, clouds: few, horizon: skyline |
| Season | summer |

## Sector 1: Ocean Drive

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: Art Deco hotels. Built: open land with hills up to 1 m. Right. Required: palms and park. Built: the sea.
- Corners: 450 m straight, a square corner right, a square corner right.
- Crossings: none.
- The country's own dressing: `royal_palm`, `coconut_palm`, `deco_rose`, `deco_mint`, `deco_lemon`, `deco_lilac`, `town`, `parasols`, `surfboards`, `parked_classic`, `neon_posts`, `bathers`, `yacht`.

### Art Deco hotel

Pastel three-storey front, vertical neon sign.

- Model: `tools/febbre/models/tracks/wt_us_1/art_deco_hotel.npz` (this track only), 15.8 × 16.2 × 13.4 m, 1174 triangles near.
- Placement: in a row, left, every 34 m, 20 m from the road edge.
- References: [Miami Beach, Ocean Drive Hotel, The Colony Hotel](https://commons.wikimedia.org/wiki/File:Miami_Beach,_Ocean_Drive_Hotel,_The_Colony_Hotel.jpg) (CC BY-SA 2.0) · [Colony Hotel Miami](https://commons.wikimedia.org/wiki/File:Colony_Hotel_Miami.jpg) (CC BY-SA 3.0) · [Colony Hotel Miami Beach Izzy](https://commons.wikimedia.org/wiki/File:Colony_Hotel_Miami_Beach_Izzy.JPG) (Public domain)

### Lifeguard tower

Brightly painted hut on stilts, 4 m.

- Model: `tools/febbre/models/tracks/wt_us_1/lifeguard_tower.npz` (this track only), 7.73 × 6.95 × 4.45 m, 444 triangles near.
- Placement: in a row, right, every 130 m, 15 m from the road edge.
- References: [Lifeguard stand, Miami Beach](https://commons.wikimedia.org/wiki/File:Lifeguard_stand,_Miami_Beach.jpg) (CC BY-SA 4.0) · [Lifeguard tower in Miami Beach - november 2022](https://commons.wikimedia.org/wiki/File:Lifeguard_tower_in_Miami_Beach_-_november_2022.jpg) (CC0) · [Miami Beach lifeguard tower at Midbeach Park](https://commons.wikimedia.org/wiki/File:Miami_Beach_lifeguard_tower_at_Midbeach_Park.jpg) (CC BY-SA 4.0)

### Royal palm

Smooth grey trunk, green crown, 20 m.

- Model: `tools/febbre/models/kit/royal_palm.npz` (reusable), 9.38 × 14.9 × 9.65 m, 580 triangles near.
- Placement: in a row, both sides, every 11 m, 9.5 m from the road edge.
- References: [At Royal Botanic Gardens, Kew 2024 640 - Zingiber spectabile](https://commons.wikimedia.org/wiki/File:At_Royal_Botanic_Gardens,_Kew_2024_640_-_Zingiber_spectabile.jpg) (CC BY-SA 4.0) · [Miami - Royal Palm and grounds](https://commons.wikimedia.org/wiki/File:Miami_-_Royal_Palm_and_grounds.jpg) (Public domain) · [Miami - Hotel Royal Palm 2](https://commons.wikimedia.org/wiki/File:Miami_-_Hotel_Royal_Palm_2.jpg) (Public domain)

## Sector 2: MacArthur Causeway

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: bay with cruise ships. Built: a lake or river. Right. Required: yachts. Built: a lake or river.
- Corners: 650 m straight, a kink left.
- Crossings: a bridge (concrete).
- The country's own dressing: `royal_palm`, `coconut_palm`, `bush`, `yacht`, `white_sails`, `gulls`, `street_lamps`.

### Cruise ship

White multi-deck ship, 300 m.

- Model: `tools/febbre/models/tracks/wt_us_1/cruise_ship.npz` (this track only), 110 × 37.1 × 27.7 m, 2626 triangles near.
- Placement: backdrop on the right, 210 m out, 50% into the sector.
- References: [Carnival Glory Cruise Ship in PortMiami Florida](https://commons.wikimedia.org/wiki/File:Carnival_Glory_Cruise_Ship_in_PortMiami_Florida.jpg) (CC BY-SA 4.0) · [Norwegian Pearl Cruise Ship of Norwegian Cruise Line in Port](https://commons.wikimedia.org/wiki/File:Norwegian_Pearl_Cruise_Ship_of_Norwegian_Cruise_Line_in_PortMiami_Florida.jpg) (CC BY-SA 4.0) · [Norwegia Epic cruise ship in Port Miami Florida](https://commons.wikimedia.org/wiki/File:Norwegia_Epic_cruise_ship_in_Port_Miami_Florida.jpg) (CC BY 2.0)

### Luxury yacht

White sleek motor yacht, 25 m.

- Model: `tools/febbre/models/tracks/wt_us_1/luxury_yacht.npz` (this track only), 26.3 × 7.93 × 31.5 m, 1098 triangles near.
- Placement: 8 scattered, right, 20 to 60 m from the road edge.
- References: [Luxury yacht being loaded onto MV Endracht - geograph.org.uk](https://commons.wikimedia.org/wiki/File:Luxury_yacht_being_loaded_onto_MV_Endracht_-_geograph.org.uk_-_4274729.jpg) (CC BY-SA 2.0) · [Luxury yacht 'Kismet' moored on R Thames E of Tower Bridge -](https://commons.wikimedia.org/wiki/File:Luxury_yacht_%27Kismet%27_moored_on_R_Thames_E_of_Tower_Bridge_-_geograph.org.uk_-_4291621.jpg) (CC BY-SA 2.0) · [Luxury yacht and rig supply vessels at Trinity Quay, Aberdee](https://commons.wikimedia.org/wiki/File:Luxury_yacht_and_rig_supply_vessels_at_Trinity_Quay,_Aberdeen_-_geograph.org.uk_-_4134012.jpg) (CC BY-SA 2.0)

### MacArthur Causeway

Long flat bridge road over turquoise water.

- Model: `tools/febbre/models/tracks/wt_us_1/macarthur_causeway.npz` (this track only), 111 × 15.3 × 8 m, 2856 triangles near.
- Placement: one, left, 60 m from the road edge, 50% into the sector, facing the road.
- References: [Tichnor Bros. 499 (79451) - Miami Skyline from MacArthur Cau](https://commons.wikimedia.org/wiki/File:Tichnor_Bros._499_(79451)_-_Miami_Skyline_from_MacArthur_Causeway,_Miami,_Florida_front.jpg) (Public domain) · [Tichnor Bros. 499 (79451) - Miami Skyline from MacArthur Cau](https://commons.wikimedia.org/wiki/File:Tichnor_Bros._499_(79451)_-_Miami_Skyline_from_MacArthur_Causeway,_Miami,_Florida_back.jpg) (Public domain) · [Palm Island, Biscayne Bay, Causeway and Miami 01](https://commons.wikimedia.org/wiki/File:Palm_Island,_Biscayne_Bay,_Causeway_and_Miami_01.jpg) (Public domain)

## Sector 3: Downtown night

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: glass towers. Built: open land with hills up to 1 m. Right. Required: neon. Built: open land with hills up to 1 m.
- Corners: a square corner right, a square corner right, a chicane right.
- Crossings: none.
- The country's own dressing: `town`, `glass_tower`, `stone_tower`, `neon_tower`, `neon_tower_teal`, `office`, `royal_palm`, `hoarding_retro`, `neon_posts`, `parked_car`, `strollers`, `bulb_arch`.

### Freedom Tower

Cream Mediterranean tower with cupola, 78 m.

- Model: `tools/febbre/models/tracks/wt_us_1/freedom_tower.npz` (this track only), 20 × 46.6 × 15 m, 6778 triangles near.
- Placement: one, right, 26 m from the road edge, 40% into the sector, facing the road.
- References: [Freedom Tower Miami (top), NE view](https://commons.wikimedia.org/wiki/File:Freedom_Tower_Miami_(top),_NE_view.jpg) (Public domain) · [Freedom Tower, Miami FL December 2022](https://commons.wikimedia.org/wiki/File:Freedom_Tower,_Miami_FL_December_2022.jpg) (CC BY 2.0) · [Miami Florida 2018-01-16 - Freedom Tower](https://commons.wikimedia.org/wiki/File:Miami_Florida_2018-01-16_-_Freedom_Tower.jpg) (CC BY 2.0)

### Miami Metromover

Small automated train on a raised concrete track.

- Model: `tools/febbre/models/tracks/wt_us_1/miami_metromover.npz` (this track only), 91.6 × 11.9 × 4.4 m, 342 triangles near.
- Placement: one, left, 16 m from the road edge, 60% into the sector, facing the road.
- References: [Metromover Downtown Miami FL, 11 November 2022](https://commons.wikimedia.org/wiki/File:Metromover_Downtown_Miami_FL,_11_November_2022.jpg) (CC BY 2.0) · [Metromover Downtown Miami, March 2023](https://commons.wikimedia.org/wiki/File:Metromover_Downtown_Miami,_March_2023.jpg) (CC BY 2.0) · [Metromover Downtown Miami FL 2022](https://commons.wikimedia.org/wiki/File:Metromover_Downtown_Miami_FL_2022.jpg) (CC BY 2.0)

### Miami skyline

Cluster of glass towers on the water.

- Model: `tools/febbre/models/tracks/wt_us_1/miami_skyline.npz` (this track only), 61.9 × 73.6 × 22.2 m, 2776 triangles near.
- Placement: backdrop on the right, 150 m out, 60% into the sector.
- References: [Downtown Miami and Brickell, 31 December 2023](https://commons.wikimedia.org/wiki/File:Downtown_Miami_and_Brickell,_31_December_2023.jpg) (CC BY 2.0) · [Downtown Coconut Grove](https://commons.wikimedia.org/wiki/File:Downtown_Coconut_Grove.jpg) (CC BY 2.0) · [Miami skyline northern Brickell 20100206](https://commons.wikimedia.org/wiki/File:Miami_skyline_northern_Brickell_20100206.jpg) (CC BY 3.0)
