"""Six selectable engines (4 cyl, 5 cyl, V6, inline 6, V8, V10), levelled to one loudness, built on tools/audio/synth_engine.py.
Needs numpy, scipy, soundfile, pyloudnorm.  python3 tools/febbre/build_engines.py (from game/)."""
import dataclasses, pathlib, shutil, sys
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "audio"))
import audiolib as al
import synth_engine as se

ROOT = al.ASSETS / "engine"
base = se.NA4
V = dataclasses.replace
ENGINES = {
    # raspy twin-cam four
    "i4": V(base, key="i4"),
    # the off-beat warble of a turbo five
    "i5": V(base, key="i5", cylinders=5, idle_rpm=900.0,
            cyl_amp=(1.12, 0.82, 1.05, 0.88, 1.0), cyl_timing=(0.0, 0.03, -0.025, 0.018, -0.012),
            body_hp_hz=36.0, muffler_lp=(4600.0, 3400.0),
            body_eq=((110.0, 1.1, 4.0, 1.5), (300.0, 1.4, 3.5, 1.0), (680.0, 1.6, 3.0, 1.5),
                     (1500.0, 1.5, 0.0, -1.0), (3000.0, 2.0, 1.0, 1.0))),
    # V6: two banks, a little uneven, hard and nasal
    "v6": V(base, key="v6", cylinders=6, idle_rpm=850.0,
            cyl_amp=(1.14, 0.80, 1.10, 0.84, 1.06, 0.82), cyl_timing=(0.0, 0.05, -0.01, 0.04, 0.0, 0.05),
            body_hp_hz=34.0, muffler_lp=(4400.0, 3200.0), tailpipe=(0.0088, 0.42, 1900.0),
            body_eq=((105.0, 1.1, 4.0, 1.5), (260.0, 1.4, 4.0, 1.0), (900.0, 1.6, 2.0, 1.0),
                     (1700.0, 1.5, 0.0, 0.0), (3000.0, 2.0, 0.5, 1.0)),
            howl_on=(0.08, 0.38, 1.3)),
    # inline six: silky, every cylinder alike
    "i6": V(base, key="i6", cylinders=6, idle_rpm=800.0,
            cyl_amp=(1.0, 0.99, 1.01, 0.99, 1.01, 1.0), cyl_timing=(0.0, 0.003, -0.003, 0.002, -0.002, 0.0),
            body_hp_hz=36.0, muffler_lp=(5200.0, 3600.0),
            body_eq=((120.0, 1.1, 3.0, 1.0), (380.0, 1.4, 2.5, 0.5), (850.0, 1.6, 2.5, 1.5),
                     (2000.0, 1.5, 2.5, 1.0), (3400.0, 2.0, 2.0, 1.5)),
            howl_on=(0.14, 0.60, 1.2), howl_rough=0.2),
    # cross-plane V8: lopsided banks give the burble
    "v8": V(base, key="v8", cylinders=8, idle_rpm=750.0,
            cyl_amp=(1.25, 0.55, 1.15, 1.10, 0.60, 0.65, 1.20, 0.58),
            cyl_timing=(0.0, 0.07, -0.03, 0.02, 0.08, -0.04, 0.01, 0.06),
            pulse_rise_s=0.0002, pulse_decay=(0.0006, 0.16), body_hp_hz=24.0,
            tailpipe=(0.0125, 0.50, 1300.0), midpipe=(0.0056, 0.30, 2000.0), muffler_lp=(3000.0, 2200.0),
            body_eq=((70.0, 1.0, 7.0, 4.0), (150.0, 1.2, 5.0, 2.0), (420.0, 1.6, 2.0, 1.0),
                     (1300.0, 1.2, -4.0, -4.0), (2600.0, 2.0, -1.0, 0.0)),
            rasp_band=(350.0, 3500.0), rasp_peak=(1400.0, 1.4, 4.0),
            mix_on=(1.0, 0.13, 0.16, 0.06, 0.10, 0.025, 0.006, 0.55),
            mix_idle=(1.0, 0.10, 0.04, 0.03, 0.006, 0.70),
            howl_on=(0.03, 0.16, 1.4), howl_idle=0.0, howl_off=0.02),
    # V10: two fives, hard even firing and a high shriek
    "v10": V(base, key="v10", cylinders=10, idle_rpm=950.0,
             cyl_amp=(1.08, 0.90, 1.05, 0.93, 1.06, 0.91, 1.07, 0.92, 1.04, 0.94),
             cyl_timing=(0.0, 0.03, -0.01, 0.025, 0.0, 0.03, -0.01, 0.025, 0.0, 0.03),
             pulse_rise_s=0.0001, pulse_decay=(0.0003, 0.09), body_hp_hz=40.0,
             tailpipe=(0.0068, 0.40, 2600.0), midpipe=(0.0033, 0.24, 3600.0), muffler_lp=(6000.0, 4200.0),
             body_eq=((120.0, 1.1, 3.0, 1.0), (420.0, 1.4, 3.0, 1.0), (1100.0, 1.6, 3.0, 1.5),
                      (2300.0, 1.5, 3.0, 1.5), (3800.0, 2.0, 2.0, 1.5)),
             howl_on=(0.16, 0.66, 1.2), howl_rough=0.25),
}


def level():
    """Gives every engine the same K-weighted loudness, loop for loop, so none is quieter."""
    meter = pyln.Meter(se.SR)
    names = sorted(f.name for f in (ROOT / "i5").glob("engine_*.wav"))
    for name in names:
        clips = {k: sf.read(ROOT / k / name) for k in ENGINES}
        loud = {k: meter.integrated_loudness(c[0]) for k, c in clips.items()}
        target = max(np.median(list(loud.values())), loud["i5"])
        for k, (x, sr) in clips.items():
            y = x * 10 ** ((target - loud[k]) / 20.0)
            for _ in range(3):  # soft-limit the peaks, then make the level back up
                if np.abs(y).max() <= 0.97:
                    break
                y = np.tanh(y / 0.97) * 0.97
                y *= 10 ** ((target - meter.integrated_loudness(y)) / 20.0)
            sf.write(ROOT / k / name, np.clip(y, -0.99, 0.99), sr, subtype="PCM_16")
    for k in ENGINES:
        on = [meter.integrated_loudness(sf.read(f)[0]) for f in sorted((ROOT / k).glob("engine_on_*.wav"))]
        print(f"LOUD {k}: {np.mean(on):.1f} LUFS")


for key, p in ENGINES.items():
    p = V(p, out=ROOT / key)
    manifest = se.build_loops(p, 500, 499)
    al.save_manifest(p.out / "engine_loops.json", manifest)
    for f in list(ROOT.glob("backfire_*.wav")) + list(ROOT.glob("shift_*.wav")):
        shutil.copy(f, p.out / f.name)
level()
