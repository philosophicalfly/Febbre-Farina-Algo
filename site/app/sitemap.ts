import type { MetadataRoute } from "next";
import { POSTS } from "@/lib/blog";
import { absolute } from "@/lib/seo";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["/", "/world-tour/", "/garage/", "/how-to-play/", "/blog/", "/download/", "/press/", "/privacy/"];
  return [
    ...pages.map((path) => ({ url: absolute(path) })),
    ...POSTS.map((p) => ({ url: absolute(`/blog/${p.slug}/`), lastModified: p.date })),
  ];
}
