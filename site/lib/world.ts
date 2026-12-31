import data from "@/content/world.json";

const ABOUT: Record<string, string> = {
  brazil: "Where every tour begins. Sunset over the seafront, then a climb between granite domes.",
  italy: "A honey-coloured stone city at golden hour, on lanes that were never meant for cars.",
  norway: "Red fishing cabins under steep peaks, with northern lights over the harbour.",
  japan: "Cherry blossom, a quiet town and one perfect cone at the end of the road.",
};

/** The countries the site shows, each with one of its tracks. */
export const OPEN = data.open.map((c) => ({ ...c, about: ABOUT[c.slug], distance: `${c.laps} laps of ${c.km} km` }));
export const LOCKED = data.locked;
export const COUNTRIES = OPEN.length + LOCKED.length;

export type Country = (typeof OPEN)[number];
export type Pin = (typeof LOCKED)[number];
