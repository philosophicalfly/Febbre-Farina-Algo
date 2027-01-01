# 15.1 Tianmen Mountain

Game id `wt_cn_1`. Coordinates `29.0499, 110.4789`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in [ENGINE.md](../ENGINE.md).

**Why here.** 99 bends in about 11 km, leading to a giant natural arch in the sky.

**Trackside.** Heaven's Gate arch and its 999 steps, the long cableway, glass skywalk, mountain temple, mist.

**Driving idea.** The game's signature hill climb.

## Road and sky

| | |
|---|---|
| Layout | point to point, once over about 8.1 km |
| Width, sector by sector | 4 lanes' worth (19 m), 2 lanes' worth (10.8 m), 2 lanes' worth (10.8 m) |
| Height at the start, the two sector lines and the end | 0, 40, 270, 400 m |
| Sky | mist, clouds: broken, horizon: karst |
| Season | summer |

## Sector 1: Zhangjiajie city

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: towers. Built: open land with hills up to 8 m. Right. Required: cableway. Built: open land with hills up to 8 m.
- Corners: 500 m straight, a square corner left, 800 m straight, a sweeper left, 900 m straight.
- Crossings: none.
- The country's own dressing: `town`, `china_shops`, `china_house`, `flats`, `ginkgo`, `bamboo`, `paper_lanterns`, `scooters`, `stone_lions`, `parked_car`.

### Tianmen cable car

Small cabins on very long cable.

