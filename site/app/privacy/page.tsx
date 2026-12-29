import type { Metadata } from "next";
import { Breadcrumbs, pageMeta } from "@/lib/seo";
import { NOTIFY_URL } from "@/lib/site";

export const metadata: Metadata = pageMeta({
  title: "Privacy",
  description: "This site sets no cookies and runs no analytics or advertising.",
  path: "/privacy/",
});

export default function Privacy() {
  return (
    <section className="band band-night band-first">
      <Breadcrumbs trail={[["Privacy", "/privacy/"]]} />
      <div className="wrap prose">
        <h1>Privacy</h1>
        <p>This site sets no cookies, runs no analytics and shows no advertising. Fonts, music and 3D models all come from this site itself.</p>
        <p>The company that hosts the site may keep ordinary server logs, such as the address a request came from, to keep the service running.</p>
        {NOTIFY_URL && (
          <p>
            If you leave your email on the download page, it goes to the form service at {new URL(NOTIFY_URL).hostname} and is used for one thing:
            telling you that the game is out.
          </p>
        )}
      </div>
    </section>
  );
}
