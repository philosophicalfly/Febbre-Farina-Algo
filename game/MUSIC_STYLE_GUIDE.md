# Febbre Farina: how the songs are made

A complete recipe for the game's music, detailed enough to make new songs that sound like they belong
on the same radio. Everything is written from the real generator, `tools/febbre/build_music.py`
(88-bar version, branch `longer-songs`). Where this document and the code disagree, the code wins.

---

## 1. The idea in one paragraph

The songs are **90s arcade racing music**: fast, bright, loud, confident. Think of a coin-op racer's
attract screen, not a film score. A steady kick drum drives, a gritty octave bass bounces underneath,
wide detuned "supersaw" chords fill the sides, a thin square-wave arpeggio glitters on top, and a fat
sawtooth lead sings a short two-bar hook that follows the chords around. Nothing is sampled or
recorded. Every sound is calculated with Python (numpy and scipy), then saved as MP3 with ffmpeg.

**The rules that make it this game's sound**

- **Kick drum only. No snare, no clap.** This is the owner's rule and the most recognisable trait.
  The backbeat feeling comes from the off-beat hi-hat instead.
- 4/4 time, one chord per bar, four-bar chord loops.
- Simple triads that belong to the key. No sevenths, no key changes, no borrowed chords.
- Short, repeated hooks. A player should be able to hum one after two laps.
- Constant motion: something plays on almost every sixteenth.
- Manly and racy. Nothing cute, soft, or slow.

---

## 2. Words used here

| Term | Meaning |
|---|---|
| Sixteenth (step) | The smallest grid unit. A bar has 16, numbered 0 to 15. Beats fall on 0, 4, 8, 12. |
| Bar length | `240 / BPM` seconds. At 140 BPM, 1.714 s. |
| Degree | A chord's or note's position in the scale, counted from 0. In A minor: 0=A, 1=B, 2=C, 3=D, 4=E, 5=F, 6=G. |
| MIDI note | A number for a pitch. 57 = A3, 69 = A4 (440 Hz). +12 is one octave. |
| Gain | How loud a part goes into the mix (1.0 = full). |
| Pan | -1 is left, 0 centre, +1 right. |

---

## 3. A song is one line

```python
# name,          bpm, root, scale, verse progression, chorus progression, seed, style
("turbo_sunrise", 140, 57,  MINOR, [0, 5, 2, 6],      [5, 6, 0, 0],       3,    "drive"),
```

| Field | What it does |
|---|---|
| `name` | File name, lowercase with underscores. |
| `bpm` | Tempo. The songs run from 124 to 162. |
| `root` | MIDI note of the key *as written*. Everything is then raised by `LIFT = 3` semitones, so 57 (A) actually sounds in C. |
| `scale` | `MINOR = [0,2,3,5,7,8,10]` or `MAJOR = [0,2,4,5,7,9,11]`. |
| `verse` | Four chord degrees, one per bar. |
| `chorus` | Four chord degrees, one per bar. |
| `seed` | Picks the hooks. Same seed, same melody, every time. Change it and you get a different tune. |
| `style` | `drive`, `rock`, `synth` or `gallop`: the bass and drum groove. |

---

## 4. The songs that exist

Chords are the ones you actually hear (after `LIFT`).

| Song | BPM | Sounds in | Style | Seed | Verse | Chorus | Bridge |
|---|---|---|---|---|---|---|---|
| Boost Sunrise | 140 | C minor | drive | 3 | Cm Ab Eb Bb | Ab Bb Cm Cm | Fm Ab Bb Gm |
| Redline Run | 156 | G minor | rock | 11 | Gm Gm Eb F | Cm Dm Gm F | Cm Eb F Dm |
| Midnight Highway (menus) | 124 | A minor | synth | 23 | Am C G Dm | F Em Am Em | Dm F G Em |
| Final Lap | 162 | Bb major | drive | 47 | Bb Eb F Eb | Gm Eb Bb F | Gm Eb Cm F |
| Boost Nights | 132 | G# minor | synth | 59 | G#m C#m E D#m | B F# G#m E | C#m E F# D#m |
| Spare menu track | 118 | Bb minor | synth | 71 | Bbm Gb Ebm Fm | Gb Ab Bbm Bbm | Ebm Gb Ab Fm |
| Results screen | 128 | C major | synth | 83 | C G Am F | F G C C | Am F Dm G |

---

## 5. Song form (88 bars)

