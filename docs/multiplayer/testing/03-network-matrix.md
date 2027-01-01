# Network matrix

One room and one race for each case. The table is the intent; the exact values are in `net-lab/lab/lab.py`.

| Case | RTT ms | Jitter | Loss | Players | Smoke |
|---|---|---|---|---|---|
| clean | 0 | 0 | 0 | 2 | yes |
| lan | 30 | 2 | 0 | 8 | |
| typical | 80 | 10 | 1 % | 8 | yes |
| typical-full | 80 | 10 | 1 % | 16 | |
| far | 150 | 30 | 3 % | 8 | yes |
| bad | 250 | 30 | 5 % | 8 | |
| burst | 80 | 10 | 5 % correlated 50 % | 8 | |
| reorder | 80 | 30 | reorder 10 %, duplicate 1 % | 8 | |
| mixed | 30 / 100 / 220 | 10 | 1 % | 16 | |
| asymmetric | 40 up, 160 down | 10 | 1 % | 2 | |
| pile-up | 100 | 10 | 1 % | 16 ramming | |
| two-and-bots | 80 | 10 | 1 % | 2, and 14 bots | |
| over-limit | 400 | 60 | 10 % | 4 | |

## Event cases
| Case | Expect |
|---|---|
| join during a race | spectates, races next |
| client killed, back in 10 s | same car, laps kept |
| client back after 40 s | spectator |
| host leaves | new host, race continues |
| network cut 2 s | recovers without disconnect |
| server killed, or hung | players come back to a new server and read "The room is gone" |
| drain | the race ends properly, then "The server is being updated" |
| a PC that stops for 15 s | keeps its seat |
| wrong version | clean refusal |

Every case also asserts no script errors in any log and the same final state on all clients.
