---
title: "The track generator: corners first, then make the loop close"
description: "How random corners become a circuit that closes, crosses itself once and is worth driving."
date: 2026-12-25
order: 5
kind: Making of
cover: autumn
---

![Red Light Crossing, a figure eight, from above](/blog/track-figure-eight.webp)

The whole thing is one Python script. It runs on your own machine, with Python, numpy and Pillow. No network and no AI involved at play time. Rules and seeded dice: the same seed gives the same track.

## A lap is a sentence made of corners

Each track has a personality. "Power" must have two hairpins and long straights into heavy braking. "Flowing" must have esses and a sweeper. There are also "technical", "speedway" and "grand prix". After the mandatory corners, the rest are drawn from a short list that suits the style.

Each corner type is a little recipe with ranges. A hairpin turns between 150 and 180 degrees with a tight radius. A sweeper turns 60 to 130 degrees on a radius of 230 to 320 metres. A kink barely turns. Esses alternate left and right three or four times. Sometimes one corner turns against the others, and that is what gives a circuit those bays that go back inside, so it does not look like a potato.

## Closing the loop

This is my favourite part. After you glue random corners and straights together, you almost never arrive back where you started.

Because the corners add up to 360 degrees (or to zero in a figure eight), the headings are already fine. What is left is position and length, and you can fix those only by changing how long the straights are. That is three equations (two for closing the loop, one for total length) with several unknowns. The code solves it with a pseudo inverse, clips every straight to its allowed range, and repeats 200 times. If it still does not close within 4 metres, the candidate is thrown away.

Then the curvature is run twice through a moving average, so you ease into a corner and ease out of it. It is a cheap imitation of the clothoid curves that road engineers use.

## Picking the interesting one

One valid lap is not enough. The generator tries up to 9000 assemblies and stops after 30 sound loops (14 for figure eights), then keeps the best by a score. The score rewards variety of curvature (measured as entropy), changes of direction, one properly long straight and a shape with bays. It punishes a lap that is too much straight or too little, and a shape that is too stretched.

After that, one or two corners are squeezed down to a 60 metre radius. They keep the same total turning, packed into a shorter arc, so the rest of the lap still lines up.

## Figure eights, bridges and tunnels

For an eight, the two halves turn in opposite directions. It must cross exactly once, at more than 55 degrees, on a nearly straight piece, and then one road climbs 10.5 metres over the other. Tunnels go on straights, far from the crossing, and each one gets a mountain built over it in the colours of that part of the track, because a tunnel standing alone in a field looks silly.

Height comes from three sine waves added together, scaled down until no slope passes 7.5%.

## The part that says no

Before a track is saved it is measured: length, bend radius, slope, no two stretches of road on top of each other, no scenery triangle inside the space you can drive, ground just under the road everywhere. If anything fails, it rolls new dice. In one test run, 100 tracks of the final design passed without needing that. The design has changed since, so take it as a snapshot.