| Bars | Section | Chords | Drums | Harmony parts | Melody |
|---|---|---|---|---|---|
| 1-4 | intro | verse | hats; kick enters at bar 3 | pad, bass, running arpeggio | none |
| 5-12 | verse | verse | full | pad (quieter), bass, stabs* | verse hook, from its 3rd bar |
| 13-20 | chorus | chorus | full, busier hats, cymbal | pad, bass, running arpeggio | chorus hook |
| 21-28 | verse | verse | full | as verse | verse hook |
| 29-36 | chorus | chorus | full | as chorus | chorus hook |
| 37-44 | bass break | verse | four on the floor, cymbal | pad, **rolling bass line** | none: the bass is the tune |
| 45-52 | chorus | chorus | full | as chorus | chorus hook |
| 53-60 | bridge | bridge | **half-time kick** for 6 bars, full for 2; cymbal | running arpeggio | new bridge hook |
| 61-68 | verse | verse | full | as verse | verse hook |
| 69-76 | second bass break | verse | four on the floor, cymbal | pad, **rolling bass line** (second riff) | none |
| 77-84 | chorus | chorus | full | as chorus | chorus hook |
| 85-88 | outro | degrees 3, 4, 0, 0 | full for 3 bars, then one hit | arpeggio, then one held chord | chorus hook, then a held home note |

\* In `synth` style the arpeggio runs through every section instead of stabbing (except the bass breaks).

To find where a section starts in seconds: `(first bar - 1) x 240 / BPM`.

The arc: **build (intro), tell (verse), shout (chorus), roll (bass break), breathe (bridge), come back
bigger, land (outro)**. The outro ends on the home chord, so the loop back to the intro sounds meant.

The bridge progression is `[3, 5, 6, 4]` in minor and `[5, 3, 1, 4]` in major.

---

## 6. The instruments

Sample rate 44 100 Hz. `ADSR` is attack / decay / sustain level / release, in seconds.

### Kick
A sine wave whose pitch drops from 168 Hz to 48 Hz (`48 + 120·e^(-t/0.035)`), fading with `e^(-t/0.14)`,
0.32 s long, pushed through `tanh(2.2·x)` for punch. Gain **0.95**, centre.

### Hi-hat
White noise, high-pass 7 kHz, very short exponential fade. Decay 0.02 s normally; 0.05 s on the
off-beat (steps 2, 6, 10, 14). Gain **0.07** normally, **0.11** off-beat. Pan 0.3.

### Cymbal wash
White noise, high-pass 6 kHz, decay 0.45 s, 1.6 s long, gain **0.14**. Marks the first bar of the chorus,
bass breaks, bridge and outro, and the final chord.

### Bass
Sawtooth plus a square one octave lower (at 0.6). Two filtered copies are added: low-pass 1500 Hz
fading fast (`e^(-t/0.09)`, the "pluck") and low-pass 420 Hz (the body). Then `tanh(1.4·x)`.
ADSR 0.003 / 0.08 / 0.6 / 0.02. Plays two octaves below the chord root. Gain **0.42**.

### Pad (the big chords)
For each of the three chord notes, four sawtooths detuned by -0.11, -0.04, +0.05 and +0.12 semitones,
alternating left and right. Low-pass 2600 Hz. ADSR 0.06 / 0.3 / 0.75 / 0.15. Divided by 6.
Held for the whole bar. Gain **0.4** in verses and bass breaks, **0.55** elsewhere.

### Arpeggio
Pulse wave with 30 % duty (thin and nasal), low-pass 4200 Hz, decay `e^(-t/0.07)`. Two uses:

- **Running** (intro, chorus, bridge, outro, and everywhere in `synth`): every sixteenth, walking
  `0 1 2 3 2 1 2 3` through the chord plus its octave, one octave up. Gain **0.16**, pan alternating
  -0.6 / +0.6.
- **Stabs** (verses): the whole chord, one octave up, on steps 2, 6, 10, 14.
  Gain **0.09**, pan 0.4.

### Lead (the singer)
Two sawtooths, the second 0.6 % sharp and offset, plus a square wave an octave below at 0.5.
Vibrato 5.6 Hz, depth 0.6 %, fading in after 0.12 s. Low-pass `3400 x brightness` Hz, then
`tanh(0.9·x)`. ADSR 0.008 / 0.12 / 0.75 / 0.06.

| Where | Brightness | Gain |
|---|---|---|
| Verse, bridge | 0.8 (darker) | 0.34 |
| Chorus, outro | 1.2 (opens up) | 0.34 |

That brightness step is a large part of why the chorus feels like it lifts.

---

## 7. The four grooves

Step numbers within one bar.

