import type { Metadata } from "next";
import { Garage } from "@/components/garage";
import { PageEnd } from "@/components/ui";
import { CARS, ENGINE_NAME } from "@/content/cars";
import { Breadcrumbs, pageMeta } from "@/lib/seo";

export const metadata: Metadata = pageMeta({
  title: "Garage: Italian cars with five to sixteen cylinders",
  description: "Eight cars of Febbre Farina in 3D, from five cylinders to twelve. Turn them, paint them, rev them. Sixteen more wait in the game, locked.",
  path: "/garage/",
  image: "/share/italy.jpg",
});

export default function GaragePage() {
  return (
    <>
      <Breadcrumbs trail={[["Garage", "/garage/"]]} />
      <section className="band band-shop band-first">
        <div className="wrap">
          <div className="heading">
            <h1>Garage</h1>
            <p className="lead">Drag to walk around a car, change its paint, and hold the button to hear it.</p>
          </div>
          <h2 className="sr-only">Look at a car</h2>
          <Garage />
        </div>
      </section>
      <section className="band band-night">
        <div className="wrap">
          <details className="fold">
            <summary><h2>Compare these eight</h2></summary>
            <p>Out of a hundred, against the best a car in this game can be. No car leads in everything.</p>
            <div className="table-scroll" tabIndex={0}>
              <table className="grid-table">
                <thead><tr><th>Car</th><th>Engine</th><th>Drive</th><th>Speed</th><th>Acceleration</th><th>Grip</th><th>Drift</th></tr></thead>
                <tbody>
                  {CARS.map((c) => (
                    <tr key={c.slug}>
                      <th scope="row"><img src={`/models/${c.slug}.webp`} alt="" width={480} height={224} loading="lazy" />{c.name}</th>
                      <td>{ENGINE_NAME[c.engine]}</td>
                      <td>{c.drive}</td>
                      {Object.entries(c.stats).map(([key, v]) => <td key={key}>{Math.round(v * 100)}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </div>
      </section>
      <PageEnd href="/how-to-play/" title="Learn to drive it">The start, the controls and the drift button.</PageEnd>
    </>
  );
}
