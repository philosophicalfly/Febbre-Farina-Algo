import type { Metadata } from "next";
import Link from "next/link";
import { Film } from "@/components/film";
import { Garage } from "@/components/garage";
import { HeroPicture } from "@/components/hero";
import { Radio } from "@/components/radio";
import { Shot } from "@/components/shot";
import { Button, Kerb, MainAction, PageEnd } from "@/components/ui";
import { WorldPicker } from "@/components/world-picker";
import { FILM } from "@/content/film";
import { absolute, JsonLd, pageMeta } from "@/lib/seo";
import { DOWNLOAD_URL, RELEASED, SITE_NAME, TAGLINE } from "@/lib/site";
import { LOCKED, OPEN } from "@/lib/world";

const title = "Febbre Farina: arcade racing game with split screen for four";

export const metadata: Metadata = {
  ...pageMeta({
    title,
    description: "A loud nineties-style arcade racer for Windows, macOS, Linux and Batocera. Eleven Italian cars, a World Tour, split screen and a drift button.",
    path: "/",
  }),
  title: { absolute: title },
};

export default function Home() {
  return (
    <>
      <JsonLd data={{ "@type": "WebSite", name: SITE_NAME, url: absolute("/") }} />
      <JsonLd
        data={{
          "@type": ["VideoGame", "SoftwareApplication"],
          name: SITE_NAME, url: absolute("/"), description: TAGLINE, image: absolute("/share/default.jpg"),
          genre: ["Racing game", "Arcade game"], applicationCategory: "GameApplication",
          operatingSystem: "Windows, macOS, Linux", gamePlatform: ["Windows", "macOS", "Linux"],
          playMode: ["SinglePlayer", "MultiPlayer"], numberOfPlayers: { "@type": "QuantitativeValue", minValue: 1, maxValue: 4 },
          inLanguage: "en", screenshot: absolute("/media/shots/italy.webp"),
          ...(RELEASED && { downloadUrl: DOWNLOAD_URL }),
        }}
      />
      <JsonLd
        data={{
          "@type": "VideoObject", name: "Febbre Farina gameplay", description: "Races on several tracks, recorded in the game.",
          thumbnailUrl: absolute("/media/film.webp"), contentUrl: absolute("/media/film.mp4"), uploadDate: FILM.date, duration: `PT${FILM.seconds}S`,
        }}
      />

      <section className="hero">
        <HeroPicture />
        <div className="wrap hero-text">
          <h1><img src="/logo.webp" alt="Febbre Farina" width={1022} height={425} fetchPriority="high" /></h1>
          <p>{TAGLINE}</p>
          <div className="buttons">
            <MainAction big />
            <Button href="#film" big>Watch the film</Button>
          </div>
        </div>
      </section>

      <Kerb />
      <section className="band band-road" id="film">
        <div className="wrap">
          <h2 className="sr-only">Gameplay film</h2>
          <Film />
          <p className="film-words">You start sixteenth. Fifteen rivals, three bottles of boost, and no help with the steering.</p>
        </div>
      </section>

      <section className="band band-sea">
        <div className="wrap">
          <div className="heading">
            <h2>Race around the world</h2>
            <p className="lead">Win a country and the next one opens. What waits behind the padlocks is yours to find out.</p>
          </div>
          <WorldPicker open={OPEN} locked={LOCKED}><Button href="/world-tour/">See the World Tour</Button></WorldPicker>
        </div>
      </section>

      <section className="band band-shop">
        <div className="wrap">
          <div className="heading heading-row">
            <h2>Pick one of eleven Italian cars</h2>
            <Button href="/garage/">Open the garage</Button>
          </div>
          <Garage row={false} />
        </div>
      </section>

      <section className="band band-night">
        <div className="wrap trio">
          <div>
            <Shot id="split" alt="Two players racing on one screen, cut along a diagonal" sizes="(max-width: 900px) 92vw, 400px" />
            <h2>Four players, one screen</h2>
            <p>Split it across, down the middle, or along a diagonal nobody asked for.</p>
          </div>
          <div>
            <Radio />
            <h2>A radio worth turning up</h2>
            <p>Songs made for the game. <Link href="/blog/kick-drum-only/">How the soundtrack was made</Link></p>
          </div>
          <div>
            <Shot id="italy-drift" sizes="(max-width: 900px) 92vw, 400px" />
            <h2>Never raced it before?</h2>
            <p>Seven things worth knowing at the lights. <Link href="/blog/your-first-race/">Read the first race guide</Link></p>
          </div>
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Learn to play">Try the start in your browser: five lamps, one throttle.</PageEnd>
    </>
  );
}
