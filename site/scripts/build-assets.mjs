// Turns the game's own assets into small web files. Run it again after a car, a track or the globe
// changes in game/: `pnpm assets` (needs ffmpeg and uv). The output is committed, so a host never runs this.
import { execFileSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, meshopt, prune, simplify, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";

const SITE = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const REPO = path.join(SITE, "..");
const GAME = path.join(REPO, "game/assets");
const PUBLIC = path.join(SITE, "public");

// The cars the site shows, by the game's ids.
const CARS = ["fido_cupola", "fido_bravata", "elfa_gvt", "mascherati_racer", "tomatti_tiger", "cavallari_f535"];
// The others stay a secret: only their shapes reach the browser, in files without a name.
const LOCKED = {
  i5: ["lanza_cappa", "fido_maretta", "elfa_561"],
  v6: ["rino_ginevra", "mascherati_merat", "elfa_gvt6", "elfa_zs"],
  v8: ["bizarro_2000", "cavallari_f04", "mascherati_nordi", "mascherati_catorode", "lanza_256"],
};

/** Where a maker's sign sits on a nose: its lowest and highest point in metres. The site leaves it off. */
const SIGNS = { mascherati_racer: [0.59, 0.72] };
/** The same for the small pictures: bumper and grille painted over it. */
const PATCHES = {
  mascherati_racer: '<path d="M60 120L72 123V127L60 124.5Z" fill="#8f1114"/><path d="M58 103L80 105V126L58 121Z" fill="#1c1f22"/>',
};

const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });

function removeSign(doc, [low, high]) {
  const inSign = ([x, y, z]) => Math.abs(x) < 0.06 && y > low && y < high && z < -1.8;
  const body = doc.getRoot().listNodes().find((n) => n.getName() === "Body").getMesh();
  const chrome = body.listPrimitives().find((p) => p.getMaterial().getName() === "Chrome");
  const [points, indices] = [chrome.getAttribute("POSITION"), chrome.getIndices()];
  const kept = [];
  for (let i = 0; i < indices.getCount(); i += 3) {
    const corners = [0, 1, 2].map((k) => indices.getScalar(i + k));
    if (!corners.every((c) => inSign(points.getElement(c, [])))) kept.push(...corners);
  }
  indices.setArray(Uint32Array.from(kept));
}

async function cars() {
  for (const slug of CARS) {
    const doc = await io.read(path.join(GAME, "models/car", `${slug}.glb`));
    await doc.transform(dedup(), weld());
    if (SIGNS[slug]) removeSign(doc, SIGNS[slug]);
    await doc.transform(
      simplify({ simplifier: MeshoptSimplifier, ratio: 0.6, error: 0.0004 }),
      prune(),
      meshopt({ encoder: MeshoptEncoder, level: "high" }),
    );
    await io.write(path.join(PUBLIC, "models", `${slug}.glb`), doc);
    const { data: picture, info } = await sharp(path.join(GAME, "ui/cars", `${slug}.png`)).trim().toBuffer({ resolveWithObject: true });
    const patch = `<svg xmlns="http://www.w3.org/2000/svg" width="${info.width}" height="${info.height}">${PATCHES[slug] ?? ""}</svg>`;
    await sharp(picture)
      .composite([{ input: Buffer.from(patch) }])
      .webp({ quality: 88 })
      .toFile(path.join(PUBLIC, "models", `${slug}.webp`));
  }
}

async function lockedShapes() {
  for (const [engine, slugs] of Object.entries(LOCKED)) {
    for (const [i, slug] of slugs.entries()) {
      const shape = await sharp(path.join(GAME, "ui/cars", `${slug}.png`)).trim().resize(240, 112, { fit: "contain", background: "#0000" }).toBuffer();
      await sharp(shape)
        .composite([{ input: { create: { width: 1, height: 1, channels: 4, background: "#14161b" } }, tile: true, blend: "in" }])
        .webp({ quality: 88 })
        .toFile(path.join(PUBLIC, "models", `locked-${engine}-${i + 1}.webp`));
    }
  }
}

/** The red silhouettes that pull the lanes between two pages (components/wipe.tsx). */
async function silhouettes() {
  for (const slug of ["elfa_gvt", "fido_cupola", "mascherati_racer"]) {
    const shape = await sharp(path.join(GAME, "ui/cars/shapes", `${slug}_side.png`)).resize(960).ensureAlpha().toBuffer();
    await sharp(shape)
      .composite([{ input: { create: { width: 1, height: 1, channels: 4, background: "#e3141c" } }, tile: true, blend: "in" }])
      .webp({ quality: 88 })
      .toFile(path.join(PUBLIC, "models", `${slug}-side.webp`));
  }
}

/** What stands and hangs around the road of the home page's 3D scene. */
async function scenery() {
  const raw = path.join(tmpdir(), "febbre-scenery.glb");
  execFileSync("uv", ["run", "-q", "--with", "numpy", "python", path.join(SITE, "scripts/export-scenery.py"), raw]);
  const doc = await io.read(raw);
  await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "high" }));
  await io.write(path.join(PUBLIC, "models/scenery.glb"), doc);
  // masks, not pictures: a lossy file would fray their edges
  for (const [source, target] of [["clouds_few", "sky-clouds"], ["islands", "sky-range"]]) {
    await sharp(path.join(GAME, "textures/sky", `${source}.png`)).resize(2048).webp({ lossless: true }).toFile(path.join(PUBLIC, "world", `${target}.webp`));
  }
  await sharp(path.join(GAME, "textures/roads/asphalt.png")).extractChannel("red").webp({ quality: 70 }).toFile(path.join(PUBLIC, "world/asphalt.webp"));
}

