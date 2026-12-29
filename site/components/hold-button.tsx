import type { KeyboardEvent, ReactNode } from "react";

const presses = (e: KeyboardEvent) => e.key === " " || e.key === "Enter";

/** A button that works for as long as it is held, by mouse, finger or key. */
export function HoldButton({ tone, onHold, children }: { tone: "red" | "dark"; onHold: (on: boolean) => void; children: ReactNode }) {
  return (
    <button
      type="button"
      className={`btn btn-${tone} btn-hold`}
      onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); onHold(true); }}
      onPointerUp={() => onHold(false)}
      onPointerCancel={() => onHold(false)}
      onBlur={() => onHold(false)}
      onKeyDown={(e) => { if (presses(e) && !e.repeat) { e.preventDefault(); onHold(true); } }}
      onKeyUp={(e) => { if (presses(e)) onHold(false); }}
      onContextMenu={(e) => e.preventDefault()}
    >
      <span>{children}</span>
    </button>
  );
}