| Style | Kick (outside chorus) | Kick (chorus) | Bass | Character |
|---|---|---|---|---|
| `drive` | 0 4 8 12 | 0 4 8 12 | Sixteenths: root, root, octave, root. In verses only the even steps, giving an eighth-note octave bounce. | Classic open-road |
| `synth` | 0 4 8 12 | 0 4 8 12 | Sixteenths: root, octave, root, octave | Night drive, shimmering |
| `rock` | 0 7 8 10 | 0 4 8 12 | Eighths: root six times, then the fifth (+7) and minor seventh (+10) as a turnaround | Gritty, swaggering |
| `gallop` | 0 7 8 10 | 0 4 8 12 | "DUM . da-da": steps 0, 2, 3 of each beat | Charging, urgent |

Hats play eighths, and switch to all sixteenths in choruses (except in `synth`).

### The bass breaks

Where a solo would be, the bass takes over: unbroken sixteenths, in the spirit of 16-bit racing
soundtracks, with a held pad behind it and a four-on-the-floor kick in every style.

- Voice (`growl`): two slightly detuned sawtooths plus a square an octave lower. A 2600 Hz copy gives
  each note its bite and fades in 0.07 s; a 700 Hz copy holds the body. Sustain 0.85, notes touching.
- Gain **0.5** on the beat, **0.44** between. It goes on the drum bus, so the pump does not cut holes in it.
- Riffs (`RIFFS`) are two bars, written as scale steps above the current chord (7 = octave), so they
  follow the chords and stay in key:
  - first break: `0 0 7 0 0 4 7 0 0 0 7 0 6 4 2 4` / `0 0 7 0 0 4 7 0 9 7 6 4 2 4 6 7`
  - second break: `0 7 0 4 0 7 0 6 0 7 0 4 2 4 6 4` / `0 7 0 4 0 7 0 6 7 9 7 6 4 6 4 2`

---

## 8. How the melodies are written

### The hook
A hook is **two bars (32 steps)** chosen with these rules:

1. Pick one of four rhythms (the numbers are the steps where notes start):
   - `0 3 6 8 12 14 16 19 22 24` (syncopated)
   - `0 4 6 10 12 16 20 22 26 28` (pushing)
   - `0 2 4 8 11 14 16 18 20 24 28` (busy)
   - `0 6 8 12 16 22 24 26 28 30` (long, then a run)
2. Each note lasts until the next one starts.
3. On strong spots (steps 0, 8, 16, 24) choose a solid note: scale step 0, 2, 4 or 7 above the chord
   root, weighted 30 / 30 / 25 / 15 %.
4. Elsewhere move by one or two scale steps up or down from the previous note.
5. Stay between -2 and +9.

### The trick that makes it sound composed
Notes are stored as **steps above the current chord**, not as fixed pitches:

```
note = scale_note(chord_degree + step) + 12
```

So the same shape is repeated over four different chords, moving with each one. The ear hears a theme
being developed.

### Question and answer
Over eight bars the hook is played as A A' A A': bars 1-2 use hook A; bars 3-4 use A', which keeps
A's first half and has a new second half.

---

## 9. The mix

1. **Three buses:** drums, music (bass, pad, arpeggio), lead.
2. **Pump:** from bar 3, the music bus dips by 45 % on every beat and recovers quickly
   (`1 - 0.45·e^(-t/0.09)`). Drums and lead are not dipped. This gives the breathing "club" drive.
3. **Echo on the lead only:** three sixteenths later at 0.35 in the opposite channel, then six
   sixteenths later at 0.22 back again.
4. **Sum:** `drums x 0.9 + music x pump + lead + echo`.
5. **Master:** divide by the 99.5th percentile level, `tanh(x · 1.1)`, then `x 0.82`.
6. **Export:** MP3, 192 kbit/s, 44.1 kHz stereo.

Reference levels for a finished song: average about **-11 dB RMS**, peak about **0.75**.

---

## 10. Make a new song

All commands are run on the Batocera machine.

### Step 1: invent the line
Copy the closest existing song and change it. Degrees are 0 to 6.

**Chord loops that suit this style**

| Mood | Minor | Major |
|---|---|---|
| Heroic climb | `[5, 6, 0, 0]` | `[3, 4, 0, 0]` |
| Relentless | `[0, 0, 5, 6]` | `[0, 0, 3, 4]` |
| Anthem | `[0, 5, 2, 6]` | `[0, 4, 5, 3]` |
| Night drive | `[0, 2, 6, 3]` | `[5, 3, 0, 4]` |
| Danger | `[0, 6, 5, 6]` | `[0, 3, 4, 3]` |

Avoid the diminished chord (degree 1 in minor, degree 6 in major).

