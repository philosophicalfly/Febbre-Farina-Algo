"""Synthesized driving-rock music, wind beds, menu clicks and race stingers (replaces the originals).
python3 tools/febbre/build_audio.py (from game/)."""
import json, re, subprocess, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def t(n):
    return np.arange(n) / SR


def lowpass(x, hz):
    f = np.fft.rfft(x)
    f *= 1.0 / (1.0 + (np.fft.rfftfreq(len(x), 1 / SR) / hz) ** 4)
    return np.fft.irfft(f, len(x))


def write_wav(path, x, peak=0.8):
    x = np.clip(x / max(np.abs(x).max(), 1e-9) * peak, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def ogg(path, x, peak=0.7):
    write_wav("/tmp/_coupe.wav", x, peak)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/_coupe.wav", "-ac", "2",
                    "-c:a", "libvorbis", "-q:a", "4", path], check=True)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def saw(f, n, detune=0.0):
    return 2 * ((t(n) * f * (1 + detune)) % 1.0) - 1


def env(n, a=0.005, d=0.2):
    e = np.exp(-t(n) / d)
    k = int(a * SR)
    e[:k] *= np.linspace(0, 1, k)
    e[-200:] *= np.linspace(1, 0, 200)
    return e


def kick():
    n = int(0.25 * SR)
    return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t(n) / 0.03)) / SR) * env(n, 0.002, 0.09)


def snare():
    n = int(0.22 * SR)
    return (rng.uniform(-1, 1, n) * 0.8 + np.sin(2 * np.pi * 190 * t(n)) * 0.5) * env(n, 0.001, 0.06)


def hat():
    n = int(0.06 * SR)
    x = rng.uniform(-1, 1, n)
    return np.diff(x, prepend=0) * env(n, 0.001, 0.015)


def song(bpm, root, bars, drive, lead=True):
    step = 60 / bpm / 4
    total = int(bars * 16 * step * SR)
    out = np.zeros(total)

    def put(x, beat, gain):
        i = int(beat * step * SR)
        seg = x[: max(0, total - i)]
        out[i:i + len(seg)] += seg * gain

    prog = [0, 0, -4, -2, 0, 0, 3, -2]
    k, s, h = kick(), snare(), hat()
    riff = [12, 0, 15, 12, 17, 0, 15, 10, 12, 0, 19, 17, 15, 12, 10, 0]
    for bar in range(bars):
        r = root + prog[bar % 8]
        base = bar * 16
        for q in range(0, 16, 4):
            put(k, base + q, 0.9 * drive)
        put(k, base + 10, 0.5 * drive)
        for q in (4, 12):
            put(s, base + q, 0.55 * drive)
        for q in range(0, 16, 2):
            put(h, base + q, 0.18)
        for q in range(0, 16, 2):  # driving eighth-note bass
            n = int(step * 2 * SR)
            put(lowpass(saw(midi(r - 12), n) + saw(midi(r - 24), n), 500) * env(n, 0.004, 0.18), base + q, 0.45)
        for q, ln in ((0, 3), (3, 3), (6, 4), (10, 2), (12, 4)):  # palm-muted power chords
            n = int(step * ln * SR)
            c = sum(saw(midi(r + iv), n, d) for iv in (0, 7, 12) for d in (-0.004, 0.004))
            put(lowpass(np.tanh(c * 1.6), 2600) * env(n, 0.004, 0.16 if ln < 4 else 0.3), base + q, 0.16 * drive)
        if lead and (bar // 8) % 2 == 1:
            for q in range(16):
                if riff[q]:
                    n = int(step * SR * 1.6)
                    x = np.tanh(2 * (saw(midi(r + riff[q]), n) + saw(midi(r + riff[q]), n, 0.006)))
                    put(lowpass(x, 3500) * env(n, 0.006, 0.12), base + q, 0.12)
    return np.tanh(out * 0.9)


music = json.load(open("assets/audio/music/music.json"))
for name, bpm, root, bars, drive, lead in [("menu", 110, 40, 32, 0.6, True), ("drive", 148, 40, 48, 1.0, True),
                                           ("results", 120, 43, 16, 0.8, True), ("liaison", 100, 38, 24, 0.6, False)]:
    x = song(bpm, root, bars, drive, lead)
    ogg(f"assets/audio/music/{name}.ogg", x)
    music[name] = {"bpm": float(bpm), "length": round(len(x) / SR, 3), "loop_offset": 0.0}
    p = f"assets/audio/music/{name}.ogg.import"
    s = open(p).read()
    open(p, "w").write(re.sub(r"loop_offset=[0-9.]+", "loop_offset=0", s))
json.dump(music, open("assets/audio/music/music.json", "w"), indent=2)

# wind beds (seamless: filtered noise made in the frequency domain is periodic)
for name, hz in (("thunder", 500), ("natsu", 700), ("ember", 350)):
    n = SR * 20
    x = lowpass(rng.uniform(-1, 1, n), hz) * (1 + 0.35 * np.sin(2 * np.pi * 3 * t(n) / 20))
    ogg(f"assets/audio/ambience/{name}.ogg", x, 0.25)


def tone(notes, dur, gap=None, kind="square"):
    gap = dur if gap is None else gap
    out = np.zeros(int((gap * (len(notes) - 1) + dur * 2) * SR))
    for i, m in enumerate(notes):
        n = int(dur * 2 * SR)
        x = np.sign(np.sin(2 * np.pi * midi(m) * t(n))) if kind == "square" else saw(midi(m), n)
        j = int(i * gap * SR)
        out[j:j + n] += lowpass(x, 3000)[: len(out) - j] * env(n, 0.003, dur * 0.6)[: len(out) - j]
    return out


for path, data, peak in [
    ("ui/hover", tone([76], 0.03), 0.25), ("ui/click", tone([64, 71], 0.04), 0.45),
    ("ui/back", tone([64, 57], 0.05), 0.4), ("ui/toggle", tone([69], 0.05), 0.4),
    ("ui/start", tone([52, 59, 64], 0.09, kind="saw"), 0.6),
    ("stingers/countdown", tone([69], 0.14), 0.6), ("stingers/go", tone([81], 0.4), 0.7),
    ("stingers/checkpoint", tone([76, 83], 0.08), 0.6), ("stingers/finish", tone([64, 68, 71, 76], 0.18, kind="saw"), 0.7),
    ("stingers/record", tone([71, 76, 80, 83, 88], 0.12, kind="saw"), 0.7), ("stingers/arrived", tone([64, 71], 0.2), 0.6),
    ("stingers/campaign_complete", tone([52, 59, 64, 68, 76], 0.22, kind="saw"), 0.7)]:
    write_wav(f"assets/audio/{path}.wav", data, peak)
print("audio done")
