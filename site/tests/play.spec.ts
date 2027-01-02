import { chromium, expect, test } from "@playwright/test";

test("the garage changes car and paint, and revs", async ({ page }) => {
  await page.goto("/garage/");
  await expect(page.locator(".garage-view .stage-ready")).toBeVisible();
  await page.getByRole("button", { name: "Next car" }).click();
  await expect(page.getByRole("heading", { name: "Fido Bravata HT", exact: true })).toBeVisible();
  const sound = page.waitForResponse(/v6\.mp3/);
  await page.getByRole("button", { name: "Mascherati Racer" }).click();
  await page.locator(".paints label").nth(3).click();
  await expect(page.getByText("Paint: Grey")).toBeVisible();
  await page.getByRole("button", { name: "Hold to rev it" }).focus();
  await page.keyboard.down("Space");
  await sound;
  await page.keyboard.up("Space");
  const v8 = page.waitForResponse(/v8\.mp3/);
  await page.getByRole("button", { name: "Cavallari F535" }).click();
  await expect(page.getByRole("heading", { name: "Cavallari F535", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Hold to rev it" }).focus();
  await page.keyboard.down("Space");
  await v8;
  await page.keyboard.up("Space");
  const v12 = page.waitForResponse(/v12\.mp3/);
  await page.getByRole("button", { name: "Cavallari 256" }).click();
  await page.getByRole("button", { name: "Hold to rev it" }).focus();
  await page.keyboard.down("Space");
  await v12;
  await page.keyboard.up("Space");
});

test("a car chosen while the last one's engine loads is the one that is heard", async ({ page }) => {
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    const started = ((window as unknown as { started: number[] }).started = []) as number[];
    AudioBufferSourceNode.prototype.start = function (this: AudioBufferSourceNode, ...at) {
      if (this.loop) started.push(this.playbackRate.value);
      return start.apply(this, at);
    };
  });
  const heard = () => page.evaluate(() => (window as unknown as { started: number[] }).started.length);
  let release = () => {};
  const held = new Promise<void>((resolve) => { release = resolve; });
  await page.route("**/audio/i5.mp3", async (route) => { await held; await route.continue(); });
  await page.goto("/garage/");
  const rev = page.getByRole("button", { name: "Hold to rev it" });
  await rev.focus();
  await page.keyboard.down("Space");
  await page.keyboard.up("Space");
  await page.getByRole("button", { name: "Tomatti Tiger" }).click();
  const arrived = page.waitForResponse(/i5\.mp3/);
  release();
  await arrived;
  await page.waitForTimeout(600);
  const stale = await heard(); // it may be built, but is stopped again
  await rev.focus();
  await page.keyboard.down("Space");
  await expect.poll(heard).toBe(stale + 16); // eight under throttle, eight off it, and no turbo
  await page.keyboard.up("Space");
});

test("the start answers to the revs", async ({ page }) => {
  await page.goto("/how-to-play/");
  await page.getByRole("button", { name: "Start the lights" }).click();
  await expect(page.getByText("Plain start")).toBeVisible({ timeout: 5000 });
  await page.getByRole("button", { name: "Hold to rev" }).focus();
  await page.keyboard.down("Space");
  await page.getByRole("button", { name: "Go again" }).dispatchEvent("click");
  await expect(page.getByText("Wheelspin")).toBeVisible({ timeout: 5000 });
  await page.keyboard.up("Space");
});

test("the globe follows the card", async ({ page }) => {
  await page.goto("/world-tour/");
  await expect(page.locator(".world-globe .stage-ready")).toBeVisible();
  await page.getByRole("button", { name: "Next country" }).click();
  await expect(page.locator(".picker-title h3")).not.toHaveText("Brazil");
  await page.getByRole("button", { name: "Norway" }).click();
  await expect(page.getByRole("heading", { name: "Reine, Lofoten" })).toBeVisible();
});

test("a locked country keeps its name to itself", async ({ page }) => {
  await page.goto("/world-tour/");
  const globe = page.locator(".world-globe");
  await expect(globe.locator(".stage-ready")).toBeVisible();
  await page.waitForTimeout(1200); // the globe turns to Brazil
  const { width, height } = (await globe.boundingBox())!;
  await globe.click({ position: { x: width * 0.396, y: height * 0.55 } }); // the padlock west of Brazil
  await expect(page.locator(".picker-title h3")).toHaveText("Locked");
  await page.getByRole("button", { name: "Next country" }).click();
  await expect(page.locator(".picker-title h3")).toHaveText("Brazil");
});

test("every screen gets a film of its own size", async ({ browser, request }) => {
  for (const [width, deviceScaleFactor, name] of [[390, 3, "film-small"], [1280, 1, "film"], [1440, 2, "film-av1"]] as const) {
    const page = await browser.newPage({ viewport: { width, height: 800 }, deviceScaleFactor });
    await page.goto("/");
    await page.locator(".film").scrollIntoViewIfNeeded();
    await expect.poll(() => page.locator(".film video").evaluate((el: HTMLVideoElement) => el.currentSrc)).toContain(`/media/${name}.mp4`);
    const size = Number((await request.head(`/media/${name}.mp4`)).headers()["content-length"]);
    expect(size).toBeLessThan((name === "film-small" ? 7 : 16) * 1e6);
    await page.close();
  }
});

test("the film's button sits in the middle and answers to mouse, finger and keyboard", async ({ browser }) => {
  const page = await browser.newPage({ hasTouch: true });
  await page.goto("/");
  const film = page.locator(".film");
  const button = film.locator(".film-button");
  await film.scrollIntoViewIfNeeded();
  const muted = () => film.locator("video").evaluate((el: HTMLVideoElement) => el.muted);
  await expect(button).toHaveAccessibleName("Play the film with sound"); // it starts by itself, silent
  expect(await muted()).toBe(true);
  await button.click();
  await expect(button).toHaveAccessibleName("Pause the film");
  expect(await muted()).toBe(false);
  await button.click();
  await expect(button).toHaveAccessibleName("Play the film");
  const [picture, sign] = [(await film.boundingBox())!, (await button.locator("span").boundingBox())!];
  expect(Math.abs(picture.x + picture.width / 2 - sign.x - sign.width / 2)).toBeLessThan(2);
  expect(Math.abs(picture.y + picture.height / 2 - sign.y - sign.height / 2)).toBeLessThan(2);
  await button.tap();
  await expect(button).toHaveAccessibleName("Pause the film");
  await button.press("Enter");
  await expect(button).toHaveAccessibleName("Play the film");
  await page.close();
});

test("the link to the film plays it with sound", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: "Watch the film" }).click();
  await expect(page.locator(".film-button")).toHaveAccessibleName("Pause the film");
  expect(await page.locator(".film video").evaluate((el: HTMLVideoElement) => el.muted)).toBe(false);
});

