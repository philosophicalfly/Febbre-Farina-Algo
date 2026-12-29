"""Apex Fever: a hand-composed arcade-racing song in E minor, on the instruments of build_music.py.
python3 tools/febbre/apex_fever.py (from game/).

Unlike the seeded songs, every melody note is written here (notation of rising_speed.py: "6B5" = B5 on
sixteenth 6, ringing until the next note, "x" stops it). Kick drum only: no clap or snare."""
import numpy as np
from build_music import SR, add, arp, bass, flt, growl, hat, kick, lead, mixdown, pad, t, write_mp3
from rising_speed import sing, tune

BPM = 152
LIFT_END = 2  # the last lap goes up a tone
CHORDS = {"Em": (64, 67, 71), "C": (60, 64, 67), "D": (62, 66, 69), "Bm": (59, 62, 66), "Am": (57, 60, 64),
          "G": (55, 59, 62), "B": (59, 63, 66)}

INTRO = [(c, "") for c in ("Em", "Em", "C", "D", "Em", "Em", "C", "B")]
# the theme: a climbing call, answered
CALL = [("Em", "0E5 3G5 6B5 12A5 14G5"), ("C", "0E5 10D5 12E5"),
        ("D", "0F#5 3A5 6D6 12C6 14A5"), ("Bm", "0B5 8F#5 12x"),
        ("Em", "0E5 3G5 6B5 12D6 14B5"), ("C", "0C6 6B5 8G5 12E5")]
THEME = CALL + [("Am D", "0A5 4C6 8A5 11F#5 14D5"), ("B", "0F#5 6D#5 8B4 12x")]
HOME = CALL + [("C D", "0G5 4E5 8A5 11B5 14C6"), ("Em", "0B5 8E5 14x")]
# the chorus: open road
ROAD = [("G", "0D6 6B5 8G5 10A5 12B5"), ("D", "0A5 6F#5 8D5 12F#5"),
        ("Em", "0G5 3F#5 6G5 8B5 12E6"), ("C", "0D6 4C6 8G5 14A5"),
        ("G", "0B5 3D6 6G5 12A5 14B5"), ("D", "0A5 4B5 8D6 12C6 14B5"),
        ("Am", "0C6 4A5 8E5 10A5 12C6"), ("B", "0B5 8D#6 12B5")]
# sunset: half the drums, long notes
SUNSET = [("C", "0E5 8G5"), ("D", "0F#5 8A5"), ("Bm", "0B5 8D5"), ("Em", "0E5 12G5"),
          ("C", "0G5 8E5"), ("D", "0A5 8F#5"), ("Am", "0C6 8B5"), ("B", "0B5 8F#5 14x")]
BREAK = [(c, "") for c in ("Em", "Em", "G", "D", "Em", "Em", "C", "B")]
BUILD = [(c, "") for c in ("C", "C", "B", "B")]
END = [("C", "0G5 8E5"), ("D", "0A5 8F#5"), ("Em", "0E5"), ("Em", "")]

# (bars, section, semitones up)
FORM = [(INTRO, "intro", 0), (THEME, "theme", 0), (HOME, "theme", 0), (ROAD, "road", 0), (BREAK, "break", 0),
        (THEME, "theme", 0), (SUNSET, "sunset", 0), (BUILD, "build", 0), (ROAD, "road", 0),
        (THEME, "road", LIFT_END), (HOME, "road", LIFT_END), (END, "end", LIFT_END)]

# one entry per sixteenth, semitones above the chord root
DRIVE = [0, 0, 12, 0, 0, 12, 0, 0, 12, 0, 0, 12, 0, 7, 12, 7]
RIFF = ([0, 0, 12, 0, 0, 12, 0, 7, 0, 0, 12, 0, 10, 12, 7, 5],
        [0, 0, 12, 0, 0, 12, 0, 7, 12, 14, 12, 10, 7, 5, 7, 10])


def crash(rng):
    n = int(1.6 * SR)
    return flt(rng.uniform(-1, 1, n), 6000, "high") * np.exp(-t(n) / 0.45)


