import Link from "next/link";
import type { Post } from "@/lib/blog";
import { Shot } from "./shot";

export function PostCard({ post }: { post: Post }) {
  return (
    <li className="post card">
      <Shot id={post.cover} sizes="(max-width: 620px) 92vw, (max-width: 980px) 46vw, 400px" />
      <div>
        <h3><Link href={`/blog/${post.slug}/`}>{post.title}</Link></h3>
        <p>{post.description}</p>
        <p className="post-facts">{post.kind}, {post.minutes} min read</p>
      </div>
    </li>
  );
}
