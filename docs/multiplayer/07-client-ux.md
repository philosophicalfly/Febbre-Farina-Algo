# 07. Game screens

> The design as it was planned. In the game one file, `ui/screens/online_screen.gd`, holds the menu, lobby, results and
> leave prompt; the lobby has COPY CODE, live pings and a download percentage, and a link that breaks reconnects by itself.

**Goal:** everything works with a pad, in the game's existing look (`ui_theme.gd`, `ink_button.gd`,
`hub_item.gd`), with no soft or cute touches.

## Flow

```
Title ─ ONLINE ─┬─ CREATE ROOM ─ max players, bot fill, car, colour ─ LOBBY
                └─ JOIN ─ type the code ─ car, colour ─ LOBBY
LOBBY: big code and link · roster with ping · START (host) · LEAVE
  └─ START ─ loading (download bar) ─ grid ─ countdown ─ race ─ results ─ LOBBY
```

| Screen | File | Notes |
|---|---|---|
| Online menu | `ui/screens/online_screen.gd` | name (first visit), region (auto by ping), create or join |
| Code entry | same, grid like `widgets/name_entry.gd` | only the 30 code characters; also accepts keyboard and paste |
| Lobby | `ui/screens/lobby_screen.gd` | code at 96 px; "copy link"; host-only controls greyed for guests |
| Car pick | reuse the existing car screen | as split-screen does |
| HUD | `hud.gd` | ping and a warning icon, top corner; name tags reuse `_name_tag` |
| Results | `results_screen.gd` | rows from `RESULTS`; "next race" countdown instead of Restart |
| Pause | `pause_menu.gd` | online: "race goes on", resume or leave; no restart |

`title_screen.gd` gets an ONLINE hub item. `Game` gets `MODE_ONLINE` and `request_online(...)`;
`main.gd` gets `_start_online_race(grid)`, built from the pieces of `_spawn_car` and `_spawn_race`
(cars from the roster, each with an `ArcadeDriver` in "remote" mode that only displays `RaceSim` state).

## Join links

`https://join.example.com/j/CODE`: a static page that shows the code in large letters, offers
`febbrefarina://join/CODE`, and later the Steam link. The game accepts `--join CODE` on the command line.
On Batocera there is no URL handler, so there the code is typed.

## Messages shown to players

| Cause | Text |
|---|---|
| version mismatch | "Update the game to play online" |
| bad code | "No room with that code" |
| room full | "That room is full" |
| server unreachable | "Cannot reach the server" with Retry |
| host start with one player | "Waiting for one more driver" |
| track download failed | "Could not load the track. Watching this race" |

## Names
1 to 16 characters from the name-entry set plus spaces; the server strips anything else. Steam names
replace this later. No free-text chat in this round.

**Done when:** testing/05 steps 1 to 6 work with a pad only. **Risk:** `main.gd` and `title_screen.gd`
are under active change by another session; merge first.
