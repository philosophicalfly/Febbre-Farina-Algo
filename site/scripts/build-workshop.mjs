// Turns the workshop that scripts/export-workshop.gd took out of the game into small web files:
// `node scripts/build-workshop.mjs EXPORT`.
import { readFile } from "node:fs/promises";
import path from "node:path";
import { Document, NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { meshopt, simplify, weld } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";

const [source] = process.argv.slice(2);
if (!source) throw new Error("Usage: node scripts/build-workshop.mjs EXPORT");

const PUBLIC = path.join(import.meta.dirname, "../public");
const TEXTURES = path.join(import.meta.dirname, "../../game/assets/textures");

const srgb = (v) => Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055));

/** A mesh as export-workshop.gd writes it. Colours go into 8 bits as sRGB, so that dark ones keep their steps. */
async function mesh(doc, buffer, name) {
  const bytes = await readFile(path.join(source, `${name}.bin`));
  const [points, corners] = [bytes.readUInt32LE(0), bytes.readUInt32LE(4)];
  let at = 8;
  const floats = (count) => {
    const part = new Float32Array(bytes.buffer.slice(bytes.byteOffset + at, bytes.byteOffset + at + count * 4));
    at += count * 4;
    return part;
  };
  const [position, normal, colour] = [floats(points * 3), floats(points * 3), floats(points * 4)];
  const index = new Uint32Array(bytes.buffer.slice(bytes.byteOffset + at, bytes.byteOffset + at + corners * 4));
  // Godot winds its triangles the other way round: turn each to look where its normal points
  const edge = (a, b) => [0, 1, 2].map((k) => position[index[b] * 3 + k] - position[index[a] * 3 + k]);
  for (let i = 0; i < corners; i += 3) {
    const [u, v, n] = [edge(i, i + 1), edge(i, i + 2), normal.subarray(index[i] * 3)];
    const facing = (u[1] * v[2] - u[2] * v[1]) * n[0] + (u[2] * v[0] - u[0] * v[2]) * n[1] + (u[0] * v[1] - u[1] * v[0]) * n[2];
    if (facing < 0) [index[i + 1], index[i + 2]] = [index[i + 2], index[i + 1]];
  }
  const accessor = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
  // the fourth number says what a part is made of
  const paint = Uint8Array.from(colour, (v, i) => (i % 4 === 3 ? Math.round(v * 8) : srgb(v)));
  const primitive = doc
    .createPrimitive()
    .setAttribute("POSITION", accessor("VEC3", position))
    .setAttribute("NORMAL", accessor("VEC3", normal))
    .setAttribute("COLOR_0", accessor("VEC4", paint).setNormalized(true))
    .setIndices(accessor("SCALAR", index))
    .setMaterial(doc.createMaterial(name));
  return doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(primitive));
}

await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const doc = new Document();
const buffer = doc.createBuffer();
const scene = doc.createScene();
for (const name of ["room", "roller"]) scene.addChild(await mesh(doc, buffer, name));
await doc.transform(
  weld(),
  simplify({ simplifier: MeshoptSimplifier, ratio: 0, error: 0.0004 }),
  meshopt({ encoder: MeshoptEncoder, level: "high" }),
);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder });
await io.write(path.join(PUBLIC, "models/workshop.glb"), doc);

for (const name of ["floor-dark", "wall-dark"]) await sharp(path.join(source, `${name}.png`)).webp({ quality: 80 }).toFile(path.join(PUBLIC, "world", `${name}.webp`));
await sharp(path.join(TEXTURES, "grain.png")).removeAlpha().webp({ quality: 90 }).toFile(path.join(PUBLIC, "world/grain.webp"));
