# How the Febbre Farina songs are made

> **Outdated in one part:** the two solo sections described below have since been replaced by rolling
> bass-line breaks. `game/MUSIC_STYLE_GUIDE.md` is current.

Nothing is sampled or recorded, and no AI music service is used. Every song is **Python code that draws
waveforms**: oscillators, filters and envelopes, mixed with NumPy and encoded with ffmpeg. The same
input gives the same song every time.

- Generator: `game/tools/febbre/build_music.py`
- Rising Speed (your guitar tune): `game/tools/febbre/rising_speed.py`, same band
- Neon Horizon (hand-written): `game/tools/febbre/neon_horizon.py`, same band
- Output: `game/assets/audio/music/`

## 0. The rules that make it sound like Febbre Farina

1. 90s arcade racer: driving, bright, synth band. Manly, nothing cute.
2. **Kick drum only. No clap, no snare.** Closed hi-hat and a noise crash are the only other percussion.
3. Kick, bass, pads and arpeggios are the bed; one lead synth carries a short, repeating hook.
4. The hook follows the chords (it moves with them), so it stays in key and is easy to remember.
5. Bass, pads and arpeggios "pump" under each beat.
6. Tempo 118 to 162 BPM, 4/4, straight sixteenths, no swing.
7. Every song is over 2 minutes and loops back to its own intro.

## 1. Set up and make a song

On a Mac:

```bash
brew install ffmpeg
python3 -m venv ~/febbre-venv && source ~/febbre-venv/bin/activate
pip install numpy scipy soundfile
cd path/to/game          # the folder with project.godot; all commands run from here
```

On the Batocera machine, use `/userdata/system/febbre-farina-tools/venv/bin/python` instead of `python3`.

One new song, one command:

```bash
PYTHONPATH=tools/febbre python3 -B -c '
import build_music as m
m.song("iron_coast", 150, 52, m.MINOR, [0,5,6,4], [3,4,0,0], 101, "drive")'
```

This writes `assets/audio/music/iron_coast.mp3`. The arguments are:

| Argument | Example | Meaning |
|---|---|---|
| name | `"iron_coast"` | file name. A name already in use **overwrites that song** |
| bpm | `150` | tempo |
| root | `52` | key, as a MIDI note number (section 2) |
| scale | `m.MINOR` / `m.MAJOR` | mood |
| verse | `[0,5,6,4]` | 4 chords, one per bar, as scale degrees 0-6 |
| chorus | `[3,4,0,0]` | 4 chords |
| seed | `101` | picks the melodies. Same seed, same tune |
| style | `"drive"` | `drive`, `rock`, `synth` or `gallop` (section 5) |

**Do not run `python3 tools/febbre/build_music.py` just to add a song.** That rebuilds everything,
including the effects, the fanfare and Rising Speed.

## 2. Key

`root` is the written key. `LIFT = 3` then raises every song 3 semitones, so **what you hear is
3 semitones above what you type**.

| You type | 48 | 49 | 50 | 51 | 52 | 53 | 54 | 55 | 56 | 57 | 58 | 59 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| You hear | D# | E | F | F# | G | G# | A | A# | B | C | C# | D |

Use 50 to 57: lower gets muddy, higher gets thin.

```
MINOR = [0, 2, 3, 5, 7, 8, 10]     MAJOR = [0, 2, 4, 5, 7, 9, 11]     (semitones above the root)
degree(d) = root + 12 * (d // 7) + scale[d % 7]
```

Each chord is a triad: degrees `d`, `d+2`, `d+4`.

| Degree | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Minor key | i | ii dim | III | iv | v | VI | VII |
| Major key | I | ii | iii | IV | V | vi | vii dim |

Progressions that fit the set: minor `[0,5,2,6]` `[0,6,5,6]` `[0,0,5,6]` `[5,6,0,0]` `[3,4,0,6]`;
major `[0,3,4,3]` `[5,3,0,4]` `[0,4,5,3]`. Avoid the diminished chord.

## 3. Form (88 bars)

| Part | Bars | Starts at bar | Chords | What happens |
|---|---|---|---|---|
| intro | 4 | 0 | verse | no kick for 2 bars; arpeggio runs |
| verse | 8 | 4 | verse | hook enters on its 3rd bar, darker tone |
| chorus | 8 | 12 | chorus | crash, brighter lead, arpeggio |
| verse | 8 | 20 | verse | |
| chorus | 8 | 28 | chorus | |
| solo | 8 | 36 | verse | hook broken into fast sixteenths |
| chorus | 8 | 44 | chorus | |
| bridge | 8 | 52 | bridge | new chords and hook, half-time kick for 6 bars |
| verse | 8 | 60 | verse | |
| solo2 | 8 | 68 | verse | a second, wider solo |
| chorus | 8 | 76 | chorus | |
| outro | 4 | 84 | 3, 4, 0, 0 | chorus hook, last bar is one held chord |

