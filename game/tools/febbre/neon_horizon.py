"""Neon Horizon: a hand-written night drive in F# minor, between Midnight Highway (its bouncing octave bass
and arpeggio that never stop) and Rising Speed (its flowing tune picked around one repeated note).
python3 tools/febbre/neon_horizon.py (from game/).

Notation of rising_speed.py: "6A5" = A5 on sixteenth 6, ringing until the next note, "x" stops it.
Kick drum only: no clap or snare."""
import numpy as np
from apex_fever import crash
from build_music import RIFFS, SR, add, arp, bass, growl, hat, kick, mixdown, pad, write_mp3
from rising_speed import phrases, sing, tune

BPM = 130
LEAD = 0.31
CHORDS = {"F#m": (54, 57, 61), "A": (57, 61, 64), "Bm": (59, 62, 66), "C#m": (61, 64, 68), "D": (62, 66, 69),
          "E": (64, 68, 71)}
SCALE = (0, 2, 3, 5, 7, 8, 10)  # F# minor, for the bass break

# (chords, sharing the bar equally; notes)
INTRO = [("F#m", ""), ("A", ""), ("E", ""), ("D", "")]
# the theme: a climb picked around one low note that keeps coming back
FIGURE = [("F#m", "0C#5 2F#5 4C#5 6A5 8C#5 10G#5 12F#5 14C#5"),
          ("A", "0C#5 2E5 4C#5 6A5 8C#5 10G#5 12E5 14C#5")]
THEME = FIGURE + [("E", "0B4 2E5 4B4 6G#5 8B4 10F#5 12E5 14B4"),
                  ("D", "0A4 2D5 4A4 6F#5 8E5 10D5 12E5 14F#5")]
THEME += FIGURE + [("E", "0G#5 3F#5 6E5 8F#5 9G#5 10F#5 11E5 12B4 14E5"),
                   ("D E", "0F#5 4E5 6D5 8E5 12G#5")]
# the chorus: long notes over the open road, and a quick run home
CHORUS = [("D", "0A5 6F#5 8A5 12B5"), ("E", "0G#5 6E5 8G#5 12B5"),
          ("F#m", "0C#6 6A5 8F#5 10G#5 12A5"), ("A", "0C#6 4B5 8A5 12E5"),
          ("D", "0F#5 3G#5 6A5 12B5 14C#6"), ("E", "0B5 6G#5 8E5 12G#5"),
          ("C#m", "0G#5 4E5 6G#5 8B5 10G#5 12C#6"), ("F#m", "0C#6 2B5 4A5 5B5 6A5 7G#5 8F#5 14x")]
BREAK = [(chord, "") for chord in ("F#m", "A", "E", "D", "F#m", "A", "D", "E")]
# the bridge: lights far apart, half the kick
BRIDGE = [("Bm", "0D5 8F#5"), ("D", "0A5 12F#5"), ("E", "0G#5 8E5"), ("F#m", "0F#5 8C#5"),
          ("Bm", "0D5 8F#5"), ("D", "0A5 8B5"), ("C#m", "0G#5 8B5"), ("E", "0B5 4G#5 8E5 12G#5")]
OUTRO = [("D", "0A5 6F#5 8A5 12B5"), ("E", "0G#5 6E5 8G#5 12B5"), ("F#m", "0F#5"), ("F#m", "")]

FORM = [(INTRO, "intro"), (THEME, "theme"), (CHORUS, "chorus"), (THEME, "theme"), (CHORUS, "chorus"),
        (BREAK, "break"), (CHORUS, "chorus"), (BRIDGE, "bridge"), (THEME, "theme"), (CHORUS, "last"),
        (OUTRO, "outro")]
BRIGHT = {"theme": 1.0, "bridge": 0.8}

# one entry per sixteenth, semitones above the chord root
BOUNCE = [0, 12] * 8  # Midnight Highway
DRIVE = [0, 0, 12, 0] * 4  # Rising Speed


def low(note):
    """The same note in the bass octave, F# at the bottom."""
    return 30 + (note - 30) % 12


def scale_step(root, steps):
    """`steps` scale notes above `root`."""
    d = SCALE.index((root - 30) % 12) + steps
    return 30 + SCALE[d % 7] + 12 * (d // 7)


def build(out="assets/audio/music/neon_horizon.mp3"):
    rng = np.random.default_rng(1994)
    six = SR * 60 / BPM / 4
    bar = six * 16
    total = int(bar * sum(len(part) for part, _ in FORM))
    drums, music, leadbus = (np.zeros((total, 2)) for _ in range(3))
    k = kick()
    pos = 0
    for part, style in FORM:
        full = style in ("chorus", "last")
        for b, (names, _) in enumerate(part):
            at = (pos + b) * bar
            if style == "outro" and b == 2:  # one last chord, ringing over two bars
                add(drums, k, at, 0.95)
                add(music, pad(CHORDS[names], int(bar * 2)), at, 0.6)
                add(music, bass(low(CHORDS[names][0]), int(bar)), at, 0.45)
                break
            if b == 0 and style not in ("intro", "theme"):
                add(drums, crash(rng), at, 0.14)
            names = names.split()
            kicks = (0, 8) if style == "bridge" and b < 6 else (0, 4, 8, 12)
            for q in range(16):
                when = at + q * six
                chord = CHORDS[names[q * len(names) // 16]]
                root = low(chord[0])
                if q in kicks and not (style == "intro" and b < 2):
                    add(drums, k, when, 0.95)
                if q % 2 == 0 or full:
                    add(drums, hat(rng, 0.05 if q % 4 == 2 else 0.02), when, 0.11 if q % 4 == 2 else 0.07, 0.3)
                if style == "break":  # on the drum bus, so the beat does not duck it
                    add(drums, growl(scale_step(root, RIFFS["solo"][b % 2][q]), int(six * 1.02)), when,
                        0.5 if q % 4 == 0 else 0.44)
                    continue
                add(music, bass(root + (DRIVE if full else BOUNCE)[q], int(six * 0.92)), when, 0.42)
                note = (*chord, chord[0] + 12)[[0, 1, 2, 3, 2, 1, 2, 3][q % 8]] + 12
                add(music, arp(note, int(six * 0.95)), when, 0.16, -0.6 if q % 2 else 0.6)
            span = 16 // len(names)
            for i, name in enumerate(names):
                add(music, pad(CHORDS[name], int(six * span)), at + i * span * six,
                    0.4 if style in ("theme", "break") else 0.55)
        # the melody of this section
        for phrase in phrases(tune([(part, style)])) if any(line for _, line in part) else []:
            at = pos * bar + phrase[0][0] * six
            add(leadbus, sing(phrase, six, BRIGHT.get(style, 1.2)), at, LEAD)
            if style == "last":  # the octave below joins in
                add(leadbus, sing([(s, l, n - 12) for s, l, n in phrase], six, 0.8), at, LEAD * 0.35)
        pos += len(part)
    write_mp3(out, mixdown(drums, music, leadbus, six, bar))
    print("neon_horizon", f"{total / SR:.1f}s")


if __name__ == "__main__":
    build()
