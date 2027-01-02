import type { Metadata } from "next";
import { Film } from "@/components/film";
import { Shot } from "@/components/shot";
import { PageEnd, PageHead } from "@/components/ui";
import { Breadcrumbs, pageMeta } from "@/lib/seo";
import { RELEASE, RELEASED, TAGLINE } from "@/lib/site";

export const metadata: Metadata = pageMeta({
  title: "Press kit",
  description: "Facts, logo, screenshots and gameplay film of Febbre Farina, free to use in articles and videos about the game.",
  path: "/press/",
  image: "/share/grand-prix.jpg",
});

const SHOTS = [
  ["brazil", "Rio de Janeiro at sunset"], ["italy", "Matera at golden hour"], ["norway", "Reine under the northern lights"],
  ["japan", "Mount Fuji in the morning"], ["bamboo", "A Quick Play track with bamboo by the road"], ["split", "Two players, one diagonal"],
];

export default function Press() {
  return (
    <>
      <Breadcrumbs trail={[["Press kit", "/press/"]]} />
      <PageHead title="Press kit" cover="grand-prix">Everything here is free to use in articles, videos and streams about the game.</PageHead>
      <section className="band band-night">
        <div className="wrap press">
          <div>
            <h2>Facts</h2>
            <p>{TAGLINE}</p>
            <dl className="facts">
              <div><dt>Genre</dt><dd>Arcade racing</dd></div>
              <div><dt>Systems</dt><dd>Windows, macOS, Linux, Batocera, Android and iOS</dd></div>
              <div><dt>Release</dt><dd>{RELEASED ? "Out now" : RELEASE}</dd></div>
              <div><dt>Players</dt><dd>One to four on one screen, up to sixteen cars online</dd></div>
              <div><dt>Modes</dt><dd>World Tour, championship, quick race, time trial, online</dd></div>
              <div><dt>Engine</dt><dd>Godot 4.7, built on Sakura Rally by Summer Engine</dd></div>
            </dl>
          </div>
          <div>
            <h2>Logo</h2>
            <div className="press-logo"><img src="/logo.webp" alt="Febbre Farina logo" width={1022} height={425} loading="lazy" /></div>
            <p><a href="/logo.png" download>Download the logo (PNG, transparent)</a></p>
          </div>
          <div>
            <h2>Film</h2>
            <Film />
            <p><a href="/media/film.mp4" download>Download the film (MP4)</a></p>
          </div>
          <div>
            <h2>Screenshots</h2>
            <ul className="shots">
              {SHOTS.map(([id, name]) => (
                <li key={id}>
                  <a href={`/media/shots/${id}.webp`} download={`febbre-farina-${id}.webp`}>
                    <Shot id={id} sizes="(max-width: 900px) 46vw, 300px" />
                    {name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>
      <PageEnd href="/garage/" title="Meet the cars">From five cylinders to twelve, to walk around, paint and rev.</PageEnd>
    </>
  );
}