test("the jump bar stays in view and marks the part being read", async ({ page }) => {
  await page.goto("/how-to-play/");
  const bar = page.getByRole("navigation", { name: "On this page" });
  await expect(bar.locator("[aria-current]")).toHaveText("Start");
  for (const part of ["Questions", "Controls", "Driving"]) {
    await bar.getByRole("link", { name: part }).click();
    await expect(bar.locator("[aria-current]")).toHaveText(part);
    await expect(bar).toBeInViewport({ ratio: 1 });
    await expect(page.getByRole("heading", { level: 2, name: part })).toBeInViewport({ ratio: 1 });
  }
  await page.evaluate(() => scrollTo({ top: 0, behavior: "instant" }));
  await expect(bar.locator("[aria-current]")).toHaveText("Start");
});

test("one question opens at a time", async ({ page }) => {
  await page.goto("/how-to-play/");
  const questions = page.locator(".faq details");
  await questions.nth(1).locator("summary").click();
  await questions.nth(2).locator("summary").click();
  await expect(page.locator(".faq details[open]")).toHaveCount(1);
  await expect(questions.nth(2).locator("p")).toBeVisible();
});

test("the radio plays and changes the song", async ({ page }) => {
  await page.goto("/");
  await page.locator(".radio-play").click();
  await expect(page.locator(".radio-play")).toHaveAccessibleName("Pause");
  await page.getByRole("button", { name: "Next song" }).click();
  await expect(page.locator(".radio-display strong")).toHaveText("Turbo Sunrise");
  await expect(page.locator(".radio-play")).toHaveAccessibleName("Pause");
});