Give the verse and chorus different loops. A chorus that starts away from home (degree 5 or 3) feels
like a lift.

**Tempo by style:** drive 138-162, rock 148-160, gallop 144-152, synth 118-134.

### Step 2: audition seeds
This renders into a throwaway folder, so the game is not touched. It makes one file per seed.

```bash
cd /userdata/system/febbre-farina-worktrees/longer-songs/game
CODE=$PWD/tools/febbre
mkdir -p /userdata/system/song-drafts/assets/audio/music
cd /userdata/system/song-drafts
PYTHONPATH=$CODE /userdata/system/febbre-farina-tools/venv/bin/python -B -c '
from build_music import *
for seed in (101, 102, 103, 104, 105):
    song(f"draft_{seed}", 150, 52, MINOR, [0, 5, 2, 6], [5, 6, 0, 0], seed, "drive")
'
```

Copy them to the Mac and listen:

```bash
scp -r root@193.168.3.35:/userdata/system/song-drafts/assets/audio/music ~/Desktop/song-drafts
```

Judge the **chorus** first (it starts at `12 x 240 / BPM` seconds, 19 s at 150 BPM). If you cannot hum
it after two hearings, try another seed.

### Step 3: keep the winner
Add its line to `SONGS` in `tools/febbre/build_music.py`, with a real name and the winning seed. Then
build just that song:

```bash
cd /userdata/system/febbre-farina-worktrees/longer-songs/game
PYTHONPATH=tools/febbre /userdata/system/febbre-farina-tools/venv/bin/python -B -c '
import build_music as m
m.song(*[s for s in m.SONGS if s[0] == "your_song_name"][0])
'
```

Do not run `build_music.py` on its own unless you mean to rebuild every song, sound effect and Rising
Speed.

### Step 4: put it on the game's radio
1. In `scripts/autoload/sound.gd`, add `["your_song_name", "Your Song Name", 150]` to `SONGS`.
   Races shuffle every song in that list except `MENU_SONG`.
2. Import it: `<engine> --headless --path . --import`, where the engine is
   `/userdata/roms/ports/FebbreFarina/engine/Godot_v4.7.2-stable_linux.x86_64`.
3. Looping is switched on by the game's code; nothing to set.
4. Open the Radio screen and check the new button fits and plays.

---

## 11. Writing a tune by hand (the Rising Speed way)

When you have a real melody (played on guitar, hummed, written down), do not use seeds.
`tools/febbre/rising_speed.py` plays a hand-written tune on the same instruments.

Each bar is a pair: chords, then notes.

```python
("Bm",  "0F#4 4F#4 8F#4 10F#4 12B4 14F#4"),
("D A", "0F#5 2E5 4D5 6E5 8E5 9D5 10E5 11D5 12C#5 14D5"),
```

- `4F#4` means: at step 4, play F#4. It rings until the next note, even across the bar line.
- `x` stops the note (`12x`). Half steps such as `8.5C#5` are allowed.
- Two chords in a bar share it equally.
- The same note written twice in a row is held, not struck again.
- `FORM` lists the sections and the band's intensity for each (`intro`, `verse`, `chorus`).
- `SHIFT` moves tune and chords up by semitones. `LEAD` and `BAND` set the melody and backing volumes.

Neon Horizon (`tools/febbre/neon_horizon.py`, F# minor, 130 BPM) is written the same way: the bass and
arpeggio of Midnight Highway under a flowing tune like Rising Speed's.

To make a new one, copy the file, replace the phrases, `FORM` and `BPM`, change the output name, and
add the chords you use to `GUITAR`.

The owner's preferences from this song: fast licks fluid and even, no slides or bends, the same
instruments and mix as the other songs, melody no more than 2 % louder than the others' average, and
the bar line placed where the long notes start.

---

## 12. Checklist: does it sound like Febbre Farina?

- [ ] No snare and no clap anywhere.
- [ ] 118 BPM or faster.
- [ ] You can hum the chorus hook.
- [ ] The chorus clearly lifts compared with the verse.
- [ ] Longer than 2 minutes (88 bars does this at any tempo up to 175).
- [ ] As loud as the others (about -11 dB RMS), with no crackle.
- [ ] The end flows back into the intro.
- [ ] Sounds different from the existing songs: change at least two of tempo, style, key and chords.

**Staying in style while adding variety:** new chord loops, new seeds, tempo and groove are safe.
A new rhythm in `motif()` or a new instrument also changes or affects the old songs if they are
rebuilt, so add such things as a new style or a separate option rather than editing what exists.
