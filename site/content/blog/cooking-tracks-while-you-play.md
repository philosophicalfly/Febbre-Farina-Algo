---
title: "Cooking tracks while you play"
description: "Building circuits in the background without costing you frames."
date: 2026-12-25
order: 6
kind: Making of
cover: tropical
---

Generating a track on this machine takes about a minute from the menu. The first version made you sit on a loading screen for five of them, which is a great way to make somebody quit a game.

Now the game keeps a shelf. From the moment it starts, menus and races included, it tries to keep two unraced circuits of each style ready, ten in total. When you race one, another of the same style replaces it.

Sounds easy until you remember the chip. Early on, building during a race cost around 20 fps. The answer then was to pause the builder while driving, so of course I ended up waiting again. The next version had the opposite bug in spirit: any small drop in frame rate throttled the builder almost to nothing.

The current compromise: the script runs at idle priority with a duty cycle it reads from a file. It takes at most 0.8 of a core and less when the frame rate dips. If there is no track ready at all, it never goes below a floor of about 9% of the machine, which costs a race around 6 fps at 1080p. I accept that. Waiting is worse.

## The ten Designer tracks

At some point the hand built tracks looked worse than the generated ones. So I deleted them, took six generated tracks I liked, saved them as the "Designer" set, and later added four. Now there are ten permanent ones, two per style, with names like Furnace Run, Red Light Crossing, Avalanche Speedway, Vulture Run and Brimstone Circuit.

Yes, "Designer" tracks designed by dice and a scoring function. I'm at peace with it. Somebody still had to look at them and keep the good ones.

![Storm Circuit from above](/blog/track-storm-circuit.webp)

## The scene behind the menu

When you move over a track card, the circuit itself appears behind, as a 3D scene. Loading a whole track takes up to a second because it can be three million vertices, and a menu that hiccups on every button press feels broken.

The trick is that you never need the whole track there. The preview is the first 800 metres, with only what is big enough to be seen from the camera, stored already in the format the graphics chip wants. A full tab of previews is loaded in advance, so moving between cards costs nothing. My demand to the assistant was "find a way to make it fast", with an extra word in the middle that I will not type here.
