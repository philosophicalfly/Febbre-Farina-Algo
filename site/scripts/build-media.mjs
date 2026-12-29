// Turns captures of the real game (scripts/capture.gd) into the site's screenshots, share pictures
// and film: `node scripts/build-media.mjs CAPTURES` (needs ffmpeg).
import { execFileSync } from "node:child_process";
import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";

const [captures] = process.argv.slice(2);
if (!captures) throw new Error("Usage: node scripts/build-media.mjs CAPTURES");

const PUBLIC = path.join(import.meta.dirname, "../public");
const SHOTS = path.join(PUBLIC, "media/shots");
const SHARE = path.join(PUBLIC, "share");

/** The site's pictures: [folder of CAPTURES, track and mode, frame]. World Tour tracks other than the four that
 * build-assets.mjs opens stay off the site; "algo" tracks are Quick Play's, drawn by chance. */
const MOMENTS = {
  brazil: ["b", "wt_br_1_race", 1200], "brazil-drift": ["a", "wt_br_1_race", 1100],
  italy: ["a", "wt_it_3_race", 1100], "italy-drift": ["a", "wt_it_3_race", 800],
  norway: ["b", "wt_no_1_race", 600], "norway-drift": ["b", "wt_no_1_race", 800],
  japan: ["a", "wt_jp_1_race", 700], "japan-town": ["b", "wt_jp_1_race", 800],
  redwoods: ["q", "algo_770_race", 900], autumn: ["q", "algo_771_race", 900], tropical: ["q", "algo_772_race", 1000],
  "old-west": ["q", "algo_773_race", 1200], "grand-prix": ["q", "algo_774_race", 600], pine: ["q", "algo_775_race", 1200],
  "neon-beach": ["q", "algo_776_race", 600], riviera: ["q", "algo_777_race", 700],
  split: ["b", "wt_br_1_split2", 1100], four: ["b", "wt_it_3_split4", 700],
};
/** Two of the driving tips on How to play: the car, cut out of a capture. */
const TIPS = { boost: ["q", "algo_774_race", 600], wheel: ["q", "algo_775_race", 1100] };
/** The film: [folder, track, first frame], each 100 frames of 30 a second. */
const FILM = [
  ["b", "wt_br_1", 110], ["q", "algo_771", 60], ["b", "wt_no_1", 0], ["a", "wt_it_3", 35],
  ["q", "algo_772", 100], ["a", "wt_jp_1", 110], ["q", "algo_774", 80], ["q", "algo_777", 0],
];
const FILM_FRAMES = 100;

const capture = ([folder, name, frame]) => path.join(captures, folder, `${name}_${String(frame).padStart(4, "0")}.jpg`);

async function shot(source, id) {
  await sharp(source).webp({ quality: 80 }).toFile(path.join(SHOTS, `${id}.webp`));
  await sharp(source).resize(800).webp({ quality: 78 }).toFile(path.join(SHOTS, `${id}-small.webp`));
  const logo = await sharp(path.join(PUBLIC, "logo.png")).resize(560).toBuffer();
  await sharp(source)
    .resize(1200, 630, { position: "bottom" })
    .composite([{ input: logo, top: 28, left: 320 }])
    .jpeg({ quality: 82, mozjpeg: true })
    .toFile(path.join(SHARE, `${id}.jpg`));
}

function film() {
  const inputs = FILM.flatMap(([folder, track, first]) => [
    "-framerate", "30", "-start_number", String(first), "-t", String(FILM_FRAMES / 30), "-i", path.join(captures, folder, `film_${track}_race_%04d.jpg`),
  ]);
  const filter = `${FILM.map((_, i) => `[${i}]`).join("")}concat=n=${FILM.length},scale=1280:-2:flags=lanczos,format=yuv420p`;
  execFileSync("ffmpeg", [
    "-v", "error", "-y", ...inputs, "-filter_complex", filter,
    "-c:v", "libx264", "-preset", "slow", "-crf", "31", "-movflags", "+faststart", path.join(PUBLIC, "media/film.mp4"),
  ]);
}

await mkdir(SHOTS, { recursive: true });
await mkdir(SHARE, { recursive: true });
for (const [id, moment] of Object.entries(MOMENTS)) await shot(capture(moment), id);
for (const [id, moment] of Object.entries(TIPS)) {
  await sharp(capture(moment)).extract({ left: 512, top: 570, width: 896, height: 400 }).resize(560).webp({ quality: 84 }).toFile(path.join(PUBLIC, "tips", `${id}.webp`));
}
await copyFile(path.join(SHARE, "italy-drift.jpg"), path.join(SHARE, "default.jpg"));
film();
const [folder, track, first] = FILM[0];
await sharp(path.join(captures, folder, `film_${track}_race_${String(first).padStart(4, "0")}.jpg`)).resize(1280).webp({ quality: 80 }).toFile(path.join(PUBLIC, "media/film.webp"));
