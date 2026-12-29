import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { KINDS } from "./pages";

const WIDTHS = [360, 390, 768, 1024, 1440, 1920];

/** Notes what goes wrong on a page. The missing page itself answers 404, so that one does not count. */
function troubles(page: Page) {
  const found: string[] = [];
  page.on("pageerror", (e) => found.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" && !m.location().url.includes("/nowhere/")) found.push(m.text()); });
  page.on("response", (r) => { if (r.status() >= 400 && !r.url().includes("/nowhere/")) found.push(`${r.status()} ${r.url()}`); });
  return found;
}

async function scrollThrough(page: Page) {
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < height; y += 700) {
    await page.evaluate((top) => scrollTo({ top, behavior: "instant" }), y);
    await page.waitForTimeout(60);
  }
}

for (const path of KINDS) {
  test(`${path} fits every width`, async ({ page }) => {
    test.setTimeout(90_000);
    const found = troubles(page);
    for (const width of WIDTHS) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(path);
      await scrollThrough(page);
      const report = await page.evaluate(() => {
        const wide = document.documentElement.clientWidth;
        const lefts = new Set([...document.querySelectorAll("main .wrap, .footer .wrap, .header .wrap")].map((el) => {
          const box = el.getBoundingClientRect();
          const style = getComputedStyle(el);
          return [box.left + parseFloat(style.paddingLeft), wide - box.right + parseFloat(style.paddingRight)].map(Math.round).join();
        }));
        const outside = [...document.querySelectorAll("main *, footer *")].filter((el) => {
          if (el.closest(".table-scroll, .car-row, .hero, .finale, .page-head, svg, .sr-only, .stage")) return false;
          const box = el.getBoundingClientRect();
          return box.width > 0 && (box.right > wide + 1 || box.left < -1);
        });
        const clipped = [...document.querySelectorAll(".btn, h1, h2:not(.sr-only), h3")].filter((el) => el.scrollWidth > el.clientWidth + 8 && getComputedStyle(el).display !== "inline");
        return {
          scrolls: document.documentElement.scrollWidth > wide,
          margins: [...lefts],
          outside: outside.map((el) => el.outerHTML.slice(0, 90)),
          clipped: clipped.map((el) => el.outerHTML.slice(0, 90)),
          pictures: [...document.images].filter((i) => i.complete && !i.naturalWidth && i.currentSrc).map((i) => i.currentSrc),
        };
      });
      expect(report, `${width} px`).toMatchObject({ scrolls: false, outside: [], clipped: [], pictures: [] });
      expect(report.margins, `one pair of side margins at ${width} px`).toHaveLength(1);
      const [left, right] = report.margins[0].split(",").map(Number);
      expect(Math.abs(left - right)).toBeLessThanOrEqual(1);
    }
    expect(found).toEqual([]);
  });

  test(`${path} has no serious accessibility fault`, async ({ page }) => {
    for (const width of [390, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(path);
      await page.waitForTimeout(700);
      const { violations } = await new AxeBuilder({ page }).analyze();
      expect(violations.map((v) => `${v.impact} ${v.id}: ${v.nodes.slice(0, 3).map((n) => n.html.slice(0, 120)).join(" | ")}`), `${width} px`).toEqual([]);
    }
  });
}

/** The longest a page may be, in screens of a computer and of a phone. */
const LONGEST: Record<string, [number, number]> = {
  "/": [5.2, 7], "/world-tour/": [2.3, 3.2], "/garage/": [2, 2.8], "/how-to-play/": [3.7, 5.2],
  "/blog/": [2.9, 4], "/press/": [2.5, 3.6], "/download/": [2.3, 3.1], // with the steps it shows once the game is out
};
test("pages stay short", async ({ page }) => {
  for (const [i, viewport] of [{ width: 1440, height: 900 }, { width: 390, height: 844 }].entries()) {
    await page.setViewportSize(viewport);
    for (const [path, longest] of Object.entries(LONGEST)) {
      await page.goto(path);
      const height = await page.evaluate(() => document.documentElement.scrollHeight);
      expect.soft(height / viewport.height, `${path} at ${viewport.width} px`).toBeLessThanOrEqual(longest[i]);
    }
  }
});