async function globe() {
  const world = path.join(GAME, "world");
  await sharp(path.join(world, "earth.png")).resize(4096).webp({ quality: 82 }).toFile(path.join(PUBLIC, "world/earth.webp"));
  await sharp(path.join(world, "clouds.png")).resize(2048).webp({ quality: 80 }).toFile(path.join(PUBLIC, "world/clouds.webp"));
  await sharp(path.join(world, "ids.png")).webp({ lossless: true }).toFile(path.join(PUBLIC, "world/ids.webp"));
}

/** What the site shows of the World Tour: one track in each of four countries. The others stay a secret,
 * so not even their names may reach the browser. */
const OPEN = ["wt_br_1", "wt_it_3", "wt_no_1", "wt_jp_1"];

async function worldTour() {
  const { countries } = JSON.parse(await readFile(path.join(GAME, "world/globe.json"), "utf8"));
  const open = [];
  const locked = [];
  for (const [i, { code, name, lat, lon }] of countries.entries()) {
    const id = OPEN.find((track) => track.startsWith(`wt_${code}_`));
    const pin = { onMap: i + 1, lat, lon }; // onMap: the country's number in ids.png
    if (!id) {
      locked.push(pin);
      continue;
    }
    const { card, road } = JSON.parse(await readFile(path.join(GAME, "world/tracks", `${id}.json`), "utf8"));
    open.push({ ...pin, slug: name.toLowerCase(), name, track: card.name, laps: card.laps, km: Math.round(road.length / 100) / 10 });
  }
  await writeFile(path.join(SITE, "content/world.json"), JSON.stringify({ open, locked }, null, 1) + "\n");
}

function sound(source, target, ...options) {
  execFileSync("ffmpeg", ["-v", "error", "-y", "-i", path.join(GAME, "audio", source), "-map_metadata", "-1", ...options, path.join(PUBLIC, "audio", target)]);
}

function sounds() {
  for (const song of ["rising_speed", "turbo_sunrise", "midnight_highway"]) {
    sound(`music/${song}.mp3`, `${song.replace("_", "-")}.mp3`, "-vn", "-b:a", "112k");
  }
}

/** The engines' loops for lib/engine-sound.ts, every engine in one file. A loop fills its slot and goes on into the
 * next round, so it can be played from `margin` on without the gap an mp3 has at its ends. */
async function engines() {
  const RATE = 44100;
  const layout = { slot: 2.5, margin: 0.1, whistle: 0, engines: {} };
  const samples = async (file) => {
    const wav = await readFile(path.join(GAME, "audio/engine", file));
    const data = wav.indexOf("data") + 8; // 16 bit, one channel
    return wav.subarray(data, data + wav.readUInt32LE(data - 4));
  };
  const slot = (loop) => Buffer.concat([loop, loop]).subarray(0, layout.slot * RATE * 2);
  const pack = (name, parts) =>
    execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "s16le", "-ar", `${RATE}`, "-ac", "1", "-i", "-", "-b:a", "96k", path.join(PUBLIC, "audio", `${name}.mp3`)], { input: Buffer.concat(parts) });
  for (const engine of ["i5", "v6", "v8"]) {
    const { idle, on, off } = JSON.parse(await readFile(path.join(GAME, "audio/engine", engine, "engine_loops.json"), "utf8"));
    const sets = { on: Object.values(on), off: [idle, ...Object.values(off)] };
    const loops = [...sets.on, ...sets.off];
    pack(engine, (await Promise.all(loops.map(({ file }) => samples(`${engine}/${file}`)))).map(slot));
    const facts = ({ rpm, samples: length }) => ({ rpm: Math.round(rpm), length: length / RATE });
    layout.engines[engine] = { on: sets.on.map(facts), off: sets.off.map(facts) };
  }
  const whistle = await samples("turbo_whistle.wav");
  layout.whistle = whistle.length / 2 / RATE;
  pack("turbo", [slot(whistle), await samples("bov_1.wav")]);
  await writeFile(path.join(SITE, "content/engines.json"), JSON.stringify(layout, null, 1) + "\n");
}

async function pictures() {
  await sharp(path.join(GAME, "ui/logo.png")).trim().webp({ quality: 92 }).toFile(path.join(PUBLIC, "logo.webp"));
  await sharp(path.join(GAME, "ui/logo.png")).trim().png({ palette: true }).toFile(path.join(PUBLIC, "logo.png"));
  for (const tip of ["sign_white", "sign_yellow", "drift"]) {
    await sharp(path.join(GAME, "ui/tips", `${tip}.jpg`)).webp({ quality: 84 }).toFile(path.join(PUBLIC, "tips", `${tip.replace("_", "-")}.webp`));
  }
}

for (const dir of ["models", "world", "audio", "tips"]) await mkdir(path.join(PUBLIC, dir), { recursive: true });
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
await cars();
await lockedShapes();
await silhouettes();
await scenery();
await globe();
await worldTour();
sounds();
await engines();
await pictures();
