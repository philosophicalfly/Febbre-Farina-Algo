"""The V12 and V16 engine loops: every cylinder's exhaust pulse through pipes, silencer and body, as loud as the V10.
Needs numpy, soundfile, pyloudnorm.  python3 tools/febbre/build_big_engines.py (from game/)."""
import json, pathlib, shutil
import numpy as np
import pyloudnorm
import soundfile as sf

ROOT = pathlib.Path("assets/audio/engine")
LIKE = ROOT / "v10"  # its loops give the loudness, its clicks and backfires are shared
SR = 44100
SECONDS = 2.2
RPMS = (1000, 1750, 2500, 3500, 4500, 5500, 6500, 7500)  # CarAudio.ON_RPMS

ENGINES = {
    # two perfectly even sixes: a smooth hum that opens into a clean howl
    "v12": dict(idle=900.0, banks=(1.0, 0.86), uneven=0.08, late=0.030, decay=(0.00012, 0.07), pipe=(0.0076, 0.42), silencer=7500.0,
                body=((105.0, 0.9, 5.0), (340.0, 1.2, 4.0), (900.0, 1.4, 3.0), (2100.0, 1.2, 7.0), (3600.0, 1.6, 5.0)), howl=0.5, noise=0.16),
    # two flat eights side by side: dense and low, each bank with a beat of its own
    "v16": dict(idle=850.0, banks=(1.0, 0.66), uneven=0.16, late=0.050, decay=(0.00018, 0.10), pipe=(0.0104, 0.48), silencer=5200.0,
                body=((72.0, 0.9, 7.0), (190.0, 1.1, 5.0), (560.0, 1.4, 4.0), (1500.0, 1.2, 6.0), (3000.0, 1.6, 4.0)), howl=0.35, noise=0.16),
}


def peak(f, hz, q, db):
    """A resonance: `db` louder at `hz`, the width of an analogue bell of quality `q`."""
    return 1.0 + (10 ** (db / 20.0) - 1.0) / (1.0 + (q * (f / hz - hz / np.maximum(f, 1e-6))) ** 2)


def loop(e, cylinders, rpm, load, rng):
    """One loop of whole engine cycles. All filters work on its spectrum, so the end runs into the start."""
    cycles = round(SECONDS * rpm / 120.0)
    n = round(cycles * 120.0 / rpm * SR)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    cycle_s = n / SR / cycles
    order = np.arange(cylinders)
    own = np.random.default_rng(cylinders)  # the same cylinders at every speed
    strength = np.array(e["banks"])[order % 2] * (1.0 + e["uneven"] * own.uniform(-1.0, 1.0, cylinders))
    late = e["late"] * own.uniform(-1.0, 1.0, cylinders)
    rough = 0.10 if load > 0.5 else 0.16
    fired = np.zeros(len(f), complex)
    beat = np.zeros(n)
    for c in range(cycles):
        at = (c + (order + late) / cylinders) * cycle_s
        force = strength * (1.0 + rough * rng.normal(size=cylinders))
        fired += np.exp(-2j * np.pi * np.outer(f, at)) @ force
        np.add.at(beat, (at * SR).astype(int) % n, force)
    w = 2j * np.pi * f
    fixed, of_cycle = e["decay"]
    pulse = 1.0 / (1.0 + w * 0.00012) / (1.0 + w * (fixed + of_cycle * cycle_s / cylinders))
    delay, back = e["pipe"]
    pipe = 1.0 / (1.0 + back * np.exp(-w * delay) / (1.0 + w / (2 * np.pi * 1900.0)))
    firing = cylinders * rpm / 120.0
    intake = sum(peak(f, firing * k, 5.0, 20.0 * np.log10(1.0 + e["howl"] * load * rpm / 7500.0 * part)) - 1.0 for k, part in ((0.5, 1.5), (1.0, 0.8), (2.0, 1.5), (3.0, 1.2)))
    silencer = 1.0 / (1.0 + (f / (e["silencer"] * (0.65 + 0.35 * load))) ** 2)
    body = np.prod([peak(f, *b) for b in e["body"]], axis=0)
    rumble = f ** 2 / (f ** 2 + 38.0 ** 2)
    hiss = np.fft.rfft(rng.normal(size=n) * np.fft.irfft(np.fft.rfft(beat) / (1.0 + w * 0.0012), n))
    hiss *= f ** 2 / (f ** 2 + 900.0 ** 2)
    tone = np.fft.irfft(fired * pulse * pipe * (1.0 + intake) * body * silencer * rumble, n)
    air = np.fft.irfft(hiss * body * silencer, n)
    x = tone / tone.std() + e["noise"] * (1.0 if load > 0.5 else 1.5) * air / air.std()
    return np.tanh(x * (0.55 if load > 0.5 else 0.25))


def level(x, lufs):
    """As loud as `lufs`, with soft peaks."""
    meter = pyloudnorm.Meter(SR)
    for _ in range(4):
        x = x * 10 ** ((lufs - meter.integrated_loudness(x)) / 20.0)
        if np.abs(x).max() <= 0.97:
            break
        x = np.tanh(x / 0.97) * 0.97
    return np.clip(x, -0.99, 0.99)


def build(key):
    out = ROOT / key
    out.mkdir(exist_ok=True)
    e, cylinders = ENGINES[key], int(key[1:])
    rng = np.random.default_rng(500)
    about = {"idle": {}, "off": {}, "on": {}, "sample_rate": SR}

    def save(name, rpm, load):
        x = loop(e, cylinders, rpm, load, rng)
        sf.write(out / name, level(x, pyloudnorm.Meter(SR).integrated_loudness(sf.read(LIKE / name)[0])), SR, subtype="PCM_16")
        return {"file": name, "rpm": float(rpm), "samples": len(x)}

    about["idle"] = save("engine_idle.wav", e["idle"], 0.1)
    for rpm in RPMS:
        about["on"][str(rpm)] = save(f"engine_on_{rpm}.wav", rpm, 1.0)
        if rpm > RPMS[0]:
            about["off"][str(rpm)] = save(f"engine_off_{rpm}.wav", rpm, 0.15)
    (out / "engine_loops.json").write_text(json.dumps(about, indent=2) + "\n")
    for f in [*LIKE.glob("backfire_*.wav"), *LIKE.glob("shift_*.wav")]:
        shutil.copy(f, out / f.name)


for key in ENGINES:
    build(key)
