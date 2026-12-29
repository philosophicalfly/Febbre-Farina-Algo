import type { MetadataRoute } from "next";
import { absolute } from "@/lib/seo";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["/", "/world-tour/", "/garage/", "/how-to-play/", "/download/", "/press/", "/privacy/"];
  return pages.map((path) => ({ url: absolute(path) }));
}
