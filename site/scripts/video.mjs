// Cuts films out of takes of the real game: pictures and engines on the bars of a song, moving words on top.
// build-media.mjs makes the website's film with it, build-social.mjs the upright ones. Needs ffmpeg and Godot (GODOT).
import { execFile, execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import path from "node:path";
import { promisify } from "node:util";

const run = promisify(execFile);
export const FPS = 60;
const ROOT = path.join(import.meta.dirname, "../..");
const GODOT = process.env.GODOT ?? "godot";

/** Beats a minute of the songs whose drums, measured, keep to one tempo from start to end. The game's other songs drift. */
const TEMPO = { midnight_highway: 124, neon_horizon: 130, nitro_nights: 132, rising_speed: 140, turbo_sunrise: 140 };
export const bar = (song) => 240 / TEMPO[song];

/** How much closer the picture jumps on a beat, and how many frames it takes to fall back. */
const JUMP = 0.06, JUMP_FRAMES = 7;

export const ffmpeg = (...args) => execFileSync("ffmpeg", ["-v", "error", "-y", ...args], { stdio: "inherit" });

/** How high `lines` stand, one under the other (captions.gd). */
export const heightOf = (lines) => 2 * Math.ceil(lines.reduce((sum, { size }) => sum + size, 0) * 1.26 / 2);

/** Draws every caption of `jobs` (see captions.gd) with the game's own letters, a few at a time. */
export async function drawWords(jobs) {
  const waiting = [...jobs];
  const AT_ONCE = 4;
  await Promise.all(Array.from({ length: AT_ONCE }, async () => {
    for (let job; (job = waiting.shift());) {
      mkdirSync(path.dirname(job.out), { recursive: true });
      await run(GODOT, ["--path", path.join(ROOT, "game"), "--audio-driver", "Dummy", "--disable-vsync", "-s", path.join(import.meta.dirname, "captions.gd"), "--", JSON.stringify(job)]);
    }
  }));
}

/** Writes the film `out`, near lossless and without an end to its sound if it is to `loop`, `size` [width, height] large.
 * clips: {take, second, bars, lead}: where in which take, for how many bars. With `lead`, `second` is a moment (a hit, a drift,
 * the start) that falls so many bars after the cut. The picture jumps a little closer at the cut and at that moment.
 * words: {file, at, y}: captions, the bar they come at and their top edge.
 * song: {name, parts: [[first bar, bars]], volume}; engines: how loud the game itself is. Both in dB. */
export function cut({ takes, size: [width, height], clips, words, song, engines, loop = false, out }) {
  const BAR = bar(song.name);
  let at = 0;
  const spans = clips.map(({ bars }) => {
    const first = Math.round(at * BAR * FPS); // counted from the song's start, so the cuts never drift off it
    at += bars;
    return (Math.round(at * BAR * FPS) - first) / FPS;
  });
  const end = Math.round(at * BAR * FPS) / FPS;
  // a take that is too short would pull every later cut off the beat
  clips.forEach(({ take, second, lead = 0 }, i) => {
    const long = Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(takes, `${take}.mp4`)]));
    const from = second - lead * BAR;
    if (from < 0 || from + spans[i] > long) throw new Error(`${take} has no ${from.toFixed(2)} to ${(from + spans[i]).toFixed(2)} s`);
  });
  const inputs = [
    ...clips.flatMap(({ take, second, lead = 0 }, i) => ["mp4", "wav"].flatMap((kind) => ["-ss", `${second - lead * BAR}`, "-t", `${spans[i]}`, "-i", path.join(takes, `${take}.${kind}`)])),
    "-i", path.join(ROOT, `game/assets/audio/music/${song.name}.mp3`),
    ...words.flatMap(({ file }) => ["-i", file]),
  ];
  const music = clips.length * 2, firstWord = music + 1;
  const jump = (at) => `+${JUMP}*exp(-(on-${at})/${JUMP_FRAMES})*gte(on,${at})`;
  const filter = [
    ...clips.flatMap(({ lead = 0 }, i) => [
      `[${i * 2}]setpts=PTS-STARTPTS,zoompan=z='1${jump(0)}${lead ? jump(Math.round(lead * BAR * FPS)) : ""}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s=${width}x${height}:fps=${FPS},setsar=1[v${i}]`,
      `[${i * 2 + 1}]afade=d=0.03,afade=out:st=${spans[i] - 0.05}:d=0.05,asetpts=PTS-STARTPTS[a${i}x]`,
    ]),
    `${clips.map((_, i) => `[v${i}][a${i}x]`).join("")}concat=n=${clips.length}:a=1[film][raw]`,
    ...song.parts.map(([first, bars], i) => `[${music}]atrim=${first * BAR}:${(first + bars) * BAR},asetpts=PTS-STARTPTS[part${i}]`),
    `${song.parts.map((_, i) => `[part${i}]`).join("")}concat=n=${song.parts.length}:v=0:a=1,aresample=48000,volume=${song.volume}dB,asplit[song][key]`,
    // the engines step back a little whenever the song is loud
    `[raw]volume=${engines}dB[engines];[engines][key]sidechaincompress=threshold=0.1:ratio=2:attack=10:release=150[under]`,
    `[song][under]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0${loop ? "" : `,afade=out:st=${end - 0.5}:d=0.5`}[sound]`,
    ...words.map(({ at: when, y }, i) => `[${firstWord + i}]format=gbrap,unpremultiply=inplace=1,setpts=PTS-STARTPTS+${when * BAR}/TB[c${i}];[${i ? `w${i}` : "film"}][c${i}]overlay=0:${y}:eof_action=pass[w${i + 1}]`),
    `[w${words.length}]trim=duration=${end},format=yuv420p[picture]`,
  ].join(";");
  ffmpeg(...inputs, "-filter_complex", filter, "-map", "[picture]", "-map", "[sound]", "-r", `${FPS}`, "-t", `${end}`,
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
    "-c:a", "pcm_s16le", out);
  return end;
}
