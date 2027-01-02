import { expect, test } from "@playwright/test";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { FILES, OUT, PAGES } from "./pages";

const read = (page: string) => readFileSync(path.join(OUT, page, "index.html"), "utf8");
const all = (html: string, pattern: RegExp) => [...html.matchAll(pattern)].map((m) => m[1]);

// Cars go under made-up names only: no maker, no model, in a text, a file name or a 3D model.
const NAMES =
  /\b(fiat|alfa|lancia|maserati|ferrari|lamborghini|diablo|bugatti|pagani|zonda|cizeta|testarossa|pininfarina|bertone|zagato|italdesign|giugiaro|gtv6?|busso|kappa|marea|merak|bravo)\b/i;

test("no car maker or model is named", () => {
  const hits = FILES.flatMap((file) => {
    if (NAMES.test(file)) return [file];
    if (!/\.(html|js|css|json|txt|xml|svg|webmanifest|glb)$/.test(file)) return [];
    // of a 3D model only the readable part, its JSON
    const bytes = readFileSync(path.join(OUT, file));
    const text = file.endsWith(".glb") ? bytes.toString("latin1", 20, 20 + bytes.readUInt32LE(12)) : bytes.toString("utf8");
    // program files are full of short symbols, so only the names nothing else uses count there
    const hit = file.endsWith(".js") ? /\b(fiat|alfa romeo|lancia|maserati|lamborghini|bugatti|pagani|cizeta|pininfarina|bertone|zagato)\b/i.exec(text) : NAMES.exec(text);
    return hit ? [`${file}: ${text.slice(Math.max(0, hit.index - 30), hit.index + 40)}`] : [];
  });
  expect(hits).toEqual([]);
});

test("the World Tour's locked countries and tracks stay a secret", () => {
  const world = path.join(OUT, "../../game/assets/world");
  const shown = readFileSync(path.join(OUT, "../content/world.json"), "utf8");
  const countries: { name: string }[] = JSON.parse(readFileSync(path.join(world, "globe.json"), "utf8")).countries;
  const tracks = readdirSync(path.join(world, "tracks")).filter((f) => /^wt_.._\d\.json$/.test(f));
  const names = [...countries.map((c) => c.name), ...tracks.map((f) => JSON.parse(readFileSync(path.join(world, "tracks", f), "utf8")).card.name as string)];
  const secret = names.filter((name) => !shown.includes(`"${name}"`));
  expect(secret.length).toBeGreaterThan(70);
  const hits = FILES.filter((f) => /\.(html|js|json|txt|xml)$/.test(f)).flatMap((file) => {
    const text = readFileSync(path.join(OUT, file), "utf8");
    return secret.filter((name) => text.includes(name)).map((name) => `${file}: ${name}`);
  });
  expect(hits).toEqual([]);
});

test("the locked cars stay a secret", () => {
  const game = readFileSync(path.join(OUT, "../../game/scripts/autoload/game.gd"), "utf8");
  const shown = readFileSync(path.join(OUT, "../content/cars.ts"), "utf8");
  const cars = [...game.matchAll(/^\t\t"id": "(\w+)",[\s\S]*?"name": "(.*?)",\n\t\t"engine": "(\w+)"/gm)];
  const secret = cars.filter(([, id]) => !shown.includes(`"${id}"`));
  for (const engine of ["i5", "v6", "v8", "v12"]) {
    expect(shown).toContain(`${engine}: ${secret.filter((car) => car[3] === engine).length}`);
  }
  const hits = FILES.flatMap((file) => {
    const text = /\.(html|js|json|txt|xml)$/.test(file) ? readFileSync(path.join(OUT, file), "utf8") : "";
    return secret.filter(([, id, name]) => `${file} ${text}`.includes(id) || text.includes(name)).map(([, id]) => `${file}: ${id}`);
  });
  expect(hits).toEqual([]);
});

test("the hidden blog leaves no trace on the site", () => {
  expect(FILES.filter((f) => /blog|feed\.xml/.test(f))).toEqual([]);
  expect(FILES.filter((f) => /\.(html|js|txt|xml)$/.test(f) && /\/blog\/|feed\.xml/.test(readFileSync(path.join(OUT, f), "utf8")))).toEqual([]);
});

test("each page has its own title, description and one h1", () => {
  const seen = new Map<string, string>();
  for (const page of PAGES) {
    const html = read(page);
    const [title] = all(html, /<title>(.*?)<\/title>/g);
    const [description] = all(html, /<meta name="description" content="(.*?)"/g);
    expect(title, page).toBeTruthy();
    expect(title.length, `${page} title`).toBeLessThanOrEqual(80);
    expect(description?.length, `${page} description`).toBeGreaterThan(40);
    expect(description.length, `${page} description`).toBeLessThanOrEqual(170);
    expect(all(html, /(<h1)/g), page).toHaveLength(1);
    for (const text of [title, description]) {
      expect(seen.get(text), `${page} repeats "${text}"`).toBeUndefined();
      seen.set(text, page);
    }
  }
});

test("canonical addresses, share pictures and structured data are sound", () => {
  for (const page of PAGES) {
    const html = read(page);
    const [canonical] = all(html, /<link rel="canonical" href="(.*?)"/g);
    expect(new URL(canonical).pathname, page).toBe(page);
    const [picture] = all(html, /<meta property="og:image" content="(.*?)"/g);
    expect(existsSync(path.join(OUT, new URL(picture).pathname)), `${page} ${picture}`).toBe(true);
    for (const json of all(html, /<script type="application\/ld\+json">(.*?)<\/script>/gs)) expect(JSON.parse(json)["@type"], page).toBeTruthy();
  }
});

test("every link and file on the site exists", () => {
  const broken = PAGES.flatMap((page) => {
    const html = read(page);
    const own = [...all(html, /(?:href|src|poster)="(\/[^"]*)"/g), ...all(html, /srcSet="([^"]*)"/g).flatMap((set) => set.split(", ").map((s) => s.split(" ")[0]))];
    return own.flatMap((link) => {
      const [file, id] = link.split("?")[0].split("#");
      const target = path.join(OUT, file);
      if (!existsSync(file.endsWith("/") ? path.join(target, "index.html") : target)) return [`${page}: ${link}`];
      return id && !read(file).includes(`id="${id}"`) ? [`${page}: ${link}`] : [];
    });
  });
  expect(broken).toEqual([]);
});

test("the sitemap lists every page and nothing else", () => {
  const listed = all(readFileSync(path.join(OUT, "sitemap.xml"), "utf8"), /<loc>(.*?)<\/loc>/g).map((url) => new URL(url).pathname);
  expect(listed.sort()).toEqual([...PAGES].sort());
});

test("the text is in the page without JavaScript", () => {
  expect(read("/")).toContain("You start sixteenth");
  expect(read("/world-tour/")).toContain("Matera");
  expect(read("/how-to-play/")).toContain("Is there online multiplayer?");
  expect(read("/garage/")).toContain("Mascherati Racer");
  expect(read("/garage/")).toContain("5 more locked");
});

test("both hosts send the same security headers", () => {
  const { headers } = JSON.parse(readFileSync(path.join(OUT, "../vercel.json"), "utf8"));
  const netlify = readFileSync(path.join(OUT, "../netlify.toml"), "utf8");
  for (const { key, value } of headers[0].headers) expect(netlify).toContain(`${key} = "${value}"`);
});
