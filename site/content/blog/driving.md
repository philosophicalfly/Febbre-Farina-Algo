---
title: "Driving, or how I learned to hate steering assistance"
description: "S curves, a drift button, one big revert and why first place must not be easy."
date: 2026-12-25
order: 3
kind: Making of
cover: pine
---

![In race, the current HUD](/media/shots/riviera.webp)

The driving took more arguments than anything else.

The original game simulates tyres. For an arcade racer on a gamepad I did not want that, so the player's car is not physically simulated at all anymore: it is frozen as far as the physics engine cares, and a script carries it along the road, keeping track of how far it is and how far to the side. All of the feel comes from that one model, and rivals use the same one.

## The night it got worse

At first the model helped you. Auto aim, limited steering, the car straightening itself. I asked to reduce the help. Then I asked for more things on top: cornering should cost speed, hills should matter, lifting off should slow you hard.

The next day I had a car that steered by itself. My exact feedback was that it was garbage and had been better before. The fix was not to tune it. I asked to throw away all the driving changes of that night, go back to the version from five in the afternoon of the previous day, and add only the things I still wanted.

It is the best decision I made in this project. When a game feels wrong after ten small changes, you usually cannot find which one did it by poking.

## What the car does today

Speed over time follows a logistic curve, the S shape from your school math. It builds, pulls hardest in the middle and eases near the top. It takes about eleven seconds to go flat out, around 238 km/h, or about 317 with boost.

There is a small lie in the speedometer. The car covers road 20% faster than the number says. I wanted it to feel quick while the dials, gears and engine revs stayed the same, and multiplying only the distance does exactly that.

There is no steering assistance. If you take your hands off in a bend, you run straight and go wide. If you hold the wheel into the bend, you never slide the other way.

Every lap has one or two corners that are properly hard. In a 60 metre radius corner you brake to something under 185 km/h, or you drift. Everything else you can hold with the wheel.

Drift is a button. The car never drifts on its own. Press it and pick a side, Mario Kart style, and that side is locked until you let go. Press it without steering and you skid straight ahead and lose some speed, at most 15% of what you had when you started. I asked twice for less turning and more sideways slide, because a drift that just turns harder looks like nothing.

## Winning

The fifteen rivals have the same skill, the same pull and the same boost. The only difference between them is top speed, spread from the fastest down to 84% of it, with a bit of luck each race so two neighbours sometimes tie and fight. They start fast and settle into their real pace during the first third of the race. The front twelve on the grid fire three boosts at the lights, so you cannot use yours at the start and drive off.

My rule was: first place must be possible and must not be easy. Whether it is tuned right, I still don't know. A computer driver can tell you it finished second. It can't tell you if losing felt fair.
