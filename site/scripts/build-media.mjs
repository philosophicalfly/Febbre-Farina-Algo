// Turns takes of the real game (scripts/capture.gd) into the site's screenshots, share pictures and film:
// `node scripts/build-media.mjs TAKES`, or `... TAKES film` for the film alone (needs ffmpeg, and Godot in GODOT).
import { execFileSync } from "node:child_process";
import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";
import { bar, cut, drawWords, ffmpeg, heightOf } from "./video.mjs";

const [takes, only] = process.argv.slice(2);
if (!takes) throw new Error("Usage: node scripts/build-media.mjs TAKES [film]");

const PUBLIC = path.join(import.meta.dirname, "../public");
const SHOTS = path.join(PUBLIC, "media/shots");
const SHARE = path.join(PUBLIC, "share");

/** The site's pictures: [take, second]. World Tour tracks other than the four that build-assets.mjs opens stay off
 * the site; "algo" tracks are Quick Play's, drawn by chance. */
const MOMENTS = {
  brazil: ["wt_br_1_race_tomatti_tiger_film", 4.4], "brazil-drift": ["wt_br_1_race_tomatti_tiger_film", 13.2],
  italy: ["wt_it_3_race_cavallari_f535_film", 17], "italy-drift": ["wt_it_3_race_cavallari_f535_film", 8],
  norway: ["wt_no_1_race_mascherati_racer_film", 14], "norway-drift": ["wt_no_1_race_mascherati_racer_film", 7.2],
  japan: ["wt_jp_1_race_elfa_gvt_film", 24.5], "japan-town": ["wt_jp_1_race_elfa_gvt_film", 13],
  bamboo: ["algo_9064_race_fido_bravata_film", 9], autumn: ["algo_9035_race_elfa_gvt_film", 13],
  tropical: ["algo_9024_race_lataura_devil_film", 19], "old-west": ["algo_9031_race_fido_cupola_film", 26],
  "grand-prix": ["algo_9012_race_cavallari_f535_film", 21], pine: ["algo_9037_race_mascherati_racer_film", 17],
  "neon-beach": ["algo_9046_race_tomatti_tiger_film", 20.4], riviera: ["algo_9039_race_fido_cupola_film", 17],
  split: ["wt_br_1_split2_fido_cupola_film", 11.5], four: ["wt_it_3_split4_elfa_gvt_film", 6.8],
};
/** Two of the driving tips on How to play: the car, cut out of a take. */
const TIPS = { boost: ["algo_9024_race_lataura_devil_film", 8.9], wheel: ["wt_it_3_race_cavallari_f535_film", 8.1] };
/** The film, cut on the bars of its song: [take, second, bars, lead] as `cut` in video.mjs has them. "cine" takes are the
 * menu's film cameras, "film" takes what the player sees. */
const FILM = [
  ["wt_br_1_race_cavallari_256_cine", 3.4, 1],
  ["wt_br_1_race_cavallari_256_film", 2.42, 2, 1], // the lights go green where the drums come in
  ["algo_9022_race_cavallari_f535_cine", 13.42, 1, 0.25],
  ["wt_jp_1_race_lataura_devil_film", 23.7, 1, 0.25], ["crash/wt_jp_1_race_lataura_devil_film", 23.4, 2, 0.5], // a drift, and the grass
  ["wt_it_3_race_cavallari_f535_film", 12.2, 1], ["wt_it_3_race_cavallari_f535_film", 15.82, 1],
  // five cylinders, six, eight and twelve
  ["algo_9046_race_fido_bravata_cine", 9.5, 0.5], ["algo_9020_race_mascherati_racer_cine", 4.1, 0.5], ["algo_9022_race_cavallari_f535_cine", 15.6, 0.5], ["wt_no_1_race_lataura_devil_cine", 16, 0.5],
  ["wt_br_1_race_cavallari_256_cine", 9.37, 1],
  ["wt_jp_1_split4_cavallari_256_film", 14.2, 1], ["wt_it_3_split2_fido_cupola_film", 15.4, 1],
  ["wt_no_1_race_fido_cupola_film", 13.38, 1, 0.5], ["wt_jp_1_race_tomatti_tiger_cine", 23.12, 1],
  ...["9024_race_lataura_devil", "9031_race_fido_cupola", "9035_race_elfa_gvt", "9046_race_tomatti_tiger", "9020_race_mascherati_racer", "9064_race_fido_bravata"]
    .map((take, i) => [`algo_${take}_film`, 7.9 + i * 0.43, 0.25]),
  ["algo_9022_race_cavallari_256_film", 10.6, 0.5],
  ["wt_br_1_race_cavallari_256_film", 22, 0.5], ["wt_it_3_race_cavallari_f535_film", 13.8, 0.5], ["wt_jp_1_race_lataura_devil_film", 16.4, 0.5], ["wt_no_1_race_lataura_devil_cine", 13.25, 0.5],
  ["algo_9022_race_cavallari_256_film", 17.62, 1, 0.5], // into the lead
  // the last chord, under the logo
  ["wt_no_1_race_lataura_devil_cine", 2.42, 2, 1],
];
/** What it says: [bar, bars, side, lines], in the sky: beside the cars of the film cameras, between the cards of the HUD. */
const LEFT = -1, RIGHT = 1;
const WORDS = [
  [0, 1, LEFT, ["Racing like the 90s,", "minus the coins"]], [2.25, 1.5, LEFT, ["You start last,", "by the way"]],
  [4.25, 2.25, LEFT, ["Drift it. Or mow the", "grass, up to you"]], [7.25, 1.5, RIGHT, ["Nobody steers", "for you"]],
  [9, 1.8, LEFT, ["Five cylinders, six,", "eight or a V12"]], [12, 1, LEFT, ["Four of you on one screen"]],
  [14.25, 1.5, RIGHT, ["Or 16 of you", "online"]], [16.25, 1.5, LEFT, ["A new track every", "time, no AI"]], [18.25, 1.5, RIGHT, ["21 countries if", "you keep winning"]],
];
/** Rising Speed: its intro and first tune, then straight to its ending. */
const SONG = { name: "rising_speed", parts: [[0, 14], [66, 9]], volume: -5 };
const POSTER = ["wt_br_1_race_cavallari_256_cine", 9.6];
const WIDE = [2560, 1440];

