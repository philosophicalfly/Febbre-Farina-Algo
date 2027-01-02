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
import { COUNTRIES, LOCKED, OPEN } from "@/lib/world";

const title = "Febbre Farina: arcade racing game with split screen for four";

export const metadata: Metadata = {
  ...pageMeta({
    title,
    description: "A loud nineties-style arcade racer coming early 2027 to desktop, Android and iOS. Fourteen cars to start with, 21 countries, endless tracks and online races.",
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
          operatingSystem: "Windows, macOS, Linux, Android, iOS", gamePlatform: ["Windows", "macOS", "Linux", "Android", "iOS"],
          playMode: ["SinglePlayer", "MultiPlayer"], numberOfPlayers: { "@type": "QuantitativeValue", minValue: 1, maxValue: 4 },
          inLanguage: "en", screenshot: absolute("/media/shots/italy.webp"),
          ...(RELEASED && { downloadUrl: DOWNLOAD_URL }),
        }}
      />
      <JsonLd
        data={{
          "@type": "VideoObject", name: "Febbre Farina gameplay", description: "Races on several tracks, alone and four on one screen, recorded in the game with its engines and a song from its radio.",
          thumbnailUrl: absolute("/media/film.webp"), contentUrl: absolute("/media/film.mp4"), uploadDate: FILM.date, duration: `PT${FILM.seconds}S`,
        }}
      />

      <section className="hero">
        <HeroPicture />
        <div className="wrap hero-text">
          <h1><img src="/logo.webp" alt="Febbre Farina" width={1022} height={425} fetchPriority="high" /></h1>
          <p>An arcade racer for desktop, Android and iOS. Fourteen cars to start with, more to unlock.</p>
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
          <p className="film-words">You start sixteenth. Fifteen rivals, three bottles of boost, and no help with the steering. Drift through the hard corners, or you will be mowing the grass.</p>
        </div>
      </section>

      <section className="band band-sea">
        <div className="wrap">
          <div className="heading">
            <h2>Race through {COUNTRIES} countries</h2>
            <p className="lead">Three tracks in each. Win a country and the next one opens. What waits behind the padlocks is yours to find out.</p>
          </div>
          <WorldPicker open={OPEN} locked={LOCKED}><Button href="/world-tour/">See the World Tour</Button></WorldPicker>
        </div>
      </section>

      <section className="band band-shop">
        <div className="wrap">
          <div className="heading heading-row">
            <div>
              <h2>Five cylinders, six, eight or twelve</h2>
              <p className="lead">Two of each to try right here. What hides behind the padlocks, only the game shows.</p>
            </div>
            <Button href="/garage/">Open the garage</Button>
          </div>
          <Garage />
        </div>
      </section>

      <section className="band band-night">
        <div className="wrap trio">
          <div>
            <Shot id="four" alt="Four players racing on one screen, a quarter each" sizes="(max-width: 900px) 92vw, 400px" />
            <h2>Four players, one screen</h2>
            <p>A quarter each. With two of you, split it across, down the middle, or along a diagonal nobody asked for.</p>
          </div>
          <div>
            <Shot id="grand-prix" sizes="(max-width: 900px) 92vw, 400px" />
            <h2>Online with friends</h2>
            <p>Open a room, send the code and race with up to sixteen cars, one race or a whole championship.</p>
          </div>
          <div>
            <Shot id="redwoods" sizes="(max-width: 900px) 92vw, 400px" />
            <h2>Tracks without end</h2>
            <p>The game keeps making new circuits, offline and without AI. <Link href="/download/#tracks">How it makes them</Link></p>
          </div>
        </div>
      </section>

      <section className="band band-road">
        <div className="wrap radio-band">
          <div>
            <h2>A radio worth turning up</h2>
            <p className="lead">Songs made for the game. Press play.</p>
          </div>
          <Radio />
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Learn to play">Try the start in your browser: five lamps, one throttle.</PageEnd>
    </>
  );
}
