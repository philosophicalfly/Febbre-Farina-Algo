---
title: "Sixty frames on an office chip"
description: "What it took to hold 60 fps on the kind of graphics chip found in an office laptop."
date: 2026-12-25
order: 10
kind: Making of
cover: redwoods
---

The target was never negotiable: 60 fps at native resolution on an Intel HD 620, in Low and Medium, split screen included. High is allowed to drop to 30.

"Just lower the render resolution" was the first thing tried, on the first night. I said no.

## What bought frames

Tracks are baked into blocks with vertex lighting, so the chip does very little per pixel. Blocks behind the camera or past the fog are not drawn. Each rival is a single merged mesh. Shadows are gone in Low, short in Medium. The roadside junk you can crash into is looked up in buckets, so sixteen cars don't each search the whole lap on every tick.

## Bugs that looked like "the hardware is weak"

In two player mode, every race after the first ran at 41 fps. The old split view was being queued for deletion and stayed alive long enough for the engine to draw a third view. Removing it from the scene tree immediately fixed it.

The rev counter, a little dial, was expensive enough that two of them redrawn every frame cost split screen its 60. It now caches its face and redraws the needle.

The minimap drew its road one line segment at a time. On an 8 km circuit with two maps on screen, that shows. It is two batched draw calls now and never draws more than 800 metres.

## The day I unplugged the TV

My laptop panel is 1080p, and the game had been tuned at 720p. Single player on Medium dropped to 37 fps, split screen to 46 and the garage to 24. Medium at 1080p now turns off anti aliasing and sun shadows, split screen also loses the ink outlines, and the garage loses its lamps. All three came back to 60.

High sits far below, around 42 in single player and 36 in split, and I have not measured it again since the latest track and drift changes.

## Measuring is its own problem

Half of the scary numbers during this project were false. Another copy of the game testing in the background, or the track generator chewing a core, and the reading is garbage. Now the rule is to look at the process list before believing any fps counter.
