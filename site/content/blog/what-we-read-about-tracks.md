---
title: "What we read before generating a single track"
description: "Articles, one paper and an honest gap: what shaped the track generator."
date: 2026-12-25
order: 4
kind: Making of
cover: japan-town
---

The first generator made wobbly loops and figure eights. They closed, they did not cross themselves badly, and they were all the same track wearing a different hat. I asked for circuits that look like somebody designed them, and before rewriting it the assistant went searching.

Here is what it found and what actually ended up in the code. I'm separating the two on purpose, because it is very easy to list ten links and pretend all of them matter.

## Luke McMillan, "A rational approach to racing game track design"

[The article](https://www.gamedeveloper.com/design/a-rational-approach-to-racing-game-track-design) was published in 2011 on what is now Game Developer. McMillan looks at tracks through five things: the race line, clipping points (the spot at the edge of the road you aim for), track width, camber and height changes. A corner gets harder when the angle between entry, clipping point and exit is sharper, or when those points are closer together. There are also practical numbers, like a lane being about 1.6 car widths wide.

He writes about hand built tracks, mostly arcade racers like Maximum Tune and Initial D. What our generator took from it is the idea that corner variety matters and that a straight should have a purpose.

## Loiacono, Cardamone and Lanzi

These researchers at Politecnico di Milano worked on generating tracks for a high end racing game with evolutionary computation. The paper is "Automatic track generation for high-end racing games using evolutionary computation", in IEEE Transactions on Computational Intelligence and AI in Games, 2011. The idea that reached us is that diversity is a big part of what makes a track interesting, and one thing you can measure is how varied the curvature is along a lap.

Now the confession. We never read the full paper. The PDF link we had returned a 404, the other copies I tried today refused the request, and what guided the code was a summary from search results. So the generator borrows one idea, the diversity of curvature, and nothing about their actual method. It does not evolve anything. If you want the real thing, the [ResearchGate page](https://www.researchgate.net/publication/224251606_Automatic_Track_Generation_for_High-End_Racing_Games_Using_Evolutionary_Computation) is where the search pointed.

## Real circuits and general principles

[RaceTrackDesigner's principles page](https://racetrackdesigner.com/race-track-design-principles.html) talks about decreasing and increasing radius corners, long straights into heavy braking for overtaking, and rhythm, meaning contrast in speed and direction over a lap. We also searched for the corner sequences people love at Suzuka, Spa, Silverstone and Monza. That is where the vocabulary of the generator comes from: hairpin, chicane, esses, double apex, a bend that tightens, a bend that opens.

## The road we did not take

The popular recipe for procedural circuits is different. Gustavo Maciel describes it well in [Generating procedural racetracks](https://www.gamedeveloper.com/programming/generating-procedural-racetracks) (2013): scatter random points, take the convex hull, push the points apart, displace midpoints, smooth with a spline. It is short and it works. The catch for us is that you get shapes first and hope they drive well. We wanted to start from corners a driver would recognise and then solve the geometry around them. That part is in the next post.
