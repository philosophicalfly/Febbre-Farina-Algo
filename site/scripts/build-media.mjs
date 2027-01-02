// Turns takes of the real game (scripts/capture.gd) into the site's screenshots, share pictures and film:
// `node scripts/build-media.mjs TAKES`, or `... TAKES film` for the film alone (needs ffmpeg, and Godot in GODOT).
import { execFileSync } from "node:child_process";
import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";
import { bar, cut, drawWords, ffmpeg } from "./video.mjs";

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
  japan: ["wt_jp_1_race_elfa_gvt_film", 21], "japan-town": ["wt_jp_1_race_elfa_gvt_film", 13],
  redwoods: ["algo_9010_race_fido_bravata_film", 14], autumn: ["algo_9011_race_elfa_gvt_film", 13],
  tropical: ["algo_9012_race_cavallari_f535_film", 9.4], "old-west": ["algo_9013_race_fido_cupola_film", 26],
  "grand-prix": ["algo_9014_race_cavallari_f535_film", 21], pine: ["algo_9015_race_mascherati_racer_film", 17],
  "neon-beach": ["algo_9016_race_tomatti_tiger_film", 20.4], riviera: ["algo_9017_race_fido_cupola_film", 17],
  split: ["wt_br_1_split2_fido_cupola_film", 11.5], four: ["wt_it_3_split4_elfa_gvt_film", 6.8],
};
/** Two of the driving tips on How to play: the car, cut out of a take. */
const TIPS = { boost: ["algo_9014_race_cavallari_f535_film", 4], wheel: ["wt_it_3_race_cavallari_f535_film", 7.6] };
/** The film, cut on the bars of its song: [take, second it starts at, bars]. "cine" takes are the menu's film
 * cameras, "film" takes what the player sees. */
const FILM = [
  // the intro
  ["wt_br_1_race_cavallari_f535_cine", 3.1, 1], ["wt_no_1_race_tomatti_tiger_cine", 3.1, 1], ["wt_jp_1_race_mascherati_racer_cine", 3.1, 1],
  ["wt_br_1_race_tomatti_tiger_film", 0.39, 2], // "GO!" falls on the bar where the tune comes in
  ["wt_jp_1_race_elfa_gvt_film", 6.7, 1], ["wt_jp_1_race_elfa_gvt_film", 24.5, 1], // a drift, and the grass
  ["wt_it_3_race_cavallari_f535_film", 6.7, 1], ["algo_9014_race_cavallari_f535_film", 19.6, 1],
  // two engines with five cylinders, one with six, one with eight
  ["algo_9016_race_fido_bravata_cine", 3.4, 0.5], ["algo_9017_race_fido_cupola_cine", 4.1, 0.5], ["wt_it_3_race_elfa_gvt_cine", 10, 0.5], ["wt_br_1_race_cavallari_f535_cine", 13.2, 0.5],
  ["wt_it_3_split4_elfa_gvt_film", 5.6, 2],
  ["wt_br_1_race_tomatti_tiger_film", 19.3, 1], ["wt_no_1_race_tomatti_tiger_cine", 18.2, 1],
  ["algo_9012_race_cavallari_f535_film", 8.8, 0.5], ["algo_9011_race_elfa_gvt_film", 12.6, 0.5], ["algo_9013_race_fido_cupola_film", 20.6, 0.5], ["algo_9015_race_mascherati_racer_film", 16, 0.5],
  ["wt_no_1_race_mascherati_racer_film", 13, 1], ["wt_jp_1_race_elfa_gvt_film", 20.2, 1],
  ["algo_9017_race_fido_cupola_film", 16, 1], ["algo_9016_race_tomatti_tiger_film", 20, 1],
  // the last chord, under the logo
  ["wt_no_1_race_tomatti_tiger_cine", 9.1, 1], ["algo_9016_race_fido_bravata_cine", 18.2, 1],
];
/** What it says: [bar, bars, lines, how far down]: over the cars of the film cameras, under the top line of the HUD. */
const OVER = -20, UNDER = 150;
const WORDS = [
  [0, 2, ["90S SOUL", "MODERN DESIGN"], OVER], [2, 1.6, ["ARCADE RACING", "TURNED UP"], OVER], [5, 2, ["DRIFT OR", "MOW THE GRASS"], UNDER],
  [7, 2, ["CHALLENGING", "CORNERS"], UNDER], [9, 2, ["FIVE CYLINDERS, SIX", "OR A V8"], OVER], [11, 2, ["UP TO 4 PLAYERS", "ONE SCREEN"], OVER],
  [13, 2, ["ONLINE RACES", "FOR UP TO 16"], UNDER], [15, 2, ["ENDLESS TRACKS", "NO AI"], UNDER], [17, 2, ["21 COUNTRIES", "TO WIN"], UNDER],
  [19, 2, ["NO STEERING HELP", "GOOD LUCK"], UNDER],
];
/** Rising Speed: its intro and first tune, then straight to its ending. */
const SONG = { name: "rising_speed", parts: [[0, 14], [66, 9]], volume: -5 };
const POSTER = ["wt_br_1_race_cavallari_f535_cine", 13.4];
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
  const jobs = WORDS.map(([at, bars, lines, y], i) => ({
    out: path.join(words, `film-${i}.mov`), width: WIDE[0], height: 560, seconds: bars * BAR - 0.1, fit: 1900, at, y, lines: lines.map((text) => ({ text, size: 176 })),
  }));
  jobs.push({ out: path.join(words, "film-end.mov"), width: WIDE[0], height: 1000, seconds: 2 * BAR, fit: 1900, logo: 1500, stay: true, at: 21, y: 220, lines: [{ text: "COMING EARLY 2027", size: 130 }] });
  await drawWords(jobs);
  cut({
    takes, size: WIDE, clips: FILM.map(([take, second, bars]) => ({ take, second, bars })),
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