A 4-chord progression plays twice in an 8-bar part. The bridge is `[3,5,6,4]` in minor and `[5,3,1,4]`
in major. One bar lasts `240 / bpm` seconds, so the song lasts `21120 / bpm` seconds. To stay over
2 minutes, keep the tempo under 176.

## 4. The instruments

All at 44,100 Hz. "Sixteenth" is `60 / bpm / 4` seconds. Envelope times are
attack / decay / sustain level / release.

| Voice | How it is built | Envelope | Level |
|---|---|---|---|
| **Kick** | 0.32 s sine falling from 168 Hz to 48 Hz (time constant 0.035 s), fading (0.14 s), saturated `tanh(2.2x)` | built in | 0.95 |
| **Hat** | white noise, high-pass 7 kHz; 0.05 s decay on the off-beat, 0.02 s elsewhere; slightly right | exponential | 0.11 / 0.07 |
| **Crash** | 1.6 s noise, high-pass 6 kHz, decay 0.45 s | exponential | 0.14 |
| **Bass** | saw + 0.6 square one octave down; a low-pass 1.5 kHz "pluck" (0.09 s) plus low-pass 420 Hz; `tanh(1.4x)` | 3 ms / 80 ms / 0.6 / 20 ms | 0.42 |
| **Pad** | each chord note as 4 saws detuned -0.11, -0.04, +0.05, +0.12 semitones, split left and right; low-pass 2.6 kHz; divided by 6 | 60 ms / 300 ms / 0.75 / 150 ms | 0.40 verse, 0.55 else |
| **Arpeggio** | 30 % pulse wave, low-pass 4.2 kHz, decay 0.07 s | 2 ms / 20 ms / 1.0 / 10 ms | 0.16 |
| **Lead** | two saws (one 0.6 % sharp) + 0.5 square an octave down; vibrato 5.6 Hz, 0.6 %, fading in after 0.12 s; low-pass 3.4 kHz x brightness; `tanh(0.9x)` | 8 ms / 120 ms / 0.75 / 60 ms | 0.34, solo 0.25 |

Lead brightness: chorus 1.2, solos 1.3, verse, bridge and outro 0.8.

**Arpeggio patterns.** In intro, chorus, bridge and outro (and always in `synth` style): sixteenths
going chord note `0,1,2,3,2,1,2,3` (3 is the root an octave up), one octave above the chord,
ping-ponging left and right. Elsewhere: short chord stabs on the off-beats (sixteenths 2, 6, 10, 14).

## 5. The four styles

Positions are sixteenths 0-15 within a bar (0, 4, 8, 12 are the beats).
Bass numbers are semitones above the chord root, two octaves below the chord.

| Style | Kick | Bass | Hats | Feel | Used by |
|---|---|---|---|---|---|
| `drive` | 0 4 8 12 | sixteenths `0 0 12 0`; verse only `0 . 12 .` | 8ths, 16ths in chorus and solos | straight ahead | Boost Sunrise, Final Lap |
| `rock` | 0 7 8 10 (chorus 0 4 8 12) | 8ths `0 0 0 0 0 0 7 10` | as above | swagger | Redline Run |
| `synth` | 0 4 8 12 | octave bounce `0 12` | 8ths always | night cruise | Midnight Highway, Boost Nights, menu, results |
| `gallop` | 0 7 8 10 (chorus 0 4 8 12) | `0 . 0 0` | 8ths, 16ths in chorus and solos | charging | none at the moment |

## 6. The melodies

A **hook** is 2 bars (32 sixteenths). `motif()` builds one like this:

1. Pick one of four rhythms (note start positions):
   - `0 3 6 8 12 14 16 19 22 24`
   - `0 4 6 10 12 16 20 22 26 28`
   - `0 2 4 8 11 14 16 18 20 24 28`
   - `0 6 8 12 16 22 24 26 28 30`
2. Each note lasts until the next one starts.
3. On strong positions (0, 8, 16, 24) jump to scale step 0, 2, 4 or 7 (chances 30, 30, 25, 15 %).
4. Otherwise move 1 or 2 steps up or down, staying between -2 and 9.

A step is counted **from the current chord's root**, and the note plays one octave above the chord.
So the same hook moves with the chords.

- Verse, chorus, solo, bridge and solo2 each have their own hook, plus a variant with the same first
  half of the notes and a new second half.
- The two alternate every 2 bars: A A' A A' across 8 bars.
- **Solo:** each hook note is replayed as separate sixteenths; notes longer than 2 sixteenths cycle
  through +0, +0, +3, +7 semitones (second solo: +0, +7, +3, +12).
- The seed drives the first three hooks and the hats; `seed + 100` drives the bridge and second solo.

## 7. The mix

1. Three buses: drums, music (bass, pads, arpeggio), lead.
2. **Pump:** from bar 2, on every beat the music bus drops 45 % and recovers (0.09 s).
3. **Echo** on the lead: 3 sixteenths late, swapped to the other side at 0.35; a second at 6
   sixteenths at 0.22.
