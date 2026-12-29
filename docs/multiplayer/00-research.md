# 00. Research

**Goal:** record what the design relies on, and how sure we are. Checked 2026-12-24.

## Netcode

The approach for fast games where players touch each other:

- **Server authority with client prediction and reconciliation.** The client applies its own input at
  once, the server is the truth, and the client replays unconfirmed inputs over each correction.
- **Remote objects** are either shown in the past (interpolation) or predicted forward (extrapolation).
  Shooters interpolate and rewind for hits. Racing games with contact predict forward, because a car
  shown 100 ms in the past is 6 m behind at 60 m/s, so contact would look wrong on every screen.
- **Rewinding other cars for collisions** is not used: in a two-car crash it favours one driver and throws
  the other from nowhere. Both sides predicting the same future is fairer.

Why this game suits prediction: a car is a distance along the road plus a sideways offset, so
extrapolating it keeps it on the road through bends for free, and a step is cheap arithmetic.

## Transport

| Option | Verdict |
|---|---|
| ENet over UDP (built into Godot) | **chosen**: unreliable and reliable channels, DTLS, no dependency |
| Raw `PacketPeerUDP` with our own reliability | more work, no real gain |
| WebSocket / TCP | rejected: one lost packet delays everything behind it |
| Godot high-level `MultiplayerAPI` RPCs | rejected for race data: we need exact byte layouts and tick control |
| Steam Datagram Relay | later, behind our transport interface (10) |

API confirmed by listing the classes of the project's engine (Godot 4.7.2): `ENetConnection.create_host_bound`,
`create_host`, `connect_to_host`, `service`, `dtls_server_setup`, `dtls_client_setup`, `compress`;
`ENetPacketPeer.send` with `FLAG_RELIABLE` / `FLAG_UNSEQUENCED`, `throttle_configure`, `get_statistic`.

**ENet pitfall:** it throttles (silently drops) unreliable packets when ping varies. Every peer calls
`throttle_configure(5000, 32, 0)` so the throttle never closes; the loss tests must confirm it.

## Hosting

**Cloudflare:** a public beta (dated 2026-12-16, seen on mirrors, not the official page) lets a Worker
receive UDP through Spectrum. A Worker cannot run Godot and cannot send UDP onward to another server;
Containers take no end-user UDP
([architecture](https://developers.cloudflare.com/containers/platform-details/architecture/),
[changelog mirror](https://cloudchangelog.com/cloudflare/2026-12-16-inbound-udp)). Not used.

**AWS Lightsail** ([official pricing](https://aws.amazon.com/lightsail/pricing/), confirmed):

| $/month | RAM | vCPU | transfer, São Paulo (half) |
|---|---|---|---|
| 5 | 0.5 GB | 2 | 0.5 TB |
| 7 | 1 GB | 2 | 1 TB |
| 12 | 2 GB | 2 | 1.5 TB |
| 24 | 4 GB | 2 | 2 TB |
| 44 | 8 GB | 2 | 2.5 TB |

Inbound and outbound both count against the allowance; only outbound above it is charged.
**Not confirmed:** the per-GB overage rate in São Paulo (the page's example is $0.09 for Ohio), and
whether the bundle price is identical there (no different price is listed). These vCPUs are burstable,
so sustained load must be measured on a real box.

**CloudFront** ([pay-as-you-go](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/), confirmed):
1 TB out and 10 million requests free every month.

Alternatives noted and not chosen: EC2 and GameLift Servers (São Paulo prices not verified, more setup),
Hetzner (no South American region), Edgegap (per use; third-party figures).

## Steam

Steam Datagram Relay costs nothing beyond the Steam Direct fee and needs a Steamworks account
([docs](https://partner.steamgames.com/doc/features/multiplayer/steamdatagramrelay)). GodotSteam offers a
`SteamMultiplayerPeer`; reports on server builds conflict
([tutorial](https://godotsteam.com/tutorials/multiplayer_peer/),
[Edgegap test](https://edgegap.com/blog/steam-relay-sdr)). Settle this when the Steam work starts.
