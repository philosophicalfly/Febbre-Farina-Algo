---
title: "Directing instead of typing"
description: "What building a game with an AI assistant was good at, and where it went wrong."
date: 2026-12-25
order: 14
kind: Making of
cover: old-west
---

People ask two opposite questions about building a game with AI. "So it just does it?" and "So it's all garbage, right?" No to both.

## What it was good at

Volume. In a few days: a track generator with validation, eleven car models as code, a synth and a radio full of songs, three split screen layouts, a netcode plan and a first implementation of it. I could not have typed that in months. It reads photos and error logs, and it writes its own throwaway tools to check things.

## Where it went wrong

It says things are done. When I asked "did you finish absolutely all", a second pass found five problems, including some already reported as fixed. A rumble after the finish line was still there. The High preset did not actually make the cars more detailed.

It cannot hear. It cannot hold a gamepad. Every report about sound or feel ended with some version of "this one you have to judge", and that is correct and also the whole game.

It overreaches when a request is vague. "Reduce the assistance" plus five other wishes turned into a car that drove itself.

I also ran several sessions at once on the same machine, which was my own brilliant idea. They edited the same folder, two of them overwrote each other's documents, and at one point they were sending messages to each other about who was allowed to touch the game. It was like managing a very polite team with one shared keyboard.

## What I would tell you

Write your rules in a file and keep it current. Ours includes things like "never yellow" and "do not redraw the Fido Cupola front". Ask for checks a script can run. Keep backups, because "go back to yesterday at five" has to be possible. Play it yourself, a lot.

And be specific. I was rude to the thing more than once and it never helped. "The bar line is one beat late" would have. "Trash" did not.

The decisions that made this game mine are small ones: which eleven cars, no snare, red, the diagonal split, throwing away a whole night of driving code. Somebody has to want something in particular. That job did not go anywhere.
