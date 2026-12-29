import type { Metadata } from "next";
import Link from "next/link";
import { Button, PageEnd, PageHead } from "@/components/ui";
import { Breadcrumbs, pageMeta } from "@/lib/seo";
import { DOWNLOAD_URL, NOTIFY_URL, RELEASED } from "@/lib/site";

export const metadata: Metadata = pageMeta({
  title: RELEASED ? "Download" : "Coming soon",
  description: RELEASED
    ? "Download Febbre Farina for Windows, macOS and Linux, and start your first race."
    : "Febbre Farina is coming to Windows, macOS and Linux. See what it needs and how to hear about the release.",
  path: "/download/",
  image: "/share/riviera.jpg",
});

function Notify() {
  if (!NOTIFY_URL) {
    return (
      <>
        <p>The release will be announced on the blog. Follow it with any feed reader and you will not miss it.</p>
        <div className="buttons"><Button href="/blog/" tone="red">Read the blog</Button><a className="btn btn-dark" href="/feed.xml"><span>RSS feed</span></a></div>
      </>
    );
  }
  return (
    <form className="notify" action={NOTIFY_URL} method="post">
      <label htmlFor="email">Your email</label>
      <div>
        <input id="email" name="email" type="email" required autoComplete="email" />
        <button className="btn btn-red" type="submit"><span>Tell me when it is out</span></button>
      </div>
      <p>One message on release day. See the <Link href="/privacy/">privacy page</Link>.</p>
    </form>
  );
}

const START = [
  ["Windows", "Unpack the zip and start the game. If Windows shows a warning, choose More info, then Run anyway."],
  ["macOS", "Unpack the zip and open the game. If macOS refuses, go to System Settings, Privacy & Security, and choose Open Anyway."],
  ["Linux and Batocera", "Unpack the zip and run febbre-farina.x86_64 in the folder."],
];

export default function Download() {
  return (
    <>
      <Breadcrumbs trail={[["Download", "/download/"]]} />
      <PageHead title={RELEASED ? "Download" : "Coming soon"} cover="riviera">
        {RELEASED ? "Windows, macOS and Linux. About 700 MB, music included." : "The game runs. The download does not exist yet. Here is what to expect."}
      </PageHead>
      <section className="band band-night">
        <div className="wrap">
          {RELEASED ? (
            <>
              <h2>Get the game</h2>
              <div className="buttons"><Button href={DOWNLOAD_URL} tone="red" big>Download the game</Button></div>
              <h2>Start it for the first time</h2>
              <p>The builds are not signed with a paid certificate, so your computer will ask once whether you trust them.</p>
              <div className="columns">{START.map(([system, text]) => <div key={system}><h3>{system}</h3><p>{text}</p></div>)}</div>
            </>
          ) : (
            <>
              <h2>Hear about the release</h2>
              <Notify />
            </>
          )}
          <h2>What you need</h2>
          <dl className="facts">
            <div><dt>System</dt><dd>Windows, macOS or 64-bit Linux, Batocera included</dd></div>
            <div><dt>Graphics</dt><dd>Tuned on an Intel HD 620, the kind of chip found in an office laptop</dd></div>
            <div><dt>Disk</dt><dd>About 700 MB to download</dd></div>
            <div><dt>Controls</dt><dd>Keyboard or gamepad. Two can share the keyboard; for three or four players add gamepads</dd></div>
            <div><dt>Internet</dt><dd>Not needed. Online rooms are not open yet</dd></div>
          </dl>
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Learn to play" action={RELEASED}>Controls, the perfect start and the boost.</PageEnd>
    </>
  );
}
