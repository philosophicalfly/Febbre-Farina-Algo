import type { Metadata } from "next";
import Link from "next/link";
import { PageHead } from "@/components/ui";
import { GUIDES, longDate, MAKING_OF, POSTS } from "@/lib/blog";
import { absolute, Breadcrumbs, JsonLd, pageMeta } from "@/lib/seo";
import { SITE_NAME } from "@/lib/site";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => POSTS.map(({ slug }) => ({ slug }));

const find = async (params: Props["params"]) => {
  const { slug } = await params;
  return POSTS.find((p) => p.slug === slug)!;
};

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const post = await find(params);
  return pageMeta({
    title: post.title, description: post.description, path: `/blog/${post.slug}/`, image: `/share/${post.cover}.jpg`, article: { date: post.date },
  });
}

export default async function BlogPost({ params }: Props) {
  const post = await find(params);
  const series = post.kind === "Guide" ? GUIDES : MAKING_OF;
  const at = series.indexOf(post);
  const [previous, next] = [series[at - 1], series[at + 1]];
  return (
    <>
      <Breadcrumbs trail={[["Blog", "/blog/"], [post.title, `/blog/${post.slug}/`]]} />
      <JsonLd
        data={{
          "@type": "BlogPosting", headline: post.title, description: post.description, datePublished: post.date,
          image: absolute(`/share/${post.cover}.jpg`), mainEntityOfPage: absolute(`/blog/${post.slug}/`),
          author: { "@type": "Organization", name: SITE_NAME, url: absolute("/") },
          publisher: { "@type": "Organization", name: SITE_NAME, logo: absolute("/logo.png") },
        }}
      />
      <article>
        <PageHead title={post.title} cover={post.cover} parent={{ href: "/blog/", label: "Blog" }}>{post.description}</PageHead>
        <div className="band band-night">
          <div className="wrap">
            <div className="prose">
              <p className="post-facts"><time dateTime={post.date}>{longDate(post.date)}</time>, {post.minutes} min read</p>
              <div dangerouslySetInnerHTML={{ __html: post.html }} />
            </div>
          </div>
        </div>
      </article>
      <nav className="next-prev" aria-label="Posts">
        <div className="wrap">
          {previous ? <Link href={`/blog/${previous.slug}/`}><span>Previous</span>{previous.title}</Link> : <Link href="/blog/"><span>Back to</span>All posts</Link>}
          {next ? <Link href={`/blog/${next.slug}/`}><span>Next</span>{next.title}</Link> : <Link href="/blog/"><span>Back to</span>All posts</Link>}
        </div>
      </nav>
    </>
  );
}
