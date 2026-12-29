import type { Metadata } from "next";
import { Shot } from "@/components/shot";
import { Button } from "@/components/ui";

export const metadata: Metadata = { title: "Off the road", robots: { index: false } };

export default function NotFound() {
  return (
    <section className="finale finale-page">
      <Shot id="italy" sizes="max(100vw, 1200px)" />
      <div className="wrap"><div className="card">
        <h1>You are off the road</h1>
        <p className="lead">There is no page at this address. The track is that way.</p>
        <div className="buttons"><Button href="/" tone="red" big>Back to the start</Button><Button href="/world-tour/" big>World Tour</Button></div>
      </div></div>
    </section>
  );
}
