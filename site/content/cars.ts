/** The cars the site shows, two for each engine, named as in the game. Paints, bars and exhausts are the game's own numbers
 * (game/scripts/autoload/game.gd, CARS). To rename a car, change `name` here and there. */

export type Engine = "i5" | "v6" | "v8" | "v12";
export type Car = {
  slug: string;
  name: string;
  engine: Engine;
  drive: "Front" | "Rear";
  line: string;
  paints: { name: string; hex: string }[];
  /** 0 to 1, as the bars in the game's garage */
  stats: { speed: number; acceleration: number; grip: number; drift: number };
};

const paint = (name: string, hex: string) => ({ name, hex });

export const CARS: Car[] = [
  {
    slug: "fido_cupola", name: "Fido Cupola", engine: "i5", drive: "Front",
    line: "Slashed arches, twin round tail lamps. The flagship, and the car on the title screen.",
    paints: [paint("Blue", "#1b3fa6"), paint("Yellow", "#f4c20d"), paint("Red", "#cf1420"), paint("Green", "#14593f"), paint("Grey", "#5b636d"), paint("Black", "#17171b")],
    stats: { speed: 0.61, acceleration: 0.71, grip: 0.86, drift: 0.84 },
  },
  {
    slug: "fido_bravata", name: "Fido Bravata HT", engine: "i5", drive: "Front",
    line: "Light three-door with a five-cylinder howl. Grips like it has something to prove.",
    paints: [paint("Orange", "#ee7a10"), paint("Yellow", "#f5c60a"), paint("Blue", "#1d4da3"), paint("Red", "#c8141b"), paint("Green", "#2c6e4b"), paint("Grey", "#868f98")],
    stats: { speed: 0.48, acceleration: 0.53, grip: 0.92, drift: 0.78 },
  },
  {
    slug: "elfa_gvt", name: "Elfa GVT", engine: "v6", drive: "Front",
    line: "Wedge nose, four round lamps, sharpest handling.",
    paints: [paint("Red", "#bd101c"), paint("Dark red", "#74101f"), paint("Sky blue", "#3d7fc0"), paint("Green", "#1b5a45"), paint("Yellow", "#f3bf17"), paint("Black", "#17171b")],
    stats: { speed: 0.61, acceleration: 0.68, grip: 0.84, drift: 0.86 },
  },
  {
    slug: "mascherati_racer", name: "Mascherati Racer", engine: "v6", drive: "Rear",
    line: "Boxy, boosted and the quickest V6 here.",
    paints: [paint("Red", "#c01419"), paint("Black", "#17171b"), paint("Blue", "#1b3b84"), paint("Grey", "#7f8891"), paint("Green", "#17503a"), paint("Yellow", "#f1ba10")],
    stats: { speed: 0.64, acceleration: 0.75, grip: 0.86, drift: 0.84 },
  },
  {
    slug: "tomatti_tiger", name: "Tomatti Tiger", engine: "v8", drive: "Rear",
    line: "A big-hearted wedge with a hoop on its tail.",
    paints: [paint("Tiger orange", "#ef6a12"), paint("Yellow", "#f5d00c"), paint("Red", "#c8141c"), paint("Graphite", "#2b2a30"), paint("Blue", "#1b57a8"), paint("White", "#eceae2")],
    stats: { speed: 0.76, acceleration: 0.79, grip: 0.84, drift: 0.88 },
  },
  {
    slug: "cavallari_f535", name: "Cavallari F535", engine: "v8", drive: "Rear",
    line: "Five valves a cylinder, and it sings all the way up.",
    paints: [paint("Yellow", "#f6cd0a"), paint("Red", "#c8101a"), paint("Light blue", "#5a86b4"), paint("Black", "#16161a"), paint("Silver", "#a3abb2"), paint("Green", "#0f5238")],
    stats: { speed: 0.81, acceleration: 0.84, grip: 0.94, drift: 0.8 },
  },
  {
    slug: "cavallari_256", name: "Cavallari 256", engine: "v12", drive: "Rear",
    line: "Wide hips, combed flanks and twelve flat cylinders behind your ears.",
    paints: [paint("Red", "#c8121a"), paint("Yellow", "#f3c60b"), paint("Black", "#16161a"), paint("White", "#e9e6dd"), paint("Blue", "#1d3f8a"), paint("Silver", "#8c949c")],
    stats: { speed: 0.88, acceleration: 0.91, grip: 0.9, drift: 0.84 },
  },
  {
    slug: "lataura_devil", name: "Lataura Devil", engine: "v12", drive: "Rear",
    line: "Doors to the sky, manners to hell.",
    paints: [paint("Purple", "#4a1f86"), paint("Yellow", "#f6c90c"), paint("Red", "#c9141b"), paint("Black", "#141417"), paint("Green", "#1f7a45"), paint("White", "#dcdcd6")],
    stats: { speed: 0.91, acceleration: 0.93, grip: 0.88, drift: 0.88 },
  },
];

export const ENGINE_NAME: Record<Engine, string> = { i5: "5 cylinders", v6: "6 cylinders", v8: "V8", v12: "12+ cylinders" };

/** How many more the game has. The site shows only their shapes (`lockedShapes` in scripts/build-assets.mjs). */
export const LOCKED: Record<Engine, number> = { i5: 3, v6: 4, v8: 5, v12: 4 };
