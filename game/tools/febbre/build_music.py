"""Five original arcade-racing songs (MP3) plus the nitro and crash sounds.
Needs numpy, scipy, soundfile, ffmpeg.  python3 tools/febbre/build_music.py (from game/)."""
import subprocess, tempfile
import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
LIFT = 3  # semitones every song sits above its written key


def t(n):
    return np.arange(n) / SR


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def flt(x, cut, kind="low", order=2):
    return signal.sosfilt(signal.butter(order, cut, kind, fs=SR, output="sos"), x, axis=0)


def saw(f, n, phase=0.0):
    return 2 * ((t(n) * f + phase) % 1.0) - 1


def adsr(n, a=0.005, d=0.1, s=0.7, r=0.05):
    e = np.ones(n) * s
    na, nd, nr = min(int(a * SR), n), int(d * SR), min(int(r * SR), n)
    e[:na] = np.linspace(0, 1, na)
    m = min(nd, n - na)
    e[na:na + m] = np.linspace(1, s, m)
    e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def kick():
    n = int(0.32 * SR)
    f = 48 + 120 * np.exp(-t(n) / 0.035)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t(n) / 0.14))


def hat(rng, length=0.05):
    n = int(length * SR * 3)
    return flt(rng.uniform(-1, 1, n), 7000, "high") * np.exp(-t(n) / length)


def bass(note, n):
    f = hz(note)
    x = saw(f, n) + 0.6 * np.sign(np.sin(2 * np.pi * f / 2 * t(n)))
    cut = flt(x, 1500) * np.exp(-t(n) / 0.09) + flt(x, 420)
    return np.tanh(1.4 * cut) * adsr(n, 0.003, 0.08, 0.6, 0.02)


def growl(note, n):
    """The voice of the bass-line breaks: round underneath, with enough bite to be heard on small speakers."""
    f = hz(note)
    x = saw(f, n) + saw(f * 1.004, n, 0.37) + 0.8 * np.sign(np.sin(np.pi * f * t(n)))
    x = flt(x, 2600) * np.exp(-t(n) / 0.07) + flt(x, 700)
    return np.tanh(1.1 * x) * adsr(n, 0.003, 0.06, 0.85, 0.012)


# The bass-line breaks: two bars each, one entry per sixteenth, in scale steps above the chord (7 = octave)
RIFFS = {"solo": ([0, 0, 7, 0, 0, 4, 7, 0, 0, 0, 7, 0, 6, 4, 2, 4],
                  [0, 0, 7, 0, 0, 4, 7, 0, 9, 7, 6, 4, 2, 4, 6, 7]),
         "solo2": ([0, 7, 0, 4, 0, 7, 0, 6, 0, 7, 0, 4, 2, 4, 6, 4],
                   [0, 7, 0, 4, 0, 7, 0, 6, 7, 9, 7, 6, 4, 6, 4, 2])}


def pad(notes, n):
    out = np.zeros((n, 2))
    for note in notes:
        for k, det in enumerate((-0.11, -0.04, 0.05, 0.12)):
            out[:, k % 2] += saw(hz(note + det), n, k * 0.23)
    return flt(out, 2600) * adsr(n, 0.06, 0.3, 0.75, 0.15)[:, None] / 6


def arp(note, n):
    f = hz(note)
    x = np.where((t(n) * f) % 1.0 < 0.3, 1.0, -1.0)
    return flt(x, 4200) * np.exp(-t(n) / 0.07) * adsr(n, 0.002, 0.02, 1.0, 0.01)


def lead(note, n, bright=1.0):
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * t(n)) * np.clip((t(n) - 0.12) * 6, 0, 1)
    ph = np.cumsum(hz(note) * vib) / SR
    x = (2 * (ph % 1) - 1) + (2 * ((ph * 1.006 + 0.3) % 1) - 1) + 0.5 * np.sign(np.sin(np.pi * ph))
    return np.tanh(0.9 * flt(x, 3400 * bright)) * adsr(n, 0.008, 0.12, 0.75, 0.06)


def add(buf, x, at, gain=1.0, pan=0.0):
    i = int(at)
    if i >= len(buf):
        return
    if x.ndim == 1:
        x = np.column_stack([x * min(1, 1 - pan), x * min(1, 1 + pan)])
    m = min(len(x), len(buf) - i)
    buf[i:i + m] += x[:m] * gain


