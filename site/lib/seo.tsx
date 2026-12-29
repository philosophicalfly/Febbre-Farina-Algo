import type { Metadata } from "next";
import { INDEXABLE, SITE_NAME, SITE_URL } from "./site";

type Page = { title: string; description: string; path: string; image?: string; article?: { date: string } };

/** Title, description, canonical address and share card of one page. */
export function pageMeta({ title, description, path, image = "/share/default.jpg", article }: Page): Metadata {
  const images = [{ url: image, width: 1200, height: 630, alt: `${title}, ${SITE_NAME}` }];
  return {
    title,
    description,
    alternates: { canonical: path },
    robots: INDEXABLE ? { index: true, follow: true, "max-image-preview": "large" } : { index: false },
    openGraph: {
      title, description, url: path, images, siteName: SITE_NAME, locale: "en_GB",
      ...(article ? { type: "article", publishedTime: article.date } : { type: "website" }),
    },
    twitter: { card: "summary_large_image", title, description, images: [image] },
  };
}

export const absolute = (path: string) => SITE_URL + path;

export function JsonLd({ data }: { data: object }) {
  const json = JSON.stringify({ "@context": "https://schema.org", ...data }).replaceAll("<", "\\u003c");
  return <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: json }} />;
}

export function Breadcrumbs({ trail }: { trail: [name: string, path: string][] }) {
  return (
    <JsonLd
      data={{
        "@type": "BreadcrumbList",
        itemListElement: [["Home", "/"], ...trail].map(([name, path], i) => ({
          "@type": "ListItem", position: i + 1, name, item: absolute(path),
        })),
      }}
    />
  );
}
