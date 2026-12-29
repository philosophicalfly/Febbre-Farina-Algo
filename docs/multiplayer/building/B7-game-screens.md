# B7. Game screens

**Goal:** online play from the title screen with a pad. Design: [07](../07-client-ux.md).

## Steps
1. `Game.MODE_ONLINE`, `request_online`, settings `online_name`, `online_server` (override for the lab).
2. `online_screen.gd`, `lobby_screen.gd`, title hub item.
3. `main.gd` `_start_online_race`, remote-driven `ArcadeDriver`, countdown from ticks, no slow motion, no pause.
4. HUD ping and warnings; results rows; online variant of the pause menu.
5. `--join CODE` and `--server host:port` options.
6. Join web page.

## Done when
On this box: create a room on screen, a netbot joins by code, race to results and back to the lobby;
screenshots of each screen checked; frame rate within 2 fps of offline.

## Risks
The frame budget on Intel HD 620 is tight and replay comes out of it. Full-screen runs are coordinated
with anything else using the box.
