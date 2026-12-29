import type { DRIVING } from "@/content/game";

export function TipCard({ tip }: { tip: (typeof DRIVING)[number] }) {
  return (
    <li className="card tip">
      <div className="tip-pictures">
        {tip.pictures.map((p) => <img key={p} src={`/tips/${p}.webp`} alt="" loading="lazy" width={560} height={250} />)}
      </div>
      <h3>{tip.title}</h3>
      <p>{tip.text}</p>
    </li>
  );
}
