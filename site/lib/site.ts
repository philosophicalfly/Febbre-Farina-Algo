/** Everything that changes between "coming soon" and "released" is a setting; see README.md. */

const host =
  process.env.NEXT_PUBLIC_SITE_URL ||
  (process.env.VERCEL_PROJECT_PRODUCTION_URL && `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`) ||
  process.env.URL || // Netlify's main address
  "http://localhost:3000";

export const SITE_URL = host.replace(/\/$/, "");
export const SITE_NAME = "Febbre Farina";
export const TAGLINE = "An arcade racer with the volume up. Thirteen Italian cars to start with, more to unlock, and one button for going sideways.";

/** Test deploys of a branch stay out of search engines. */
export const INDEXABLE =
  (process.env.VERCEL_ENV ?? "production") === "production" && (process.env.CONTEXT ?? "production") === "production";

export const DOWNLOAD_URL = process.env.NEXT_PUBLIC_DOWNLOAD_URL ?? "";
export const NOTIFY_URL = process.env.NEXT_PUBLIC_NOTIFY_URL ?? "";
export const RELEASED = DOWNLOAD_URL !== "";
export const RELEASE = "Early 2027";
export const CTA = RELEASED ? "Download the game" : "Coming early 2027";

export const NAV = [
  { href: "/world-tour/", label: "World Tour", note: "The globe and its first tracks" },
  { href: "/garage/", label: "Garage", note: "Five cylinders, six and V8s" },
  { href: "/how-to-play/", label: "How to play", note: "Controls, the start, questions" },
];
