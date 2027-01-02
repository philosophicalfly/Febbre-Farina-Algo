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

/** Beats a minute of the game's songs. */
const TEMPO = {
  apex_fever: 150, final_lap: 121.5, midnight_highway: 124, neon_horizon: 130, nitro_nights: 132, redline_run: 117, rising_speed: 140, turbo_sunrise: 140,
};
export const bar = (song) => 240 / TEMPO[song];

export const ffmpeg = (...args) => execFileSync("ffmpeg", ["-v", "error", "-y", ...args], { stdio: "inherit" });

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
 * clips: {take, second, bars, framed}: where in which take, for how long. "framed" stands a wide take in an upright film:
 * {left, y}: how many of its pixels to leave out at the left, and its top edge.
 * words: {file, at, y}: captions, the bar they come at and their top edge. mark: {from, to, width, y}: a small logo, if any, in bars.
 * song: {name, parts: [[first bar, bars]], volume}; engines: how loud the game itself is. Both in dB. */
export function cut({ takes, size: [width, height], clips, words, mark, song, engines, loop = false, out }) {
  const BAR = bar(song.name);
  let at = 0;
  const spans = clips.map(({ bars }) => {
    const first = Math.round(at * BAR * FPS); // counted from the song's start, so the cuts never drift off it
    at += bars;
    return (Math.round(at * BAR * FPS) - first) / FPS;
  });
  const end = Math.round(at * BAR * FPS) / FPS;
  const inputs = [
    ...clips.flatMap(({ take, second }, i) => ["mp4", "wav"].flatMap((kind) => ["-ss", `${second}`, "-t", `${spans[i]}`, "-i", path.join(takes, `${take}.${kind}`)])),
    "-i", path.join(ROOT, `game/assets/audio/music/${song.name}.mp3`),
    ...words.flatMap(({ file }) => ["-i", file]),
    ...(mark ? ["-loop", "1", "-framerate", `${FPS}`, "-t", `${end}`, "-i", path.join(ROOT, "site/public/logo.png")] : []),
  ];
  const music = clips.length * 2, firstWord = music + 1, logo = firstWord + words.length;
  const fit = (i) => clips[i].framed
    ? `split[a${i}][b${i}];[a${i}]scale=-2:${height},crop=${width},gblur=sigma=30,eq=brightness=-0.12[back${i}];`
      + `[b${i}]crop=iw-${clips[i].framed.left}:ih:${clips[i].framed.left}:0,scale=${width}:-2[wide${i}];[back${i}][wide${i}]overlay=0:${clips[i].framed.y},`
    : `scale=${width}:${height}:flags=lanczos,`;
  const filter = [
    ...clips.flatMap((_, i) => [
      `[${i * 2}]${fit(i)}setsar=1,setpts=PTS-STARTPTS[v${i}]`,
      `[${i * 2 + 1}]afade=d=0.03,afade=out:st=${spans[i] - 0.05}:d=0.05,asetpts=PTS-STARTPTS[a${i}x]`,
    ]),
    `${clips.map((_, i) => `[v${i}][a${i}x]`).join("")}concat=n=${clips.length}:a=1[film][raw]`,
    ...song.parts.map(([first, bars], i) => `[${music}]atrim=${first * BAR}:${(first + bars) * BAR},asetpts=PTS-STARTPTS[part${i}]`),
    `${song.parts.map((_, i) => `[part${i}]`).join("")}concat=n=${song.parts.length}:v=0:a=1,aresample=48000,volume=${song.volume}dB,asplit[song][key]`,
    // the engines step back a little whenever the song is loud
    `[raw]volume=${engines}dB[engines];[engines][key]sidechaincompress=threshold=0.1:ratio=2:attack=10:release=150[under]`,
    `[song][under]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0${loop ? "" : `,afade=out:st=${end - 0.5}:d=0.5`}[sound]`,
    mark ? `[${logo}]scale=${mark.width}:-2[mark];[film][mark]overlay=(W-w)/2:${mark.y}:enable='between(t,${mark.from * BAR},${mark.to * BAR})'[w0]` : "[film]null[w0]",
    ...words.map(({ at: when, y }, i) => `[${firstWord + i}]format=gbrap,unpremultiply=inplace=1,setpts=PTS-STARTPTS+${when * BAR}/TB[c${i}];[w${i}][c${i}]overlay=0:${y}:eof_action=pass[w${i + 1}]`),
    `[w${words.length}]trim=duration=${end},format=yuv420p[picture]`,
  ].join(";");
  ffmpeg(...inputs, "-filter_complex", filter, "-map", "[picture]", "-map", "[sound]", "-r", `${FPS}`, "-t", `${end}`,
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
    "-c:a", "pcm_s16le", out);
  return end;
}