- Model: `tools/febbre/models/tracks/wt_cn_1/tianmen_cable_car.npz` (this track only), 108 × 42 × 5.98 m, 1052 triangles near.
- Placement: one, right, 40 m from the road edge, 45% into the sector, facing the road.
- References: [C39-110](https://commons.wikimedia.org/wiki/File:C39-110.jpg) (CC BY-SA 4.0) · [Tianmen Mountain 20180326 094818](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_20180326_094818.jpg) (CC BY-SA 4.0) · [Tianmen Mountain 20180326 094808](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_20180326_094808.jpg) (CC BY-SA 4.0)

### Chinese paifang arch

Ornate roofed memorial gateway.

- Model: `tools/febbre/models/tracks/wt_cn_1/chinese_paifang_arch.npz` (this track only), 46.1 × 16.5 × 6.15 m, 1488 triangles near.
- Placement: spans the road, 25% into the sector; posts outside the drivable space.
- References: [China Town Manchester Paifang - geograph.org.uk - 5249960](https://commons.wikimedia.org/wiki/File:China_Town_Manchester_Paifang_-_geograph.org.uk_-_5249960.jpg) (CC BY-SA 2.0) · [20260722 Stone Archway in Yunlong Mountain Xuzhou 01](https://commons.wikimedia.org/wiki/File:20260722_Stone_Archway_in_Yunlong_Mountain_Xuzhou_01.jpg) (CC BY-SA 4.0) · [Chinese gate.Paifang. (48185329771)](https://commons.wikimedia.org/wiki/File:Chinese_gate.Paifang._(48185329771).jpg) (CC0)

### Red lanterns street

Strings of round red lanterns.

- Model: `tools/febbre/models/kit/paper_lanterns.npz` (reusable), 4.2 × 3.3 × 0.68 m, 522 triangles near.
- Placement: in a row, both sides, every 24 m, 9 m from the road edge.
- References: [SZ 深圳 Shenzhen 龍崗 Longgang 雅寶公園 Yabao Park 般若禪寺 Prajna Templ](https://commons.wikimedia.org/wiki/File:SZ_%E6%B7%B1%E5%9C%B3_Shenzhen_%E9%BE%8D%E5%B4%97_Longgang_%E9%9B%85%E5%AF%B6%E5%85%AC%E5%9C%92_Yabao_Park_%E8%88%AC%E8%8B%A5%E7%A6%AA%E5%AF%BA_Prajna_Temple_entrance_Chinese_gate_n_red_lanterns_March_2025_R12S_01.jpg) (CC0) · [Dance of the Dragon Fortune and Festivity on Ongpin Street](https://commons.wikimedia.org/wiki/File:Dance_of_the_Dragon_Fortune_and_Festivity_on_Ongpin_Street.jpg) (CC BY-SA 4.0) · [Red Chinese Lanterns at Night](https://commons.wikimedia.org/wiki/File:Red_Chinese_Lanterns_at_Night.jpg) (CC BY 2.0)

## Sector 2: Ninety-nine bends

- Road. Required: asphalt. Built: **asphalt**.
- Left. Required: rock wall. Built: a rock wall. Right. Required: drop. Built: a drop.
- Corners: 4 hairpins one above the other, an omega right, 3 hairpins one above the other.
- Crossings: a bridge (stone), a tunnel, a tunnel.
- The country's own dressing: `bamboo`, `jungle_tree`, `fern`, `boulders_moss`, `dry_wall`, `green_karst`.

### Tianmen 99 bends

Coiled hairpins seen from above.

- Model: `tools/febbre/models/tracks/wt_cn_1/tianmen_99_bends.npz` (this track only), 70 × 47.4 × 44.8 m, 1281 triangles near.
- Placement: backdrop on the right, 150 m out, 50% into the sector.
- References: [Winding road, Tianmen Mountain](https://commons.wikimedia.org/wiki/File:Winding_road,_Tianmen_Mountain.jpg) (CC BY 2.5) · [Tianmen Mountain Heaven Gate arch Zhangjiajie](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_Heaven_Gate_arch_Zhangjiajie.jpg) (CC BY 4.0) · [Tian Menshan Mountain 3](https://commons.wikimedia.org/wiki/File:Tian_Menshan_Mountain_3.jpg) (Public domain)

### Misty limestone cliffs

Vertical rock in cloud.

- Model: `tools/febbre/models/tracks/wt_cn_1/misty_limestone_cliffs.npz` (this track only), 177 × 85.4 × 75.4 m, 1632 triangles near.
- Placement: backdrop on the right, 180 m out, 50% into the sector.
- References: [Rocky cliffs Aruba](https://commons.wikimedia.org/wiki/File:Rocky_cliffs_Aruba.jpg) (CC BY 2.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Tianmen+Mountain+cliff+clouds&title=Special:MediaSearch&type=image)

### Shuttle bus

Green or white small coach.

- Model: `tools/febbre/models/kit/city_bus.npz` (reusable), 4.48 × 3.09 × 19 m, 574 triangles near.
- Placement: in a row, left, every 240 m, 11 m from the road edge.
- References: [Isuzu Cream-red Shuttle Bus M8 at Sanam luang](https://commons.wikimedia.org/wiki/File:Isuzu_Cream-red_Shuttle_Bus_M8_at_Sanam_luang.jpg) (CC0) · [Isuzu Cream-red Shuttle Bus M3 at Sanam luang](https://commons.wikimedia.org/wiki/File:Isuzu_Cream-red_Shuttle_Bus_M3_at_Sanam_luang.jpg) (CC0) · [Isuzu Cream-red Shuttle Bus M12 at Sanam luang](https://commons.wikimedia.org/wiki/File:Isuzu_Cream-red_Shuttle_Bus_M12_at_Sanam_luang.jpg) (CC0)

## Sector 3: Heaven's Gate

- Road. Required: stone paving. Built: **stone_slab**.
- Left. Required: stairway. Built: open land with hills up to 30 m. Right. Required: arch. Built: a drop.
- Corners: a hairpin right, 570 m straight, a long carousel left, a hairpin right, 460 m straight, a middling bend right, a double corner left, 300 m straight.
- Crossings: a bridge (stone).
- The country's own dressing: `pine`, `bamboo`, `fern`, `boulders`, `stone_lions`, `pilgrims`, `green_karst`.

### Heaven's Gate arch

Natural hole through mountain, 130 m high.

- Model: `tools/febbre/models/tracks/wt_cn_1/heaven_s_gate_arch.npz` (this track only), 190 × 135 × 50.8 m, 328 triangles near.
- Placement: backdrop on the left, 130 m out, 45% into the sector.
- References: [Tianmen 38313-Zhangjiajie (49046808983)](https://commons.wikimedia.org/wiki/File:Tianmen_38313-Zhangjiajie_(49046808983).jpg) (CC BY 2.0) · [Tianmen 38334-Zhangjiajie (49046809583)](https://commons.wikimedia.org/wiki/File:Tianmen_38334-Zhangjiajie_(49046809583).jpg) (CC BY 2.0) · [Tianmen 38304-Zhangjiajie (49046808073)](https://commons.wikimedia.org/wiki/File:Tianmen_38304-Zhangjiajie_(49046808073).jpg) (CC BY 2.0)

### Tianmenshan Temple

Golden-brown tiled temple halls.

- Model: `tools/febbre/models/kit/tiled_temple.npz` (reusable), 19.8 × 8.65 × 11.8 m, 1848 triangles near.
- Placement: one, right, 26 m from the road edge, 65% into the sector, facing the road.
- References: [Tianmen Mountain temple I (30000795430)](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_temple_I_(30000795430).jpg) (CC BY-SA 2.0) · [Tianmen Mountain temple III (30000792010)](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_temple_III_(30000792010).jpg) (CC BY-SA 2.0) · [Tianmen Mountain temple II (30000793970)](https://commons.wikimedia.org/wiki/File:Tianmen_Mountain_temple_II_(30000793970).jpg) (CC BY-SA 2.0)

### Cliff glass walkway

Glass path bolted to a cliff.

- Model: `tools/febbre/models/tracks/wt_cn_1/cliff_glass_walkway.npz` (this track only), 32.9 × 24.2 × 10.7 m, 3326 triangles near.
- Placement: one, left, 14 m from the road edge, 40% into the sector, facing the road.
- References: [Hoover Mason Trestle Walkway, Steel Stacks, Bethlehem, PA](https://commons.wikimedia.org/wiki/File:Hoover_Mason_Trestle_Walkway,_Steel_Stacks,_Bethlehem,_PA.jpg) (CC BY-SA 2.0) · 2 more to choose: [image search](https://commons.wikimedia.org/w/index.php?search=Tianmen+glass+skywalk&title=Special:MediaSearch&type=image)
