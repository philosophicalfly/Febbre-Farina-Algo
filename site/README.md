# The Febbre Farina website

Next.js, React and three.js, exported as plain files. Any host can serve it; Vercel and Netlify need no setup beyond the steps below.

```sh
pnpm install
pnpm dev      # http://localhost:3000
pnpm build    # writes the finished site to out/
pnpm start    # serves out/ on http://localhost:4173, with the headers of vercel.json
pnpm test     # tests out/ in a browser; run `pnpm exec playwright install chromium` once before
```

## Put it online

**Vercel:** import the repository, set *Root Directory* to `site`, deploy. `vercel.json` does the rest.

**Netlify:** import the repository, set *Base directory* to `site`, deploy. `netlify.toml` does the rest.

Test deploys of a branch tell search engines to stay away. The production deploy does not.

After the first deploy, add the site to [Google Search Console](https://search.google.com/search-console) and [Bing Webmaster Tools](https://www.bing.com/webmasters), and hand both `/sitemap.xml`.

## Settings

Environment variables, read when the site is built. Build again after a change.

| Variable | What it does | When empty |
|---|---|---|
| `NEXT_PUBLIC_SITE_URL` | The site's address, `https://...`. Used for canonical links, share cards, sitemap and feed. | The address the host gives |
| `NEXT_PUBLIC_DOWNLOAD_URL` | Where the game is downloaded. **Set this on release day:** every button changes from "Coming early 2027" to "Download the game". The date is `RELEASE` and `CTA` in `lib/site.ts`. | "Coming early 2027" |
| `NEXT_PUBLIC_NOTIFY_URL` | Address of a form service that takes a POST with the field `email`. Shows the email form on the download page and a note on the privacy page. | No form |

## Where things are

| Path | What |
|---|---|
| `content/cars.ts` | The eight cars the site shows, two for each engine, and how many more are locked. The site shows only the shapes of those; a test searches the finished site for their names. Names and ids (`slug`) are the game's; to change one, change it in `Game.CARS` too. A test fails if a maker's name appears anywhere in the finished site. |
| `content/game.ts` | Controls, driving tips and questions |
| `content/blog/*.md` | Posts, hidden for now: Next.js leaves out folders that start with an underscore. To publish them, rename `app/_blog` to `app/blog` and `app/_feed.xml` to `app/feed.xml`, move `content/blog/pictures` to `public/blog`, and add them to the menu, footer and sitemap. |
| `content/world.json` | The four World Tour countries the site shows and the bare positions of the locked ones, written by `build-assets.mjs`. `OPEN` in that script names the four. The site keeps every other country and track a secret; a test searches the finished site for their names. |
| `components/three/` | The 3D scenes: road, globe, garage |
| `app/styles/` | Colours and shapes, taken from `game/scripts/ui/ui_theme.gd` |

## Bring over changes from the game

The results are committed, so a host needs neither the game nor these tools.

```sh
pnpm assets   # cars, scenery, workshop, globe, World Tour, songs, engine sounds, tips (needs ffmpeg and uv)
```

The garage's workshop is the game's own room. `scripts/export-workshop.gd` writes it out of the game and `scripts/build-workshop.mjs` packs it for the web; the first lines of each show the command.

New screenshots, the film and the upright videos for Instagram and Facebook come from the game itself. `scripts/capture.gd` drives one track with the autopilot and records it with its sound, one take a run (its first lines show the command). Only the cars of `content/cars.ts` are on the road; the others stay a secret. "film" takes show what the player sees, "cine" the same drive through the menu's film cameras, "tall" and "tallcine" are those two for upright videos. Next to each take stands a list of what happens in it and when (start, boost, drift, crash, place), to cut by.

`MOMENTS` and `FILM` in `build-media.mjs` pick the pictures and the shots, `VIDEOS` in `build-social.mjs` the shots and words of the upright videos, in English and Portuguese. Both cut on the bars of the game's songs (`video.mjs`) and can put a moment of a take on a beat, and the game draws the words itself (`captions.gd`). `GODOT` names the Godot program. Godot now and then draws a single black frame into a take: look for them in the finished videos with ffmpeg's `blackframe`, and move the clip.

```sh
node scripts/build-media.mjs TAKES        # screenshots, share pictures, film (needs ffmpeg); add "film" for the film alone; its crash take is in the folder crash
node scripts/build-social.mjs TAKES OUT   # the upright videos; not part of the site. TAKES holds the folders it names
pnpm build && pnpm start                  # in one terminal
node scripts/build-stills.mjs             # in another: the pictures behind the 3D scenes
```
