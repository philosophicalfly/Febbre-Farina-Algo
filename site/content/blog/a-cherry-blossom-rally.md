---
title: "Where it started: a cherry blossom rally"
description: "The open source game Febbre Farina grew out of, and what happened to it in two days."
date: 2026-12-25
order: 2
kind: Making of
cover: japan
---

I did not start from an empty folder. The base is [Sakura Rally](https://github.com/SummerEngine/sakura-rally), an open source template by Summer Engine. It is a cel shaded, low poly rally through Japanese mountains, with a spring stage called Hanami Pass and an autumn stage called Momiji Valley, two cars, a career mode, its own tyre model and a trained AI driver. The code and assets are MIT licensed (the fonts are under the SIL Open Font License).

It is a pretty game. It was also the opposite of what I had in my head, and on my machine it ran at 15.6 frames per second on the first start line.

So why pick it? It already had the boring, hard parts working: a Godot project with menus, a race session, laps, a chase camera, gamepad input, low poly art that a weak GPU has a chance to draw, and a licence that lets you do what you want as long as you keep the credit. For someone who wanted to see a car moving on the first night, that is gold.

## First night

My first message was basically "download and install this to me in the ports". The list that came with it: red instead of pink, run smooth, arcade driving, don't draw what is behind the camera, and just let me pick a track.

Turning off shadows, outlines, grass, spectators and the falling petals took it to around 40 fps. The blossom trees turned red. Better, still not mine.

## Then everything went out

The next message is one I'm not proud of as a piece of writing: "update the graphics completely, there should be no cute shit in the game, it's a boy's game". I also renamed it Super Coupe Adventure, asked to get rid of every Japanese and pink element, and asked for at least 60 fps without lowering the resolution.

After that round the game had five tracks (the two original layouts plus a desert canyon, a mountain forest and a night street), a red 90s splash screen, nitro bottles, rollovers, and frame rates that stayed above 70 at 720p.

Super Coupe Adventure lasted less than a day. On the 23rd it became Febbre Farina, and I asked for every trace of the old names to disappear from menus, logo and variable names. Later the rally cars were deleted too.

## What is left of the original

Honestly, less than you would think, and more than zero. The project skeleton is still theirs, some old files that nothing drives anymore are still in the tree (there is a whole tyre model that the player's car ignores), and the licence with their name ships with the game, where it stays. If you want a starting point for your own Godot racer, go look at their repository. It gave this one its first legs.
