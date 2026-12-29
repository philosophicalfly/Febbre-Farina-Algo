import { readdirSync } from "node:fs";
import path from "node:path";

export const OUT = path.join(__dirname, "../out");

export const FILES = readdirSync(OUT, { recursive: true, withFileTypes: true })
  .filter((f) => f.isFile())
  .map((f) => path.relative(OUT, path.join(f.parentPath, f.name)));

/** Every page of the site, as its address. */
export const PAGES = FILES.filter((f) => f.endsWith("index.html") && !f.startsWith("_") && !f.startsWith("404")).map((f) => `/${f.slice(0, -"index.html".length)}`);

/** One page of each kind. */
export const KINDS = [
  "/", "/world-tour/", "/garage/", "/how-to-play/", "/blog/", "/blog/driving/", "/blog/kick-drum-only/",
  "/download/", "/press/", "/privacy/", "/nowhere/",
];
