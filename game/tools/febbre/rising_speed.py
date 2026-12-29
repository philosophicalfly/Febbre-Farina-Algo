"""Rising Speed: the owner's own guitar tune, from their take with a metronome
(140 BPM), two whole tones up (SHIFT, band included), played by the same band as the other songs ("drive" style of build_music.py).
python3 tools/febbre/rising_speed.py (from game/).

A bar is 16 sixteenths. "4F#4" = F#4 picked on sixteenth 4 (0 4 8 12 are the beats); it rings until the
next note, over the bar line too. "x" stops it. A note repeated is one held note, and the quick licks run
in even sixteenths, all in one breath (owner's wish: fluid, never choppy).
The bar line sits where the long notes start: moving it by a beat makes the whole song sound late."""
import re
import numpy as np
from build_music import SR, add, adsr, arp, bass, flt, hat, hz, kick, lead, mixdown, pad, t, write_mp3

BPM = 140
# volumes measured against the six other songs (melody, chords and whole song at their average)
LEAD, BAND = 0.291, 1.0
SHIFT = 4  # semitones above the guitar, tune and chords alike
NOTES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
GUITAR = {"Bm": (59, 62, 66), "D": (62, 66, 69), "Em": (64, 67, 71), "F#m": (54, 57, 61), "F#": (54, 58, 61),
          "G": (55, 59, 62), "A": (57, 61, 64)}
CHORDS = {name: tuple(n + SHIFT for n in notes) for name, notes in GUITAR.items()}

# (chords, sharing the bar equally; notes)
FIGURE = [("Bm", "0F#4 4F#4 8F#4 10F#4 12B4 14F#4"),
          ("Bm", "0C#5 2F#4 4B4 6F#4 8E5 10F#4 12E5 14F#4")]
THEME = FIGURE + [("D A", "0F#5 2E5 4D5 6E5 8E5 9D5 10E5 11D5 12C#5 14D5"),
                  ("G A", "0D5 2C#5 4B4 6C#5 8B4 8.5C#5 9B4 10A4 11B4 12A4 13G4 14A4 15G4")]
HIGH = FIGURE + [("D A", "0F#5 2E5 4D5 6E5 8E5 10D5 12E5"),
                 ("G D", "0G5 2F#5 6E5 8F#5 10E5 12D5")]
FILL = [("Bm A", "0x 12F#5 14D5")]
BRIDGE = [("G", "0B4 6B4 8B4 10A4 12G4 14A4"),
          ("D", "0A4 1G4 2A4 3G4 4F#4 6G4 7F#4 8G4 9F#4 10E4 12F#4 14E4"),
          ("A", "0E4 4E4 6E4 8E4 10D4 12C#4 14D4"),
          ("Bm", "0D4 2C#4 4D4 6E4 8D4 10E4 12F#4 14G4"),
          ("D", "0A4 4A4 6A4 8A4 10G4 12F#4 14G4"),
          ("Bm D", "0F#4 4E4 6F#4 8G4 10F#4 12A4 14F#4"),
          ("G", "0B4 6B4 8B4 10A4 12G4 14A4"),
          ("D", "0A4 2G4 4F#4 6G4 8F#4 10E4 12F#4 14E4"),
          ("A", "0E4 4E4 6E4 8E4 10D4 12C#4 14D4"),
          ("Bm A", "0D4 2C#4 4D4 6E4 8D4 10E4 12F#4 14G4")]
ANSWER = [("Em", "0E4 4E4 6E4 8E4 10E4 12F#4 14F#4"),
          ("G A", "0G4 4F#4 8E4 10F#4 12E4"),
          ("Bm", "0D4 4D4 6D4 8D4 10D4 12E4 14E4"),
          ("D G", "0F#4 4E4 8D4 10E4 12D4"),
          ("Em", "0E4 4E4 6E4 8E4 10E4 12F#4 14F#4"),
          ("G A", "0G4 4F#4 8E4 10F#4 12E4"),
          ("Bm A", "0D4 4D4 6D4 8D4 10E4 12D4 14C#4"),
          ("F#", "0C#4 4C#4 8C#4 12x")]
OUTRO = [("A", "0E5 4E5 8E5 14D5"),
         ("Bm", "0D5 4D5 8D5 14C#5"),
         ("F#m", "0C#5 4C#5 6C#5 8D5 9C#5 14B4"),
         ("G", "0B4 4B4 6C#5 8D5 9C#5 12B4"),
         ("D", "0F#5 4F#5 8F#5 14E5"),
         ("A", "0E5 4E5 8E5 14D5"),
         ("G A", "0D5 4D5 8D5 14E5")]
INTRO = [("Bm", ""), ("Bm", ""), ("D A", ""), ("G A", "")]
# the order of the recording; bridge and theme come round once more before the ending
FORM = [(INTRO, "intro"), (THEME, "chorus"), (HIGH, "chorus"), (FILL, "verse"), (BRIDGE, "verse"),
        (THEME, "chorus"), (HIGH, "chorus"), (ANSWER, "verse"), (THEME, "chorus"), (HIGH, "chorus"),
        (FILL, "verse"), (BRIDGE, "chorus"), (THEME, "chorus"), (HIGH, "chorus"), (OUTRO, "chorus")]


