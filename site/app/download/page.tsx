import type { Metadata } from "next";
import Link from "next/link";
import { Shot } from "@/components/shot";
import { Button, PageEnd, PageHead } from "@/components/ui";
import { Breadcrumbs, pageMeta } from "@/lib/seo";
import { CTA, DOWNLOAD_URL, NOTIFY_URL, RELEASED } from "@/lib/site";
import { COUNTRIES } from "@/lib/world";

export const metadata: Metadata = pageMeta({
  title: RELEASED ? "Download" : CTA,
  description: RELEASED
    ? "Download Febbre Farina for Windows, macOS and Linux, and start your first race."
    : "Febbre Farina comes to desktop, Android and iOS in early 2027: thirteen cars to start with, 21 countries, endless tracks and online championships.",
  path: "/download/",
  image: "/share/riviera.jpg",
});

function Notify() {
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

const GAME = [
  { shot: "italy-drift", title: "Thirteen cars, then more", text: "You start with thirteen Italian cars. New ones unlock as you play." },
  { shot: "norway-drift", title: `${COUNTRIES} countries`, text: "The World Tour has three tracks in each. Win a country and the next one opens." },
  { shot: "grand-prix", title: "Friends online", text: "Open a room, send the code and race with up to sixteen cars, one race or a whole championship." },
];

const TRACKS = [
  { shot: "neon-beach", title: "It draws", text: "Hairpins, esses, sweepers and one proper straight, joined into a lap that closes." },
  { shot: "old-west", title: "It chooses", text: "It draws many laps and keeps the one with the best mix of curves and challenges." },
  { shot: "autumn", title: "It checks", text: "Every bend, slope and bridge is measured. A track that fails is thrown away before you see it." },
];

function Trio({ items }: { items: typeof GAME }) {
  return (
    <div className="trio">
      {items.map(({ shot, title, text }) => (
        <div key={shot}>
          <Shot id={shot} sizes="(max-width: 900px) 92vw, 400px" />
          <h3>{title}</h3>
          <p>{text}</p>
        </div>
      ))}
    </div>
  );
}

export default function Download() {
  return (
    <>
      <Breadcrumbs trail={[["Download", "/download/"]]} />
      <PageHead title={RELEASED ? "Download" : CTA} cover="riviera">
        {RELEASED ? "Windows, macOS and Linux. Under 300 MB, music included." : "For Windows, macOS, Linux, Android and iOS. This is what you will be racing."}
      </PageHead>
      {!RELEASED && (
        <section className="band band-night">
          <div className="wrap">
            <h2 className="sr-only">What is in the game</h2>
            <Trio items={GAME} />
          </div>
        </section>
      )}
      <section className="band band-road" id="tracks">
        <div className="wrap">
          <div className="heading">
            <h2>Endless tracks, no AI</h2>
            <p className="lead">
              Outside the World Tour, our own algorithm builds the tracks. We tuned it by hand for good curves and a real challenge. It works
              offline, on your device, and never runs out.
            </p>
          </div>
          <Trio items={TRACKS} />
        </div>
      </section>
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
          ) : NOTIFY_URL && (
            <>
              <h2>Hear about the release</h2>
              <Notify />
            </>
          )}
          <h2>What you need</h2>
          <dl className="facts">
            <div><dt>System</dt><dd>Windows, macOS or 64-bit Linux, Batocera included. Android and iOS: details closer to the release</dd></div>
            <div><dt>Graphics</dt><dd>Tuned on an Intel HD 620, the kind of chip found in an office laptop</dd></div>
            <div><dt>Disk</dt><dd>Under 300 MB to download on desktop</dd></div>
            <div><dt>Controls</dt><dd>Keyboard or gamepad. Two can share the keyboard; for three or four players add gamepads</dd></div>
            <div><dt>Internet</dt><dd>Only for online races</dd></div>
          </dl>
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Learn to play" action={RELEASED}>Controls, the perfect start and the boost.</PageEnd>
    </>
  );
}
