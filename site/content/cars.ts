/** The game's cars, named as in the game. Paints, bars and exhausts are the game's own numbers
 * (game/scripts/autoload/game.gd, CARS). To rename a car, change `name` here and there. */

export type Engine = "i5" | "v6";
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
    stats: { speed: 0.83, acceleration: 0.78, grip: 0.86, drift: 0.84 },
  },
  {
    slug: "elfa_gvt", name: "Elfa GVT", engine: "v6", drive: "Front",
    line: "Wedge nose, four round lamps, sharpest handling.",
    paints: [paint("Red", "#bd101c"), paint("Dark red", "#74101f"), paint("Sky blue", "#3d7fc0"), paint("Green", "#1b5a45"), paint("Yellow", "#f3bf17"), paint("Black", "#17171b")],
    stats: { speed: 0.83, acceleration: 0.76, grip: 0.84, drift: 0.86 },
  },
  {
    slug: "fido_bravata", name: "Fido Bravata HT", engine: "i5", drive: "Front",
    line: "Light three-door with a five-cylinder howl. Grips like it has something to prove.",
    paints: [paint("Orange", "#ee7a10"), paint("Yellow", "#f5c60a"), paint("Blue", "#1d4da3"), paint("Red", "#c8141b"), paint("Green", "#2c6e4b"), paint("Grey", "#868f98")],
    stats: { speed: 0.69, acceleration: 0.64, grip: 0.92, drift: 0.78 },
  },
  {
    slug: "lanza_cappa", name: "Lanza Cappa Coupé", engine: "i5", drive: "Front",
    line: "A quiet-looking coupé with real punch. The easiest one to hang sideways.",
    paints: [paint("Navy", "#1a3580"), paint("Dark red", "#8c1226"), paint("Green", "#16513f"), paint("Blue", "#2566c6"), paint("Grey", "#79828b"), paint("Black", "#19191e")],
    stats: { speed: 0.83, acceleration: 0.73, grip: 0.8, drift: 0.9 },
  },
  {
    slug: "fido_maretta", name: "Fido Maretta Weekend Turbo", engine: "i5", drive: "Front",
    line: "The sleeper wagon. A warehouse behind the seats and a turbo in front of them.",
    paints: [paint("Dark red", "#66121e"), paint("Navy", "#1b3270"), paint("Green", "#1c5641"), paint("Red", "#c4161c"), paint("Grey", "#737c85"), paint("Black", "#18181c")],
    stats: { speed: 0.75, acceleration: 0.66, grip: 0.84, drift: 0.86 },
  },
  {
    slug: "elfa_561", name: "Elfa 561", engine: "i5", drive: "Front",
    line: "Sculpted sport sedan. The slowest car here, which makes winning in it the best story.",
    paints: [paint("Sky blue", "#3f86c9"), paint("Red", "#bd101c"), paint("Dark red", "#7c1023"), paint("Navy", "#1a2c63"), paint("Green", "#1f5f4b"), paint("Black", "#17171b")],
    stats: { speed: 0.65, acceleration: 0.53, grip: 0.85, drift: 0.85 },
  },
  {
    slug: "rino_ginevra", name: "Rino Ginevra", engine: "v6", drive: "Rear",
    line: "A show car from the sixties that somebody finally let out on the road.",
    paints: [paint("Hot red", "#e8431c"), paint("Yellow", "#f7c80e"), paint("Deep red", "#b80f18"), paint("Blue", "#2b7bbd"), paint("Green", "#3b8a3c"), paint("Silver", "#98a1aa")],
    stats: { speed: 0.75, acceleration: 0.66, grip: 0.85, drift: 0.85 },
  },
  {
    slug: "mascherati_merat", name: "Mascherati Merat S", engine: "v6", drive: "Rear",
    line: "Low wedge with flying buttresses and four tailpipes to prove it.",
    paints: [paint("Yellow", "#f4c312"), paint("Orange", "#ea6812"), paint("Red", "#c4121a"), paint("Silver", "#9aa2aa"), paint("Green", "#1d7446"), paint("Blue", "#1c4ea0")],
    stats: { speed: 0.82, acceleration: 0.75, grip: 0.83, drift: 0.87 },
  },
  {
    slug: "elfa_gvt6", name: "Elfa GVT6", engine: "v6", drive: "Rear",
    line: "The sound of the eighties, with the grip to use it.",
    paints: [paint("Grey", "#8b949d"), paint("Red", "#c4141c"), paint("Black", "#17171b"), paint("Navy", "#19316f"), paint("Brown", "#693c25"), paint("White", "#f1ebda")],
    stats: { speed: 0.7, acceleration: 0.65, grip: 0.92, drift: 0.78 },
  },
  {
    slug: "mascherati_racer", name: "Mascherati Racer", engine: "v6", drive: "Rear",
    line: "Boxy, boosted and the fastest thing in the garage.",
    paints: [paint("Red", "#c01419"), paint("Black", "#17171b"), paint("Blue", "#1b3b84"), paint("Grey", "#7f8891"), paint("Green", "#17503a"), paint("Yellow", "#f1ba10")],
    stats: { speed: 0.95, acceleration: 0.95, grip: 0.86, drift: 0.84 },
  },
  {
    slug: "elfa_zs", name: "Elfa ZS", engine: "v6", drive: "Rear",
    line: "Six square eyes and no interest in being pretty.",
    paints: [paint("Red", "#b8101a"), paint("Black", "#17171b"), paint("Yellow", "#f5c40c"), paint("Silver", "#98a0a8"), paint("Pearl", "#efeadd"), paint("Blue", "#1d4cab")],
    stats: { speed: 0.8, acceleration: 0.78, grip: 0.89, drift: 0.81 },
  },
];

export const ENGINE_NAME: Record<Engine, string> = { i5: "Five cylinders", v6: "V6" };