MINOR = [0, 2, 3, 5, 7, 8, 10]
MAJOR = [0, 2, 4, 5, 7, 9, 11]

# name, bpm, root midi, scale, verse progression, chorus progression (scale degrees), seed, style
SONGS = [
    ("turbo_sunrise", 140, 57, MINOR, [0, 5, 2, 6], [5, 6, 0, 0], 3, "drive"),
    ("redline_run", 156, 52, MINOR, [0, 0, 5, 6], [3, 4, 0, 6], 11, "rock"),
    ("midnight_highway", 124, 54, MINOR, [0, 2, 6, 3], [5, 4, 0, 4], 23, "synth"),
    ("final_lap", 162, 55, MAJOR, [0, 3, 4, 3], [5, 3, 0, 4], 47, "drive"),
    ("nitro_nights", 132, 53, MINOR, [0, 3, 5, 4], [2, 6, 0, 5], 59, "synth"),
    # title and results screens (same kit, so no other drums creep in)
    ("menu", 118, 55, MINOR, [0, 5, 3, 4], [5, 6, 0, 0], 71, "synth"),
    ("results", 128, 57, MAJOR, [0, 4, 5, 3], [3, 4, 0, 0], 83, "synth"),
]
MENUS = ("menu", "results")


def degree(root, scale, d):
    return root + 12 * (d // 7) + scale[d % 7]


def motif(rng, style):
    """Two bars of (sixteenth, length, scale step above the chord root): the hook."""
    rhythms = [[0, 3, 6, 8, 12, 14, 16, 19, 22, 24], [0, 4, 6, 10, 12, 16, 20, 22, 26, 28],
               [0, 2, 4, 8, 11, 14, 16, 18, 20, 24, 28], [0, 6, 8, 12, 16, 22, 24, 26, 28, 30]]
    on = rhythms[rng.integers(0, len(rhythms))]
    out, step = [], int(rng.choice([0, 2, 4]))
    for k, s in enumerate(on):
        end = on[k + 1] if k + 1 < len(on) else 32
        if s % 8 == 0:
            step = int(rng.choice([0, 2, 4, 7], p=[0.3, 0.3, 0.25, 0.15]))
        else:
            step = int(np.clip(step + rng.choice([-2, -1, 1, 2]), -2, 9))
        out.append((s, end - s, step))
    return out


def mixdown(drums, music, leadbus, six, bar):
    """Sidechain pump, tempo delay on the lead, and the master."""
    total = len(drums)
    env = np.ones(total)
    duck = 1 - 0.45 * np.exp(-t(int(six * 4)) / 0.09)
    for i in range(int(bar * 2), total - len(duck), int(six * 4)):
        env[i:i + len(duck)] = duck
    delay = int(six * 3)
    echo = np.zeros_like(leadbus)
    echo[delay:, 0] += leadbus[:-delay, 1] * 0.35
    echo[delay * 2:, 1] += leadbus[:-delay * 2, 0] * 0.22
    mix = drums * 0.9 + music * env[:, None] + leadbus + echo
    return np.tanh(mix / (np.percentile(np.abs(mix), 99.5) + 1e-9) * 1.1) * 0.82


def song(name, bpm, root, scale, verse, chorus, seed, style):
    rng = np.random.default_rng(seed)
    root += LIFT
    six = SR * 60 / bpm / 4
    bar = six * 16
    form = [("intro", 4), ("verse", 8), ("chorus", 8), ("verse", 8), ("chorus", 8), ("solo", 8), ("chorus", 8)]
    # the second half: everything above stays as it was, these follow it
    form += [("bridge", 8), ("verse", 8), ("solo2", 8), ("chorus", 8), ("outro", 4)]
    total = int(bar * sum(f[1] for f in form))
    drums, music, leadbus = (np.zeros((total, 2)) for _ in range(3))
    k = kick()
    hooks = {"verse": motif(rng, style), "chorus": motif(rng, style), "solo": motif(rng, style)}
    # (the "solo" hook is no longer played; it is still drawn so the other hooks stay as they were)
    hooks2 = {n: m[:len(m) // 2] + motif(rng, style)[len(m) // 2:] for n, m in hooks.items()}
    # their own generator, so the hats and hooks of the first half come out unchanged
    rng2 = np.random.default_rng(seed + 100)
    for n in ("bridge",):
        hooks[n] = motif(rng2, style)
        hooks2[n] = hooks[n][:len(hooks[n]) // 2] + motif(rng2, style)[len(hooks[n]) // 2:]
    bridge = [3, 5, 6, 4] if scale == MINOR else [5, 3, 1, 4]
    pos = 0
    for part, bars in form:
        # the outro cadences and comes home, ready to loop back to the intro
        prog = {"chorus": chorus, "bridge": bridge, "outro": [3, 4, 0, 0]}.get(part, verse)
        for b in range(bars):
            at = pos * bar
            d = prog[b % 4]
            chord = [degree(root, scale, d + i) for i in (0, 2, 4)]
            low = degree(root, scale, d) - 24
            last = part == "outro" and b == bars - 1
            # drums
            for q in range(16):
                when = at + q * six
                kicks = (0, 4, 8, 12) if style in ("drive", "synth") or part in ("chorus", *RIFFS) else (0, 7, 8, 10)
                if part == "bridge" and b < 6:
                    kicks = (0, 8)  # half time, then back to full for the run into the verse
                if last:
                    kicks = (0,)
                if q in kicks and not (part == "intro" and b < 2):
                    add(drums, k, when, 0.95)
                if (q % 2 == 0 or (part == "chorus" and style != "synth")) and not (last and q):
                    add(drums, hat(rng, 0.05 if q % 4 == 2 else 0.02), when, 0.11 if q % 4 == 2 else 0.07, 0.3)
            if (b == 0 and part in ("chorus", "solo", "solo2", "bridge", "outro")) or last:
                n = int(1.6 * SR)
                add(drums, flt(rng.uniform(-1, 1, n), 6000, "high") * np.exp(-t(n) / 0.45), at, 0.14)
            if part in RIFFS:  # the break: the bass takes over, unbroken, with only the chord behind it
                for q, step in enumerate(RIFFS[part][b % 2]):
                    # on the drum bus, so the beat does not duck it
                    add(drums, growl(degree(root, scale, d + step) - 24, int(six * 1.02)), at + q * six,
                        0.5 if q % 4 == 0 else 0.44)
                add(music, pad(chord, int(bar)), at, 0.4)
                pos += 1
                continue
            # bass
            steps = {"drive": [0, 0, 12, 0] * 4, "synth": [0, 12] * 8, "rock": [0, 0, 0, 0] * 3 + [7, 7, 10, 12],
                     "gallop": [0, None, 0, 0] * 4}[style]
            every = 2 if style == "rock" else 1
            if last:  # one held chord and note to finish
                add(music, bass(low, int(bar * 0.9)), at, 0.42)
                add(music, pad(chord, int(bar)), at, 0.6)
                add(leadbus, lead(degree(root, scale, d) + 12, int(bar * 0.8), 1.0), at, 0.34)
                pos += 1
                continue
            for q in range(0, 16, every):
                if steps[q] is None or (style == "drive" and q % 2 == 1 and part == "verse"):
                    continue
                add(music, bass(low + steps[q], int(six * every * 0.92)), at + q * six, 0.42)
            # pads and arpeggio
            add(music, pad(chord, int(bar)), at, 0.55 if part != "verse" else 0.4)
            if part in ("intro", "chorus", "bridge", "outro") or style == "synth":
                shape = [0, 1, 2, 3, 2, 1, 2, 3] * 2
                for q in range(16):
                    note = (chord + [chord[0] + 12])[shape[q]] + 12
                    add(music, arp(note, int(six * 0.95)), at + q * six, 0.16, -0.6 if q % 2 else 0.6)
            else:
                for q in (2, 6, 10, 14):
                    for note in chord:
                        add(music, arp(note + 12, int(six * 1.8)), at + q * six, 0.09, 0.4)
            # melody
            tune = "chorus" if part == "outro" else part
            if tune in hooks and not (part == "verse" and b < 2):
                m = hooks[tune] if (b // 2) % 2 == 0 else hooks2[tune]
                for q, length, step in m:
                    if not (b % 2) * 16 <= q < (b % 2) * 16 + 16:
                        continue
                    note = degree(root, scale, d + step) + 12
                    add(leadbus, lead(note, int(six * length * 0.95), 1.2 if part == "chorus" else 0.8),
                        at + q % 16 * six, 0.34)
            pos += 1
    mix = mixdown(drums, music, leadbus, six, bar)
    write_mp3(f"assets/audio/music/{name}.{'ogg' if name in MENUS else 'mp3'}", mix)
    print(name, f"{total / SR:.1f}s")


def write_mp3(path, x):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, x, SR, subtype="PCM_16")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-c:a", "libmp3lame",
                        "-b:a", "192k", path] if path.endswith("mp3") else
                       ["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-c:a", "libvorbis", "-q:a", "5", path],
                       check=True)


def effects():
    rng = np.random.default_rng(5)
    # nitro: a jet lighting up - a whoosh, then roar and a spooling turbine for as long as the boost
    n = int(3.2 * SR)
    tt = t(n)
    noise = rng.uniform(-1, 1, n)
    whoosh = flt(noise, [400, 4200], "band") * np.clip(tt / 0.12, 0, 1) * np.exp(-tt / 0.3) * 3.0
    roar = flt(rng.uniform(-1, 1, n), [60, 650], "band") * 3.6 + flt(rng.uniform(-1, 1, n), [700, 2600], "band") * 0.9
    hiss = flt(rng.uniform(-1, 1, n), 4200, "high") * 0.25
    spool = 1100 + 2100 * (1 - np.exp(-tt / 0.55))
    phase = 2 * np.pi * np.cumsum(spool) / SR
    whine = np.sin(phase) * 0.20 + np.sin(phase * 1.51) * 0.09 + np.sin(phase * 2.02) * 0.05
    flutter = 1 + 0.18 * flt(rng.uniform(-1, 1, n), 18) * 6
    env = np.clip(tt / 0.25, 0, 1) * np.clip((3.2 - tt) / 0.55, 0, 1)
    boom = np.sin(2 * np.pi * np.cumsum(45 + 80 * np.exp(-tt / 0.08)) / SR) * np.exp(-tt / 0.22)
    x = whoosh + boom * 0.9 + ((roar * flutter + hiss) * 0.55 + whine * np.clip(tt / 0.5, 0, 1)) * env
    sf.write("assets/audio/fx/nitro.wav", np.tanh(x * 0.9) * 0.92, SR, subtype="PCM_16")
    # a car hitting a car: a deep body thud, sheet metal crumpling (a rapid run of dry cracks, each
    # ringing a few inharmonic panel modes), a scrape, glass breaking and the bits landing
    for name, dur, heavy in (("crash", 1.9, True), ("hit", 0.85, False)):
        n = int(dur * SR)
        tt = t(n)
        x = np.zeros(n)
        x += np.sin(2 * np.pi * np.cumsum(38 + 75 * np.exp(-tt / 0.045)) / SR) * np.exp(-tt / (0.16 if heavy else 0.09)) * 1.5
        x += flt(rng.uniform(-1, 1, n), [80, 900], "band") * np.exp(-tt / (0.12 if heavy else 0.06)) * 3.2
        x += flt(rng.uniform(-1, 1, n), [900, 5200], "band") * np.exp(-tt / 0.028) * 2.6
        for m in range(46 if heavy else 14):
            start = int((rng.uniform(0, 1) ** 2) * (0.5 if heavy else 0.16) * SR)
            ln = min(n - start, int(0.22 * SR))
            amp = rng.uniform(0.25, 1.0) * np.exp(-start / SR / 0.22)
            crack = flt(rng.uniform(-1, 1, ln), [300, rng.uniform(1800, 6500)], "band") * np.exp(-t(ln) / rng.uniform(0.004, 0.016))
            modes = sum(np.sin(2 * np.pi * rng.uniform(180, 1500) * t(ln) + rng.uniform(0, 6)) for _ in range(4))
            x[start:start + ln] += (crack * 2.2 + modes * np.exp(-t(ln) / rng.uniform(0.015, 0.06)) * 0.12) * amp
        scrape = flt(rng.uniform(-1, 1, n), [1400, 4200], "band") * np.abs(flt(rng.uniform(-1, 1, n), 45)) * 9
        x += scrape * np.clip(tt / 0.05, 0, 1) * np.exp(-tt / (0.3 if heavy else 0.1)) * (0.9 if heavy else 0.5)
        if heavy:
            for m in range(70):
                start = int((0.03 + rng.uniform(0, 1) ** 2 * 0.9) * SR)
                ln = min(n - start, int(0.09 * SR))
                ping = np.sin(2 * np.pi * rng.uniform(3200, 9500) * t(ln)) * np.exp(-t(ln) / rng.uniform(0.006, 0.025))
                x[start:start + ln] += ping * 0.45 * np.exp(-start / SR / 0.4)
            x += flt(rng.uniform(-1, 1, n), 5200, "high") * np.exp(-tt / 0.07) * 1.3
        x *= np.clip((dur - tt) / 0.15, 0, 1)
        x = np.tanh(x * 0.9)
        sf.write(f"assets/audio/fx/{name}.wav", x / np.max(np.abs(x)) * 0.96, SR, subtype="PCM_16")


def brass(note, n):
    f = hz(note)
    vib = 1 + 0.007 * np.sin(2 * np.pi * 5.8 * t(n)) * np.clip((t(n) - 0.18) * 5, 0, 1)
    ph = np.cumsum(f * vib) / SR
    x = (2 * (ph % 1) - 1) + (2 * ((ph * 1.004 + 0.4) % 1) - 1) + 0.6 * np.sign(np.sin(2 * np.pi * ph))
    return np.tanh(flt(x, 2800) + 0.5 * flt(x, 6000) * np.exp(-t(n) / 0.12)) * adsr(n, 0.018, 0.2, 0.8, 0.09)


def victory():
    """An original 16-bit winner's fanfare: rising brass call over arpeggios, landing on a held chord."""
    six = SR * 60 / 144 / 4
    total = int(six * 64 + SR * 0.9)
    buf, tune = np.zeros((total, 2)), np.zeros((total, 2))
    d = 62  # D major
    # (sixteenth, length, semitones above d)
    melody = [(0, 2, 7), (2, 2, 12), (4, 4, 16), (8, 2, 14), (10, 2, 12), (12, 4, 19),
              (16, 6, 17), (22, 2, 16), (24, 2, 14), (26, 2, 16), (28, 4, 17),
              (32, 4, 21), (36, 2, 19), (38, 2, 17), (40, 4, 16), (44, 4, 14),
              (48, 2, 19), (50, 2, 21), (52, 12, 24)]
    chords = [(0, (0, 4, 7)), (16, (5, 9, 12)), (32, (5, 9, 14)), (40, (7, 11, 14)), (48, (0, 4, 7))]
    for q, length, step in melody:
        n = int(six * length * 0.96) + (int(SR * 0.4) if q == 52 else 0)
        add(tune, brass(d + step, n), q * six, 0.32)
        add(tune, brass(d + step - 12, n), q * six, 0.14, -0.3)
    k = kick()
    for i, (start, notes) in enumerate(chords):
        end = chords[i + 1][0] if i + 1 < len(chords) else 64
        add(buf, pad([d + x for x in notes], int((end - start) * six)), start * six, 0.6)
        run = [notes[0], notes[1], notes[2], notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 12, notes[0] + 12]
        for q in range(start, end):
            add(buf, arp(d + 12 + run[(q - start) % 8], int(six * 0.95)), q * six, 0.2, -0.6 if q % 2 else 0.6)
            if q % 4 == 0:
                add(buf, k, q * six, 0.7)
                add(buf, bass(d - 24 + notes[0], int(six * 3.6)), q * six, 0.4)
    # a last fast arpeggio up into the sky
    for i, step in enumerate((0, 4, 7, 12, 16, 19, 24, 28, 31, 36)):
        add(tune, arp(d + 12 + step, int(six * 1.6)), (54 + i * 0.75) * six, 0.22, (i - 5) / 6)
    delay = int(six * 3)
    tune[delay:] += tune[:-delay, ::-1] * 0.25
    mix = buf + tune
    mix = np.tanh(mix / (np.percentile(np.abs(mix), 99.5) + 1e-9) * 1.1) * 0.88
    fade = int(SR * 0.5)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sf.write("assets/audio/stingers/finish.wav", mix, SR, subtype="PCM_16")
    print("finish", f"{total / SR:.1f}s")


if __name__ == "__main__":
    import apex_fever
    import neon_horizon
    import rising_speed
    effects()
    victory()
    for entry in SONGS:
        song(*entry)
    rising_speed.build()
    apex_fever.build()
    neon_horizon.build()
