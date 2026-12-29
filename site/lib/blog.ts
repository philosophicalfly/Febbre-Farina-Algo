import fs from "node:fs";
import path from "node:path";
import matter from "gray-matter";
import { imageSize } from "image-size";
import { marked } from "marked";

const DIR = path.join(process.cwd(), "content/blog");

export type Post = {
  slug: string;
  title: string;
  description: string;
  /** YYYY-MM-DD */
  date: string;
  order: number;
  kind: "Guide" | "Making of";
  /** a picture in public/media/shots */
  cover: string;
  html: string;
  minutes: number;
};

const anchor = (heading: string) =>
  heading.toLowerCase().replace(/<[^>]+>|&[^;]+;/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

marked.use({
  renderer: {
    heading({ tokens, depth }) {
      const text = this.parser.parseInline(tokens);
      return `<h${depth} id="${anchor(text)}">${text}</h${depth}>\n`;
    },
    image({ href, text }) {
      const { width, height } = imageSize(fs.readFileSync(path.join(process.cwd(), "public", href)));
      return `<img src="${href}" alt="${text}" width="${width}" height="${height}" loading="lazy" decoding="async">`;
    },
    table(token) {
      const row = (cells: typeof token.header, tag: string) =>
        `<tr>${cells.map((c) => `<${tag}>${this.parser.parseInline(c.tokens)}</${tag}>`).join("")}</tr>`;
      return `<div class="table-scroll" tabindex="0"><table><thead>${row(token.header, "th")}</thead><tbody>${token.rows
        .map((r) => row(r, "td"))
        .join("")}</tbody></table></div>`;
    },
  },
});

function read(file: string): Post {
  const { data, content } = matter(fs.readFileSync(path.join(DIR, file), "utf8"));
  return {
    slug: file.replace(/\.md$/, ""),
    title: data.title,
    description: data.description,
    date: data.date.toISOString().slice(0, 10),
    order: data.order,
    kind: data.kind,
    cover: data.cover,
    html: marked.parse(content, { async: false }),
    minutes: Math.max(1, Math.round(content.split(/\s+/).length / 220)),
  };
}

/** Every post in reading order. */
export const POSTS: Post[] = fs
  .readdirSync(DIR)
  .filter((file) => file.endsWith(".md"))
  .map(read)
  .sort((a, b) => a.order - b.order);

export const GUIDES = POSTS.filter((p) => p.kind === "Guide");
export const MAKING_OF = POSTS.filter((p) => p.kind === "Making of");

export const longDate = (date: string) =>
  new Date(date).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
