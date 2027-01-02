import type { Metadata } from "next";
import { PageEnd } from "@/components/ui";
import { WorldPicker } from "@/components/world-picker";
import { Breadcrumbs, pageMeta } from "@/lib/seo";
import { COUNTRIES, LOCKED, OPEN } from "@/lib/world";

export const metadata: Metadata = pageMeta({
  title: "World Tour, the racing career mode",
  description: "The career of Febbre Farina on a toy globe: race three tracks in a country, win a cup and open the next. See the first tracks.",
  path: "/world-tour/",
  image: "/share/brazil.jpg",
});

export default function WorldTour() {
  return (
    <>
      <Breadcrumbs trail={[["World Tour", "/world-tour/"]]} />
      <section className="band band-sea band-first">
        <div className="wrap">
          <div className="heading">
            <h1>World Tour</h1>
            <p className="lead">{COUNTRIES} countries, three tracks in each. Four are here to look at. The padlocks are for you to open.</p>
          </div>
          <h2 className="sr-only">Pick a country on the globe</h2>
          <WorldPicker open={OPEN} locked={LOCKED} row />
        </div>
      </section>
      <section className="band band-night">
        <div className="wrap">
          <h2>How a country opens</h2>
          <div className="columns">
            <div><h3>Race three tracks</h3><p>Every country has three, against the same fifteen rivals. The tour begins in Brazil.</p></div>
            <div><h3>Win two of them</h3><p>Or finish all three in the top three. The nearest locked country then opens.</p></div>
            <div><h3>Come back for gold</h3><p>A cup shows your worst medal in that country, so one lazy race is there for all to see.</p></div>
          </div>
        </div>
      </section>
      <PageEnd href="/garage/" title="Choose your car">From five cylinders to twelve, to walk around, paint and rev.</PageEnd>
    </>
  );
}