def tune(form):
    """-> [[start, length (sixteenths), midi note]]"""
    out, pos = [], 0
    for part, _ in form:
        for _, line in part:
            for tok in line.split():
                at, name = re.fullmatch(r"(\d+(?:\.5)?)([A-G]#?\d|x)", tok).groups()
                at = pos + float(at)
                assert at < pos + 16, tok
                if out and out[-1][1] is None:
                    out[-1][1] = at - out[-1][0]
                if name != "x":
                    note = NOTES[name[:-1]] + 12 * (int(name[-1]) + 1)
                    if out and out[-1][2] == note and out[-1][0] + out[-1][1] == at:
                        out[-1][1] = None  # the same note again: it just goes on
                    else:
                        out.append([at, None, note])
            pos += 16
    if out[-1][1] is None:
        out[-1][1] = pos - out[-1][0]
    return out


def phrases(notes):
    """The notes of tune(), split wherever the melody rests."""
    out = []
    for start, length, note in notes:
        if out and sum(out[-1][-1][:2]) == start:
            out[-1].append((start, length, note))
        else:
            out.append([(start, length, note)])
    return out


def sing(notes, six, bright=1.2):
    """A phrase on the game's lead synth. For one note this is exactly lead() of build_music.py; with more,
    the same oscillators, filter, vibrato and envelope run on without stopping between the notes."""
    n = int(six * (notes[-1][0] + notes[-1][1] - 0.05 - notes[0][0]))
    pitch, since, accent = np.zeros(n), np.zeros(n), np.zeros(n)
    for i, (at, length, note) in enumerate(notes):
        a = int((at - notes[0][0]) * six)
        pitch[a:] = note
        since[a:] = t(n - a)
        if i:  # lead()'s own accent (1 down to 0.75 in 0.12 s), lighter inside the quick licks
            quick = length <= 1 or notes[i - 1][1] <= 1
            accent[a:] = (0.06 if quick else 0.25) * np.clip(1 - t(n - a) / 0.12, 0, 1)
    if len(notes) > 1:  # 6 ms from note to note, so nothing clicks and nothing slides
        w = int(0.006 * SR)
        win = np.hanning(w) / np.hanning(w).sum()
        pitch, accent = (np.convolve(np.pad(x, w, "edge"), win, "same")[w:-w] for x in (pitch, accent))
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * since) * np.clip((since - 0.12) * 6, 0, 1)
    ph = np.cumsum(hz(pitch) * vib) / SR
    x = (2 * (ph % 1) - 1) + (2 * ((ph * 1.006 + 0.3) % 1) - 1) + 0.5 * np.sign(np.sin(np.pi * ph))
    return np.tanh(0.9 * flt(x, 3400 * bright)) * np.minimum(adsr(n, 0.008, 0.12, 0.75, 0.06) + accent, 1)


def build(out="assets/audio/music/rising_speed.mp3", stems=False):
    rng = np.random.default_rng(97)
    six = SR * 60 / BPM / 4
    bar = six * 16
    bars = sum(len(p) for p, _ in FORM) + 2  # two bars to end on
    total = int(bar * bars)
    drums, music, leadbus = (np.zeros((total, 2)) for _ in range(3))
    k = kick()
    pos = 0
    for part, style in FORM:
        for b, (names, _) in enumerate(part):
            at = (pos + b) * bar
            names = names.split()
            for q in range(16):
                when = at + q * six
                chord = CHORDS[names[q * len(names) // 16]]
                if q % 4 == 0 and not (style == "intro" and b < 2):  # kick drum only, four on the floor
                    add(drums, k, when, 0.95)
                if q % 2 == 0 or style == "chorus":
                    add(drums, hat(rng, 0.05 if q % 4 == 2 else 0.02), when, 0.11 if q % 4 == 2 else 0.07, 0.3)
                if q % 2 == 0 or style != "verse":
                    low = chord[0] - (24 if chord[0] < 62 + SHIFT else 36) + (12 if q % 4 == 2 else 0)
                    add(music, bass(low, int(six * 0.92)), when, 0.42)
                if style != "verse":
                    note = (list(chord) + [chord[0] + 12])[[0, 1, 2, 3, 2, 1, 2, 3][q % 8]] + 12
                    add(music, arp(note, int(six * 0.95)), when, 0.16, -0.6 if q % 2 else 0.6)
                elif q % 4 == 2:
                    for note in chord:
                        add(music, arp(note + 12, int(six * 1.8)), when, 0.09, 0.4)
            span = 16 // len(names)
            for i, name in enumerate(names):
                add(music, pad(CHORDS[name], int(six * span)), at + i * span * six, 0.4 if style == "verse" else 0.55)
            if b == 0 and style == "chorus":
                n = int(1.6 * SR)
                add(drums, flt(rng.uniform(-1, 1, n), 6000, "high") * np.exp(-t(n) / 0.45), at, 0.14)
        pos += len(part)
    for notes in phrases([(start, length, note + SHIFT) for start, length, note in tune(FORM)]):
        add(leadbus, sing(notes, six), notes[0][0] * six, LEAD)
    # the last word: the tune comes home to F#, over B minor
    at, n = pos * bar, int(bar * 2)
    fall = np.linspace(1, 0, n) ** 0.7
    add(drums, k, at, 0.95)
    add(music, pad(CHORDS["Bm"], n) * fall[:, None], at, 0.6)
    add(music, bass(35 + SHIFT, int(bar)), at, 0.45)
    add(leadbus, lead(78 + SHIFT, n) * fall, at, LEAD * 0.83)
    write_mp3(out, mixdown(drums, music * BAND, leadbus, six, bar))
    print("rising_speed", f"{total / SR:.1f}s", f"{bars} bars of 4/4 at {BPM} BPM")
    if stems:
        return drums + music, leadbus


if __name__ == "__main__":
    build()
