---
title: "Cars made of Python"
description: "Every car is a text file. Here is how it becomes a model, and how often that failed."
date: 2026-12-25
order: 8
kind: Making of
cover: grand-prix
---

Nobody opened Blender and pushed vertices around for these cars. Each one is a description in a Python file, in metres: the side profile of the nose, the side profile of the tail, the roof line, then a list of parts seen head on (lamps, grilles, vents, bumper strips). A builder script runs inside Blender in the background and produces the model. Every car comes out twice, a normal one and a finer one used when you play alone on High.

I like this a lot more than I expected. A car is a text file. You can diff it.

It also failed a lot.

## "The front is way different from the pictures"

That was my complaint, more than once, in less polite words. The models had lamps floating on the bonnet, lamps the wrong size, noses that could belong to any hatchback from anywhere.

What helped was forcing the process to look at reality. Several photos per car, front and rear, compared side by side with renders. Each car got its own end profile, so there is a real face for the lamps to sit on, where before the body was a generic loft with stickers. And the build now stops with an error if a front or rear part lands on top of the bonnet or the boot. A rule a script can check is worth ten of me saying "careful with the lamps".

Another check renders each car against a magenta background and looks for magenta showing through the windows. Holes are very obvious that way.

## The Fido Cupola

The Fido Cupola is the flagship, and its front is the one thing I will not let anyone touch: the big lamp covers on the bonnet and one wide slim slot. There was a rounder redraw. I rejected it. The project guide now literally says not to redraw it.

## Small things

Every number plate says FEBBRE or FARINA in the logo lettering on dark grey, picked at random. The black lines around the glass are matte and all the same width. At one point they were shiny, and the reason was lovely: the code that finds rim materials searched for "rim", and the material for the frames is called "trim".

These are stylised cars with few polygons, drawn with ink outlines. From the right angle they are clearly the car. From a bad angle, some are a generous interpretation. The Rino Ginevra and the pop up lamp lids of the Mascherati Merat are the ones I would look at first.
