// Photographs the 3D scenes of the running site (`pnpm build && pnpm start`) for the pictures that
// stand in for them until they load: `node scripts/build-stills.mjs`.
import { chromium } from "@playwright/test";
import path from "node:path";
import sharp from "sharp";

const MEDIA = path.join(import.meta.dirname, "../public/media");
const STILLS = [
  { file: "hero", scene: ".hero-picture", viewport: { width: 1920, height: 1092 }, quality: 76 },
  { file: "hero-tall", scene: ".hero-picture", viewport: { width: 480, height: 904 }, scale: 2, quality: 74 },
  { file: "globe", scene: ".world-globe", viewport: { width: 1440, height: 900 }, scale: 1.5, quality: 82 },
];

const browser = await chromium.launch({ channel: "chromium", args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
for (const { file, scene, viewport, scale = 1, quality } of STILLS) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: scale });
  await page.goto("http://localhost:4173/");
  await page.locator(scene).scrollIntoViewIfNeeded();
  await page.locator(`${scene} .stage-ready`).waitFor();
  // only the drawing, on nothing
  await page.addStyleTag({ content: `* { background: none !important; } .header, .hero-text, .still, ${scene} picture { visibility: hidden !important; }` });
  await page.waitForTimeout(1000);
  const picture = await page.locator(scene).screenshot({ omitBackground: true });
  await sharp(picture).webp({ quality }).toFile(path.join(MEDIA, `${file}.webp`));
}
await browser.close();
