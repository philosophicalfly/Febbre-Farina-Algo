import { POSTS } from "@/lib/blog";
import { absolute } from "@/lib/seo";
import { SITE_NAME, SITE_URL } from "@/lib/site";

export const dynamic = "force-static";

const xml = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

export function GET() {
  const items = POSTS.toSorted((a, b) => b.date.localeCompare(a.date) || a.order - b.order).map((p) => {
    const url = absolute(`/blog/${p.slug}/`);
    const html = p.html.replaceAll(/(src|href)="\//g, `$1="${SITE_URL}/`);
    return `<item><title>${xml(p.title)}</title><link>${url}</link><guid>${url}</guid><pubDate>${new Date(p.date).toUTCString()}</pubDate><description>${xml(p.description)}</description><content:encoded>${xml(html)}</content:encoded></item>`;
  });
  const feed = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>${SITE_NAME}</title><link>${absolute("/blog/")}</link><description>Guides and development diary</description><language>en</language>
<atom:link href="${absolute("/feed.xml")}" rel="self" type="application/rss+xml"/>
${items.join("\n")}
</channel></rss>
`;
  return new Response(feed, { headers: { "Content-Type": "application/rss+xml; charset=utf-8" } });
}