4. Sum: `drums * 0.9 + music + lead + echo`.
5. Master: divide by the 99.5th percentile, `tanh(x * 1.1)`, times 0.82.
6. MP3 at 192 kbit/s (menu and results are OGG, quality 5).

A finished song measures about **-11 dB RMS** (-10.6 to -11.6) with peaks around **0.75**. Check a new
one against that.

## 8. The existing songs, as a reference

| Song | BPM | root | You hear | Verse chords | Chorus chords | Style | Seed |
|---|---|---|---|---|---|---|---|
| Boost Sunrise | 140 | 57 | C minor | Cm Ab Eb Bb | Ab Bb Cm Cm | drive | 3 |
| Redline Run | 156 | 52 | G minor | Gm Gm Eb F | Cm Dm Gm F | rock | 11 |
| Midnight Highway | 124 | 54 | A minor | Am C G Dm | F Em Am Em | synth | 23 |
| Final Lap | 162 | 55 | Bb major | Bb Eb F Eb | Gm Eb Bb F | drive | 47 |
| Boost Nights | 132 | 53 | G# minor | G#m C#m E D#m | B F# G#m E | synth | 59 |
| menu (spare) | 118 | 55 | Bb minor | Bbm Gb Ebm Fm | Gb Ab Bbm Bbm | synth | 71 |
| results | 128 | 57 | C major | C G Am F | F G C C | synth | 83 |

The exact rows are in `SONGS` near the middle of `build_music.py`.

## 9. Making new ones that sound right

**Audition seeds.** The seed changes the tune more than anything else. Make several and keep the best:

```bash
PYTHONPATH=tools/febbre python3 -B -c '
import build_music as m
for seed in (101, 102, 103, 104):
    m.song(f"try_{seed}", 150, 52, m.MINOR, [0,5,6,4], [3,4,0,0], seed, "drive")'
```

Delete the `try_*` files you do not keep, then build the winner again under its real name.

**Write the hook yourself.** A hook is a list of `(sixteenth, length, scale step)`. This replaces the
random chorus hook (the 2nd of each set of hooks drawn):

```bash
PYTHONPATH=tools/febbre python3 -B -c '
import build_music as m
mine = [(0,4,0),(4,2,2),(6,6,4),(12,4,2),(16,4,7),(20,4,4),(24,8,2)]
random_motif, calls = m.motif, [0]
def motif(rng, style):
    calls[0] += 1
    hook = random_motif(rng, style)          # still drawn, so nothing else changes
    return mine if calls[0] in (2, 5) else hook
m.motif = motif
m.song("my_hook", 150, 52, m.MINOR, [0,5,6,4], [3,4,0,0], 101, "drive")'
```

Call 1/2/3 are verse, chorus, solo; 4/5/6 their variants; 7/8 the bridge; 9/10 the second solo.

**Good hooks:** start on a chord note (0, 2, 4), repeat a rhythm, leave one long note at the end, jump
once and then walk.

**Ranges by mood**

| Mood | BPM | Scale | Style |
|---|---|---|---|
| Menu, night cruise | 118-132 | minor | synth |
| Mountain, desert | 144-152 | minor | gallop or drive |
| Attack, city | 152-160 | minor | rock |
| Final lap, winning | 156-166 | major | drive |

## 10. Your own tune instead of a random one

That is `rising_speed.py`. The melody is written bar by bar; the band is the same.

```python
("D A", "0F#5 2E5 4D5 6E5 8E5 9D5 10E5 11D5 12C#5 14D5")
#  chords sharing the bar     position + note + octave
```

- `4F#4` is F#4 picked on sixteenth 4. It rings until the next note; `x` stops it; `8.5` is half a sixteenth.
- A repeated note is held as one. Fast licks run evenly, with no slides or bends.
- `SHIFT` transposes tune and chords (4 = two whole tones up). `LEAD` is the melody volume.
- `GUITAR` lists the chord shapes, `FORM` the order of the sections.
- Put the bar line where the long notes start; one beat off makes the whole song feel late.

To do another: copy the file to a new name, change `BPM`, the sections, `FORM`, the output path in
`build()`, and the closing bar at the end of `build()` (it is written for B minor).

## 11. Put a new song in the game

1. Make the MP3 (section 1).
2. To keep it rebuildable, add its row to `SONGS` in `tools/febbre/build_music.py`.
3. In `scripts/autoload/sound.gd`, add `["iron_coast", "Iron Coast", 150]` to `SONGS`.
   It then appears on the Radio screen and joins the race shuffle.
4. Import: `<godot> --headless --path game --import`
5. The game loops songs itself; no import setting to change.

## 12. Asking an AI assistant for more

> Make a new Febbre Farina song with `tools/febbre/build_music.py`, following `tools/febbre/SONGS.md`.
> Mood: ___ . Tempo: ___ . Like: ___ (an existing song). Kick only, no clap or snare, over 2 minutes,
> about -11 dB RMS. Make 4 seeds so I can pick one. Do not change the existing songs.
