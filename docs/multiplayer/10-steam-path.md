# 10. The way to Steam

**Goal:** know what stands between this work and a release, so nothing designed now blocks it.

## Kept open by this design
- `Transport` interface (`connect`, `send(channel, bytes, reliable)`, `poll`, `close`): ENet today,
  Steam sockets later, with the same messages.
- `HELLO` carries a name; a Steam ticket field is added under a new protocol number.
- Room codes map onto Steam lobby data; `steam://run/<appid>//+join CODE` replaces the URL scheme.

## Steam work (not in this round)
1. Steamworks account and app (Steam Direct fee, currently 100 USD).
2. GodotSteam; choose between keeping our ENet servers (simplest) and Datagram Relay to hide server
   addresses. Verify dedicated-server support for the exact versions first (see 00).
3. Lobby invites and friends list, achievements as wanted.
4. Windows export and controller support checks.

## What blocks a release today

| Blocker | Why | Who decides |
|---|---|---|
| Car names and shapes | the makes and models are made up, but close to real ones, and the shapes follow real cars: trademark and design rights may still apply | owner: a lawyer's check, reshape if needed |
| Algo Tracks in single player need system Python and numpy | a Windows build has neither | bundle a runtime, port the generator, or ship a pool |
| The game is built and tuned for Batocera | other hardware, resolutions, keyboard | porting pass |
| Base project is MIT (Summer Engine) | allowed commercially; keep the notice | none |
| Music from the owner's and others' tunes | confirm rights to everything shipped | owner |
