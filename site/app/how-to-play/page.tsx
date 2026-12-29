import type { Metadata } from "next";
import Link from "next/link";
import { JumpBar } from "@/components/jump-bar";
import { StartTrainer } from "@/components/start-trainer";
import { TipCard } from "@/components/tip-card";
import { PageEnd, PageHead } from "@/components/ui";
import { CONTROLS, DRIVING, FAQ } from "@/content/game";
import { Breadcrumbs, JsonLd, pageMeta } from "@/lib/seo";

export const metadata: Metadata = pageMeta({
  title: "How to play: controls, start and drift",
  description: "Controls for keyboard and gamepad, the perfect start, when to drift or brake, how boost works, and answers to common questions.",
  path: "/how-to-play/",
  image: "/share/redwoods.jpg",
});

const PARTS = [
  { id: "start", label: "Start" },
  { id: "controls", label: "Controls" },
  { id: "driving", label: "Driving" },
  { id: "questions", label: "Questions" },
];

export default function HowToPlay() {
  return (
    <>
      <Breadcrumbs trail={[["How to play", "/how-to-play/"]]} />
      <JsonLd
        data={{
          "@type": "FAQPage",
          mainEntity: FAQ.map(({ q, a }) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })),
        }}
      />
      <PageHead title="How to play" cover="redwoods">Ten seconds to learn the buttons. A month to stop blaming them.</PageHead>
      <JumpBar parts={PARTS} />

      <section className="band band-sign" id="start">
        <div className="wrap">
          <div className="heading">
            <h2>The perfect start</h2>
            <p className="lead">Have the needle in the green, between 5 and 8, when the lamps go out. That is a free boost. Try it here.</p>
          </div>
          <StartTrainer />
        </div>
      </section>

      <section className="band band-night" id="controls">
        <div className="wrap">
          <h2>Controls</h2>
          <div className="table-scroll" tabIndex={0}>
            <table>
              <thead><tr><th>Action</th><th>Keyboard</th><th>Gamepad</th></tr></thead>
              <tbody>{CONTROLS.map(([action, keys, pad]) => <tr key={action}><th scope="row">{action}</th><td>{keys}</td><td>{pad}</td></tr>)}</tbody>
            </table>
          </div>
        </div>
      </section>

      <section className="band band-road" id="driving">
        <div className="wrap">
          <div className="heading">
            <h2>Driving</h2>
            <p className="lead">The long version: <Link href="/blog/drift-or-brake/">drift or brake</Link>, and <Link href="/blog/your-first-race/">your first race</Link>.</p>
          </div>
          <ul className="tips">{DRIVING.map((tip) => <TipCard key={tip.title} tip={tip} />)}</ul>
        </div>
      </section>

      <section className="band band-night" id="questions">
        <div className="wrap">
          <h2>Questions</h2>
          <div className="faq">
            {FAQ.map(({ q, a }) => <details key={q} name="faq"><summary><h3>{q}</h3></summary><p>{a}</p></details>)}
          </div>
        </div>
      </section>
      <PageEnd href="/world-tour/" title="See where you will race">A globe, four open countries and a lot of padlocks.</PageEnd>
    </>
  );
}
