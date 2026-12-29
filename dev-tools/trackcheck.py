import json, numpy as np
G = "/userdata/roms/ports/SakuraRally/game/assets/tracks"
for t in ("thunder", "ember", "canyon", "peak", "night"):
    m = json.load(open(f"{G}/{t}.json")); b = open(f"{G}/{t}.bin", "rb").read()
    a = np.frombuffer(b[m["track"]["offset"]:m["track"]["offset"] + m["track"]["bytes"]], np.float32).reshape(-1, 10).astype(float)
    xz = a[:, [0, 2]]; n = len(a); L = m["road"]["length"]; s = a[:, 8]
    f = np.roll(xz, -12, 0) - xz; k = xz - np.roll(xz, 12, 0)
    turn = np.abs(np.arctan2(k[:, 0]*f[:, 1]-k[:, 1]*f[:, 0], (k*f).sum(1)))
    R = 24 / np.maximum(turn, 1e-9)
    gap = 1e9
    for i in range(0, n, 4):
        far = np.abs((s - s[i] + L/2) % L - L/2) > 200
        gap = min(gap, np.linalg.norm(xz[far]-xz[i], axis=1).min())
    print(f"{t}: {L:.0f} m, min radius {R.min():.0f}, nearest other stretch {gap:.0f} m, halfwidth {a[:,5].min():.1f}-{a[:,5].max():.1f}, max slope {np.abs(np.diff(a[:,1])).max()/2*100:.1f}%, {sum(c['bytes'] for c in m['chunks'])//72} tris, {len(m['chunks'])} blocks")
