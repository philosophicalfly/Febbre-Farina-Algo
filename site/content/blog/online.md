---
title: "Online, or the part that is not finished"
description: "Netcode for sixteen cars that touch each other, and what is still missing."
date: 2026-12-25
order: 13
kind: Making of
cover: norway-drift
---

I asked about multiplayer and the first answer assumed I wanted to race a couple of friends. No. I want to plan as if strangers will show up, on a small budget, starting from Brazil.

The design is the classic one for fast games where players touch each other. The server owns the truth. Your game sends only button presses, never positions. It predicts every car forward, and when a snapshot from the server disagrees, it rewinds and replays. Transport is ENet over UDP, which Godot already ships, because with TCP one lost packet makes everything behind it wait.

This game suits prediction well. A car is a distance along the road plus an offset to the side, so guessing where a rival will be in 150 ms keeps them on the asphalt through a bend for free.

## Where the plan was wrong

Replaying all sixteen cars was too slow, so now only your car and those within 15 metres are replayed fully. A fixed input buffer missed 5% of inputs on a jittery connection, so the margin follows the jitter. An 11 MB track did not arrive in time on a bad line, so the loading wait went up to three minutes.

## Numbers

All of this was tested in containers on one four core box with artificial ping, jitter and packet loss. A room of sixteen with eight bots costs about 2 ms of server time per tick in the worst 1% of ticks, and one core holds six such rooms. Each player downloads about 15 KB per second.

One target is missed. With sixteen cars at 80 ms ping, your own car visibly jumps between 1.4 and 3.9 times per minute, and the goal was at most one. It comes from things your machine cannot know yet, like another driver hitting boost or touching you.

## Hosting

Cloudflare was my first idea and did not fit: its containers don't take UDP from players. The cheapest well known option we settled on is AWS Lightsail, where a 2 GB box is listed at 12 dollars a month.

## What "not finished" means

The code is merged and a full online race works against a bot on my machine. There is no public server. Nothing is deployed. Nobody has judged by playing whether the crashes feel right over a real connection. If you pick ONLINE in the menu today, it looks for a server on your own machine, and you have to start it yourself.
