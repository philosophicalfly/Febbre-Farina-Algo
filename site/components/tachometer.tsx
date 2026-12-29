import { useImperativeHandle, useRef, type Ref } from "react";
import { IDLE } from "@/lib/use-revs";

/** The game's rev counter (game/scripts/ui/widgets/tachometer.gd), drawn as it stands on the grid:
 * 0 to 10 thousand, with the good start revs in green. */

const TOP = 10000;
const SWEEP = 250;
const START = 90 + (360 - SWEEP) / 2;
const C = 200;
const R = 192;
const SEGMENTS = 44;
const REDLINE = 8200;

const turn = (rpm: number) => START + (SWEEP * rpm) / TOP;
const at = (rpm: number, r: number) => {
  const a = (turn(rpm) * Math.PI) / 180;
  return [C + Math.cos(a) * r, C + Math.sin(a) * r].map((v) => v.toFixed(1)).join(" ");
};
const arc = (from: number, to: number, r: number) =>
  `M${at(from, r)}A${r} ${r} 0 ${((to - from) / TOP) * SWEEP > 180 ? 1 : 0} 1 ${at(to, r)}`;
const SEGMENT = TOP / SEGMENTS;
const needleTurn = (rpm: number) => `rotate(${turn(rpm)} ${C} ${C})`;
const lit = (segment: number, rpm: number) => (segment * SEGMENT < rpm ? "1" : "0.09");

export type TachometerHandle = { show: (rpm: number) => void };

export function Tachometer({ handle, gear }: { handle: Ref<TachometerHandle>; gear: string }) {
  const needle = useRef<SVGGElement>(null);
  const ring = useRef<SVGGElement>(null);
  // sixty times a second, so straight to the drawing and not through React's state
  useImperativeHandle(handle, () => ({
    show(rpm) {
      needle.current!.setAttribute("transform", needleTurn(rpm));
      [...ring.current!.children].forEach((s, i) => s.setAttribute("opacity", lit(i, rpm)));
    },
  }), []);

  return (
    <svg className="tacho" viewBox="0 0 400 400" aria-hidden="true">
      <circle cx={C} cy={C} r={R} fill="#0e0e0e" />
      <path d={arc(0, TOP, R - 2)} fill="none" stroke="#fff" strokeOpacity=".55" strokeWidth="2.5" />
      <path d={arc(5000, 8000, R - 12)} fill="none" stroke="#5d9a4c" strokeWidth="12" />
      {Array.from({ length: 21 }, (_, i) => {
        const major = i % 2 === 0;
        return (
          <path key={i} d={`M${at(i * 500, R - (major ? 36 : 31))}L${at(i * 500, R - 18)}`} stroke="#eef2f6" strokeOpacity={major ? 0.9 : 0.45} strokeWidth={major ? 3.5 : 2} />
        );
      })}
      {Array.from({ length: 11 }, (_, i) => {
        const [x, y] = at(i * 1000, R - 62).split(" ");
        return <text key={i} x={x} y={Number(y) + 12} className="tacho-number" fill={i * 1000 >= REDLINE ? "#ff3b42" : "#eef2f6"}>{i}</text>;
      })}
      <g ref={ring}>
        {Array.from({ length: SEGMENTS }, (_, i) => (
          <path key={i} opacity={lit(i, IDLE)} d={arc(i * SEGMENT + 32, (i + 1) * SEGMENT - 32, R - 98)} fill="none" stroke="#eef2f6" strokeWidth="14" />
        ))}
      </g>
      <g ref={needle} transform={needleTurn(IDLE)}>
        <path d={`M${C + 106} ${C - 8.5}L${C + 184} ${C - 2.5}L${C + 184} ${C + 2.5}L${C + 106} ${C + 8.5}Z`} fill="#e3141c" />
        <circle cx={C + 106} cy={C} r="8.5" fill="#e3141c" />
      </g>
      <text x={C} y={C + 27} className="tacho-gear">{gear}</text>
    </svg>
  );
}