test("the phone menu opens, closes with Escape and leads on", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const button = page.getByRole("button", { name: "Menu" });
  await button.click();
  await expect(page.locator(".menu")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator(".menu")).toBeHidden();
  await button.click();
  await page.locator(".menu").getByRole("link", { name: "Garage" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Garage" })).toBeVisible();
  await expect(page.locator(".menu")).toBeHidden();
});

test("with reduced motion the road is a picture and the film waits", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.locator(".film").scrollIntoViewIfNeeded();
  await page.waitForTimeout(800);
  await expect(page.locator(".hero canvas")).toHaveCount(0);
  await expect(page.locator(".film-button")).toHaveAccessibleName("Play the film");
  await expect(page.locator(".wipe")).toBeHidden();
});

test("three cars sweep the page away and bring the next one", async ({ page }) => {
  await page.goto("/");
  const wipe = page.locator(".wipe");
  await expect(wipe).toBeHidden();
  await page.locator(".menu").getByRole("link", { name: "Garage" }).click();
  await expect(wipe).toBeVisible();
  const lanes = await wipe.locator("div").evaluateAll((all) => all.map((lane) => lane.getAnimations()[0].effect!.getComputedTiming().duration));
  expect(lanes).toEqual([420, 420, 420]);
  expect(new URL(page.url()).pathname).toBe("/"); // it changes once the screen is covered
  await expect(page).toHaveURL(/\/garage\/$/);
  await expect(wipe).toBeHidden();
  await page.goBack();
  await expect(page).toHaveURL(/\/$/);
  await expect(wipe).toBeHidden();
  await page.getByRole("link", { name: "How it makes them" }).click();
  await expect(page).toHaveURL(/\/download\/#tracks$/);
  await expect(page.getByRole("heading", { name: "Endless tracks, no AI" })).toBeInViewport();
});

test("a link to a part of the page scrolls there smoothly", async ({ page }) => {
  await page.goto("/how-to-play/");
  await page.locator(".jump").getByRole("link", { name: "Questions" }).click();
  const start = await page.evaluate(() => scrollY);
  await expect(page.getByRole("heading", { level: 2, name: "Questions" })).toBeInViewport();
  expect(await page.evaluate(() => scrollY)).toBeGreaterThan(start + 100); // still on its way at first
});

test("without WebGL the pictures stay", async ({ baseURL }) => {
  const browser = await chromium.launch({ args: ["--disable-gpu", "--disable-3d-apis"] });
  const page = await browser.newPage();
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  for (const [path, picture] of [["/", ".hero-picture img"], ["/garage/", ".car-still"], ["/world-tour/", ".world-globe .still"]]) {
    await page.goto(baseURL + path);
    await page.waitForTimeout(800);
    await expect(page.locator("canvas")).toHaveCount(0);
    await expect(page.locator(picture)).toBeVisible();
  }
  expect(errors).toEqual([]);
  await browser.close();
});

test("on a phone, what a press changes is in sight", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/world-tour/");
  await page.getByRole("button", { name: "Japan" }).click();
  await expect(page.locator(".picker-title h3")).toHaveText("Japan");
  await expect(page.locator(".picker-title h3")).toBeInViewport({ ratio: 1 });
  await page.goto("/garage/");
  await page.getByRole("button", { name: "Elfa GVT", exact: true }).click();
  await expect(page.locator(".garage-view")).toBeInViewport({ ratio: 0.8 });
});
