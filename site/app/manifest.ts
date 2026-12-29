import type { MetadataRoute } from "next";
import { SITE_NAME, TAGLINE } from "@/lib/site";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: SITE_NAME, short_name: SITE_NAME, description: TAGLINE, start_url: "/", display: "browser",
    background_color: "#0c0e12", theme_color: "#0c0e12",
    icons: [192, 512].map((n) => ({ src: `/icon-${n}.png`, sizes: `${n}x${n}`, type: "image/png" })),
  };
}
