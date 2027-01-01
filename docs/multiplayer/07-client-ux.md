# 07. Game screens

**Goal:** online feels like the rest of the game: a full screen for each decision, for friends with a code. Everything works
with a pad only, with the keyboard only and with the mouse only.

## Flow

```
Online ── first time: YOUR NAME
  ├─ CREATE ROOM ─► SINGLE RACE or CHAMPIONSHIP ─► TRACK ─► CAR ─► WAITING ROOM ─► race ─► RESULTS ─┐
  │                                                                    ▲                            │
  │                                                                    └── WHAT NEXT? (host) ◄──────┘
  └─ JOIN ROOM ─► six digits ─► CAR ─► WAITING ROOM
```

`ui/screens/online_screen.gd` shows one step at a time and carries out what it asks for. The steps are in
`ui/screens/online/`, each built on `step.gd`. None of them talks to the network: they read `net/online_session.gd`.

| Step | File | What it does |
|---|---|---|
| Home | `home.gd` | create or join, and the name |
| Code | `join.gd` | six boxes and a number pad; keys and paste too; joins at the sixth digit |
| Race type | `race_type.gd` | one race, or five with points |
| Track | `track_pick.gd` | the server's tracks as cards, the one in focus large; or a surprise |
| Championship | `cup_pick.gd` | the five tracks dealt; deal again |
| Car | `garage_panel.gd` | the game's own garage |
| Waiting room | `lobby.gd` | the code and Copy code, a card for each seat (`widgets/seat_card.gd`), the next race, the points |
| Room options | `options.gd` | bots: off, easy, normal, hard |
| Waiting | `waiting.gd` | over the finished race: who is still out, who stands still, and End race for the host |
| Results | `ui/screens/results_screen.gd` | the card of the offline game, and in a championship its table; the host goes on when they like |
| Podium | `widgets/podium.gd` | after the fifth race |
| What next? | `next.gd` | the host, in the same room: next race, rematch, choose track, or a championship |
| Update | `update.gd` | the server plays a newer version: one button brings it |

## Rules

- One decision and one red button a screen. Back goes one step back.
- The room is open from the moment it is created; its code is on every step, so friends can join meanwhile.
- The host never has to wait for "ready": it only tells who is.
- The focus survives an update from the server. A guest who comes in does not move it.
- Nothing is lost by accident: leaving friends, or ending a championship that has begun, asks first.
- A failure says what happened, next to where it happened.

## Join page and command line

`https://play.febbrefarina.com/j/482915` shows the code in large letters. The game accepts `--join 482915`.

## Tests

`tests/online_steps.gd` walks through every step in the real game with a pad's buttons, or with `--keyboard` the keys;
`--shots DIR` saves a picture of each.
