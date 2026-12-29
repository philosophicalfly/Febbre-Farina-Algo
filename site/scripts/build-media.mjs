// Turns captures of the real game (scripts/capture.gd) into the site's screenshots, share pictures
// and film: `node scripts/build-media.mjs CAPTURES`, or `... CAPTURES film` for the film alone (needs ffmpeg).
import { execFileSync } from "node:child_process";
import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";

const [captures, only] = process.argv.slice(2);
if (!captures) throw new Error("Usage: node scripts/build-media.mjs CAPTURES [film]");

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
/** The film, cut on the bars of its song: [take in CAPTURES/film, second it starts at, bars]. "cine" takes are the
 * menu's film cameras, "film" takes what the player sees. */
const FILM = [
  // the intro
  ["cine_wt_br_1_race", 7, 1], ["cine_wt_no_1_race", 1, 1], ["cine_wt_jp_1_race", 19.6, 1], ["cine_algo_52120668_race", 4.4, 1],
  // the tune comes in, on "GO!"
  ["film_wt_br_1_race", 0, 1], ["film_wt_jp_1_race", 4.6, 1],
  ["cine_wt_it_3_race", 1.4, 0.5], ["cine_algo_52120666_race", 1.4, 0.5], ["film_wt_it_3_race", 6.4, 1],
  ["film_wt_no_1_race", 4.5, 1], ["cine_wt_it_3_race", 22, 1], ["film_algo_52120669_race", 4.2, 1], ["film_wt_it_3_split4", 21, 1],
  // the way home
  ["film_algo_52120661_race", 5.5, 1], ["cine_wt_jp_1_race", 4.7, 0.5], ["cine_algo_52120668_race", 10.2, 0.5],
  ["film_algo_52120664_race", 4.3, 1], ["cine_algo_52120664_race", 11, 0.5], ["cine_algo_52120662_race", 5, 0.5],
  ["film_algo_52120666_race", 16.6, 1], ["film_wt_br_1_race", 17.8, 1], ["cine_wt_br_1_race", 19, 1],
  // the last chord, under the logo
  ["cine_wt_no_1_race", 6, 2],
];
const POSTER = "cine_wt_no_1_race_0042.jpg";
const FPS = 30;
/** Rising Speed: its intro and first tune, then straight to its ending: [first bar, bars]. */
const SONG = path.join(import.meta.dirname, "../../game/assets/audio/music/rising_speed.mp3");
const SONG_PARTS = [[0, 12], [66, 9]];
const BAR = 240 / 140; // seconds, at 140 beats a minute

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
  let bar = 0;
  const inputs = FILM.flatMap(([take, second, bars]) => {
    const first = Math.round(bar * BAR * FPS);
    bar += bars;
    const frames = Math.round(bar * BAR * FPS) - first; // counted from the song's start, so the cuts never drift off it
    return ["-framerate", `${FPS}`, "-start_number", `${Math.round(second * FPS)}`, "-t", `${frames / FPS}`, "-i", path.join(captures, "film", `${take}_%04d.jpg`)];
  });
  const logo = FILM.length, song = logo + 1; // the inputs after the takes
  const end = bar * BAR;
  const lastTake = end - FILM.at(-1)[2] * BAR;
  const filter = [
    `${FILM.map((_, i) => `[${i}]`).join("")}concat=n=${FILM.length}[cut]`,
    `[${logo}]scale=1100:-1,format=rgba,fade=in:st=${lastTake + 0.3}:d=0.4:alpha=1[logo]`,
    `[cut][logo]overlay=(W-w)/2:(H-h)/2:shortest=1,fade=out:st=${end - 0.4}:d=0.4,format=yuv420p[picture]`,
    ...SONG_PARTS.map(([first, bars], i) => `[${song}]atrim=${first * BAR}:${(first + bars) * BAR},asetpts=PTS-STARTPTS[part${i}]`),
    `${SONG_PARTS.map((_, i) => `[part${i}]`).join("")}concat=n=${SONG_PARTS.length}:v=0:a=1,volume=-4dB,afade=out:st=${end - 0.8}:d=0.8[sound]`,
  ].join(";");
  execFileSync("ffmpeg", [
    "-v", "error", "-y", ...inputs, "-loop", "1", "-framerate", `${FPS}`, "-i", path.join(PUBLIC, "logo.png"), "-i", SONG,
    "-filter_complex", filter, "-map", "[picture]", "-map", "[sound]",
    "-c:v", "libx264", "-preset", "slower", "-crf", "33", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", path.join(PUBLIC, "media/film.mp4"),
  ]);
}

async function pictures() {
  await mkdir(SHOTS, { recursive: true });
  await mkdir(SHARE, { recursive: true });
  for (const [id, moment] of Object.entries(MOMENTS)) await shot(capture(moment), id);
  for (const [id, moment] of Object.entries(TIPS)) {
    await sharp(capture(moment)).extract({ left: 512, top: 570, width: 896, height: 400 }).resize(560).webp({ quality: 84 }).toFile(path.join(PUBLIC, "tips", `${id}.webp`));
  }
  await copyFile(path.join(SHARE, "italy-drift.jpg"), path.join(SHARE, "default.jpg"));
}

if (only !== "film") await pictures();
film();
await sharp(path.join(captures, "film", POSTER)).resize(1280).webp({ quality: 80 }).toFile(path.join(PUBLIC, "media/film.webp"));
