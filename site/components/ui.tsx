import Link from "next/link";
import type { ReactNode } from "react";
import { CTA, DOWNLOAD_URL, RELEASED } from "@/lib/site";
import { Shot } from "./shot";

type ButtonProps = { href: string; children: ReactNode; tone?: "red" | "dark"; big?: boolean };

/** The game's leaning button. Links that leave the site are plain anchors. */
export function Button({ href, children, tone = "dark", big }: ButtonProps) {
  const className = `btn btn-${tone}${big ? " btn-big" : ""}`;
  if (/^https?:/.test(href)) return <a className={className} href={href}><span>{children}</span></a>;
  return <Link className={className} href={href}><span>{children}</span></Link>;
}

/** The site's one main action: the download, or the release page until there is one. */
export function MainAction({ big }: { big?: boolean }) {
  return <Button href={RELEASED ? DOWNLOAD_URL : "/download/"} tone="red" big={big}>{CTA}</Button>;
}

type PageHeadProps = { title: string; children: ReactNode; cover: string; /** the page above this one */ parent?: { href: string; label: string } };

export function PageHead({ title, children, cover, parent }: PageHeadProps) {
  return (
    <header className="page-head">
      {/* Without <picture>, React would load this image early on every page that links here. */}
      <picture>
        <Shot className="page-head-picture" id={cover} sizes="100vw" lazy={false} />
      </picture>
      <div className="wrap">
        <div className="page-head-text">
          {parent && <Link className="page-head-parent" href={parent.href}>{parent.label}</Link>}
          <h1>{title}</h1>
          <p className="lead">{children}</p>
        </div>
      </div>
    </header>
  );
}

/** The end of an inner page: where to go next, and the main action. */
type PageEndProps = { href: string; title: string; children: ReactNode; /** false where the main action would lead to this same page */ action?: boolean };

export function PageEnd({ href, title, children, action = true }: PageEndProps) {
  return (
    <nav className="page-end" aria-label="Next">
      <div className="wrap">
        <p><Link href={href}>{title}</Link>{children}</p>
        {action && <MainAction />}
      </div>
    </nav>
  );
}

/** Red and white kerb stones, as at the edge of every circuit. */
export const Kerb = () => <div className="kerb" aria-hidden="true" />;