/** One picture of a take, as sharp takes it. */
const still = ([take, second]) => execFileSync("ffmpeg", ["-v", "error", "-ss", `${second}`, "-i", path.join(takes, `${take}.mp4`), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], { maxBuffer: 2 ** 26 });

async function shot(source, id) {
  await sharp(source).resize(1920).webp({ quality: 80 }).toFile(path.join(SHOTS, `${id}.webp`));
  await sharp(source).resize(800).webp({ quality: 78 }).toFile(path.join(SHOTS, `${id}-small.webp`));
  const logo = await sharp(path.join(PUBLIC, "logo.png")).resize(560).toBuffer();
  await sharp(source)
    .resize(1200, 630, { position: "bottom" })
    .composite([{ input: logo, top: 28, left: 320 }])
    .jpeg({ quality: 82, mozjpeg: true })
    .toFile(path.join(SHARE, `${id}.jpg`));
}

async function film() {
  const words = path.join(takes, "words"), master = path.join(takes, "film.mov"), BAR = bar(SONG.name);
  const jobs = WORDS.map(([at, bars, side, text], i) => {
    const lines = text.map((line) => ({ text: line, size: 120 }));
    return { out: path.join(words, `film-${i}.mov`), width: WIDE[0], height: heightOf(lines), seconds: bars * BAR, edge: 90, side, here: at === 0, at, y: side === LEFT ? 190 : 360, lines };
  });
  jobs.push({ out: path.join(words, "film-end.mov"), width: WIDE[0], height: 700, seconds: 2 * BAR, edge: 90, side: LEFT, logo: 1000, stay: true, at: 21, y: 150, lines: [{ text: "Coming early 2027", size: 92 }] });
  await drawWords(jobs);
  cut({
    takes, size: WIDE, clips: FILM.map(([take, second, bars, lead]) => ({ take, second, bars, lead })),
    words: jobs.map(({ out, at, y }) => ({ file: out, at, y })), song: SONG, engines: -9, out: master,
  });
  const media = (name) => path.join(PUBLIC, "media", name);
  const sound = ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"];
  const h264 = (height, crf, name) => ffmpeg("-i", master, "-vf", `scale=-2:${height}:flags=lanczos`, "-c:v", "libx264", "-preset", "veryslow", "-crf", `${crf}`, "-pix_fmt", "yuv420p", ...sound, media(name));
  ffmpeg("-i", master, "-c:v", "libsvtav1", "-preset", "3", "-crf", "56", "-pix_fmt", "yuv420p10le", "-g", "300", ...sound, media("film-av1.mp4"));
  h264(1080, 34, "film.mp4");
  h264(720, 36, "film-small.mp4");
}

async function pictures() {
  await mkdir(SHOTS, { recursive: true });
  await mkdir(SHARE, { recursive: true });
  for (const [id, moment] of Object.entries(MOMENTS)) await shot(still(moment), id);
  for (const [id, moment] of Object.entries(TIPS)) {
    await sharp(still(moment)).extract({ left: 683, top: 760, width: 1194, height: 533 }).resize(560).webp({ quality: 84 }).toFile(path.join(PUBLIC, "tips", `${id}.webp`));
  }
  await copyFile(path.join(SHARE, "italy-drift.jpg"), path.join(SHARE, "default.jpg"));
}

if (only !== "film") await pictures();
await film();
await sharp(still(POSTER)).resize(1280).webp({ quality: 80 }).toFile(path.join(PUBLIC, "media/film.webp"));
