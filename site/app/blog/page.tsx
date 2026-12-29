import type { Metadata } from "next";
import Link from "next/link";
import { PostCard } from "@/components/post-card";
import { PageEnd, PageHead } from "@/components/ui";
import { GUIDES, MAKING_OF } from "@/lib/blog";
import { Breadcrumbs, pageMeta } from "@/lib/seo";

export const metadata: Metadata = pageMeta({
  title: "Blog: guides and the making of",
  description: "Guides for new drivers, and the development diary of Febbre Farina: driving, track generation, cars, music, split screen and netcode.",
  path: "/blog/",
  image: "/share/autumn.jpg",
});

export default function Blog() {
  return (
    <>
      <Breadcrumbs trail={[["Blog", "/blog/"]]} />
      <PageHead title="Blog" cover="autumn">How to go faster, and how all of this got made.</PageHead>
      <section className="band band-night">
        <div className="wrap">
          <h2>Guides</h2>
          <ul className="posts">{GUIDES.map((p) => <PostCard key={p.slug} post={p} />)}</ul>
        </div>
      </section>
      <section className="band band-ice">
        <div className="wrap">
          <div className="heading">
            <h2>Making of</h2>
            <p className="lead">Written on 25 December 2026, a few days into the project. Some things have changed since. The mistakes are still true.</p>
          </div>
          <ul className="post-list">
            {MAKING_OF.map((p) => (
              <li key={p.slug}>
                <h3><Link href={`/blog/${p.slug}/`}>{p.title}</Link></h3>
                <p>{p.description}</p>
              </li>
            ))}
          </ul>
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Try the start yourself">Five lamps, one throttle, no car to damage.</PageEnd>
    </>
  );
}