def build(out="assets/audio/music/apex_fever.mp3"):
    rng = np.random.default_rng(1987)
    six = SR * 60 / BPM / 4
    bar = six * 16
    total = int(bar * (sum(len(p) for p, _, _ in FORM) + 1))
    drums, music, leadbus = (np.zeros((total, 2)) for _ in range(3))
    k = kick()
    pos = 0
    for part, style, up in FORM:
        for b, (names, _) in enumerate(part):
            at = (pos + b) * bar
            names = names.split()
            final = style == "end" and b >= 2
            if b == 0 and style in ("theme", "road", "break", "sunset", "end"):
                add(drums, crash(rng), at, 0.14)
            for q in range(16):
                when = at + q * six
                chord = [n + up for n in CHORDS[names[q * len(names) // 16]]]
                root = 28 + (chord[0] - 28) % 12
                if final:
                    continue
                # drums
                kicks = (0, 8) if style == "sunset" else (0, 4, 8, 12)
                if style == "build" and b == 3:
                    kicks = (0, 4, 8, 10, 12, 14)
                if q in kicks and not (style == "intro" and b < 4):
                    add(drums, k, when, 0.95)
                if q % 2 == 0 or style in ("road", "break", "build"):
                    add(drums, hat(rng, 0.06 if q % 4 == 2 else 0.02), when, 0.12 if q % 4 == 2 else 0.065, 0.3)
                # bass: never stops
                if style == "break":
                    add(drums, growl(root + RIFF[b % 2][q], int(six * 1.02)), when, 0.5 if q % 4 == 0 else 0.43)
                elif style == "sunset":
                    if q % 2 == 0:
                        add(music, bass(root + (12 if q % 4 == 2 else 0), int(six * 1.9)), when, 0.42)
                else:
                    add(music, bass(root + DRIVE[q], int(six * 0.95)), when, 0.45 if q in (0, 3, 6, 9, 12) else 0.36)
                # keys
                if style in ("road", "build", "sunset", "intro") and not (style == "intro" and b < 2):
                    tones = chord + [n + 12 for n in chord]
                    note = tones[[0, 2, 1, 3, 2, 4, 3, 5][q % 8]] + 12
                    add(music, arp(note, int(six * 0.95)), when, 0.11 if style == "sunset" else 0.15,
                        -0.6 if q % 2 else 0.6)
                elif style == "theme" and q in (3, 6, 11, 14):
                    for note in chord:
                        add(music, arp(note + 12, int(six * 1.6)), when, 0.09, 0.4)
            span = 16 // len(names)
            for i, name in enumerate(names):
                chord = [n + up for n in CHORDS[name]]
                if final:
                    if b == 2:  # one last chord, ringing over two bars
                        add(music, pad(chord, int(bar * 2)), at, 0.6)
                        add(music, bass(28 + (chord[0] - 28) % 12, int(bar)), at, 0.45)
                        add(drums, k, at, 0.95)
                else:
                    add(music, pad(chord, int(six * span)), at + i * span * six,
                        {"theme": 0.34, "break": 0.34, "intro": 0.3}.get(style, 0.52))
        pos += len(part)
    # the melody, section by section so that each can be raised
    pos = 0
    for part, style, up in FORM:
        notes = tune([(part, style)]) if any(line for _, line in part) else []
        phrases = []
        for start, length, note in notes:
            if phrases and abs(sum(phrases[-1][-1][:2]) - start) < 1e-6:
                phrases[-1].append((start, length, note + up))
            else:
                phrases.append([(start, length, note + up)])
        for phrase in phrases:
            bright = {"sunset": 0.8, "theme": 1.0}.get(style, 1.25)
            add(leadbus, sing(phrase, six, bright), pos * bar + phrase[0][0] * six, 0.31)
            if style == "road" and up:  # the last lap: the octave below joins in
                add(leadbus, sing([(s, l, n - 12) for s, l, n in phrase], six, 0.8),
                    pos * bar + phrase[0][0] * six, 0.11)
        pos += len(part)
    write_mp3(out, mixdown(drums, music, leadbus, six, bar))
    print("apex_fever", f"{total / SR:.1f}s")


if __name__ == "__main__":
    build()
