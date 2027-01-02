import { CARS, ENGINE_NAME } from "@/content/cars";
import { CONTROLS, FAQ } from "@/content/game";
import { absolute } from "@/lib/seo";
import { DOWNLOAD_URL, RELEASE, RELEASED, SITE_NAME, TAGLINE } from "@/lib/site";
import { COUNTRIES, OPEN } from "@/lib/world";

export const dynamic = "force-static";

/** The site in one plain text file, for assistants that look for one (https://llmstxt.org). */
export function GET() {
  const link = (name: string, path: string, note: string) => `- [${name}](${absolute(path)}): ${note}`;
  const text = `# ${SITE_NAME}

> ${TAGLINE}

Status: ${RELEASED ? `released, download at ${DOWNLOAD_URL}` : `planned for ${RELEASE.toLowerCase()}; there is no public download yet`}. Systems: Windows, macOS, Linux, Batocera, Android and iOS. Cars: fourteen to start with, more to unlock. World Tour: ${COUNTRIES} countries. Players: one to four on one screen; online with friends, up to sixteen cars, from the release. Tracks outside the World Tour come from an offline algorithm, not from AI, and never run out. The project has no connection with any car maker.

## Pages

${link("How to play", "/how-to-play/", "controls, start revs, drift, boost and questions")}
${link("Garage", "/garage/", "eight of the twenty-four cars with their numbers")}
${link("World Tour", "/world-tour/", "the globe, its first tracks and how countries open")}
${link("Download", "/download/", "release state and what the game needs")}
${link("Press kit", "/press/", "facts, logo, screenshots and film")}

## World Tour

Three races in each country. Win two, or finish all three in the top three, and the nearest country opens. The site shows one track in each of four countries; the game reveals the rest.

${OPEN.map((c) => `- ${c.name}, ${c.track} (${c.distance}): ${c.about}`).join("\n")}

## Cars

Twenty-four: five with five cylinders, six with six, seven V8s and six with twelve or sixteen cylinders. The site shows two of each; the game reveals the rest.

${CARS.map((c) => `- ${c.name} (${ENGINE_NAME[c.engine]}, ${c.drive.toLowerCase()}-wheel drive): ${c.line}`).join("\n")}

## Controls

${CONTROLS.map(([action, keys, pad]) => `- ${action}: ${keys} (keyboard); ${pad} (gamepad)`).join("\n")}

## Questions

${FAQ.map(({ q, a }) => `### ${q}\n\n${a}`).join("\n\n")}
`;
  return new Response(text, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
