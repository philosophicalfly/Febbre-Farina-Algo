# Testing strategy

| Level | Proves | Runs | Time budget |
|---|---|---|---|
| Unit (`tests/sim`, `tests/net`) | rules, parity, codec, room states | headless, no socket | under 1 minute |
| Loopback | flows work end to end | server + netbots on the box | about 3 minutes |
| Container matrix | behaviour under ping, jitter, loss | Docker lab | smoke 5 min, full about 1 hour |
| Capacity | rooms per core, bytes | Docker lab, machine idle | 20 minutes |
| On screen | feel, effects, frame rate | the game full screen through the lag proxy | by hand |
| Real host | routes, burstable CPU | an AWS box | before launch |

Runner: `godot --headless --path game -s res://tests/run_tests.gd -- [net|sim|all]`.

Rules:
- A netcode change is accepted only with matrix numbers before and after.
- Metrics compare against the server's truth, never the client's own belief.
- Each metric is first shown to fail (prediction off, or 300 ms) before it is trusted.
- Timing runs need an otherwise idle machine and are agreed with anyone else using it.
- A run with the CPU saturated is marked invalid, not passed.
