# 09. Security

**Goal:** a modified client cannot move faster, crash others at will or take down the server cheaply.

| Threat | Defence |
|---|---|
| speed or teleport cheats | client sends inputs only; the server simulates |
| faster clock | the server consumes one input per tick per player; extras are dropped |
| out-of-range input | clamped on decode; nitro only if charges exist |
| malformed or huge packets | strict lengths, caps, 10 strikes and disconnect; fuzz test |
| guessing room codes | 30^4 random part per shard plus 10 failed joins a minute |
| room spam, held race places | per-address limits (05) |
| message floods | a budget for each connection; what is over it is not even decoded |
| silent connections | 5 s to say HELLO, 60 s to be in a room |
| stealing a seat | 64-bit random rejoin token, sent only to its owner |
| sniffing tokens or tampering | DTLS (`dtls_server_setup` / `dtls_client_setup` with a certificate) |
| malicious track data | hashes from the server, size caps, id pattern, no scripts in the files |
| path tricks | codes and ids validated by pattern before any use |
| names used to insult | character set and length limit; a word filter before public release |

**DTLS:** on for any public server, with the server's own certificate, which every built game holds and trusts alone; off in the lab, on in the rehearsal of the VPS.

**The box:** containers without root, read-only, without capabilities, with memory limits; a firewall; automatic security updates.
Each of these attacks runs in the lab beside a race that has to stay good: `net-lab/lab/lab.py attack`.

**Flooding:** a large UDP flood can still take a box
down and can use up transfer. Mitigation now: several small boxes, budget alarms. Revisit after launch
(Steam's relay hides server addresses, which is a real benefit of that path).

**Secrets:** no keys in the repository or images; certificates and SSH keys stay on the host. `net-lab/server.key` is on the Mac that deploys: with it lost or stolen, a new one and a new build of the game are needed.

**Out of scope:** accounts, bans, anti-bot. A driving bot that sends legal inputs cannot be detected by
this design.
