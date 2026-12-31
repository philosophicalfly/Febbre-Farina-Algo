"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

const CARS = ["elfa_gvt", "fido_cupola", "mascherati_racer"];

/** The game's sweep, on every change of page: three cars pull three black lanes over the screen, the page
 * changes behind them, and the lanes drive on (game/scripts/ui/widgets/celebration.gd). */
export function Wipe() {
  const path = usePathname();
  const router = useRouter();
  const next = useRef("");
  const [shown, setShown] = useState(path);
  const [phase, setPhase] = useState<"rest" | "shut" | "open">("rest");
  if (path !== shown) { // also after the browser's back button, which only gets the second half
    setShown(path);
    setPhase("open");
  }

  useEffect(() => {
    function onClick(e: MouseEvent) {
      const link = (e.target as Element).closest("a");
      if (!link || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (link.origin !== location.origin || !link.pathname.endsWith("/") || link.pathname === location.pathname) return;
      e.preventDefault(); // Next.js then leaves the link to us
      next.current = link.pathname + link.hash;
      setPhase("shut");
    }
    document.addEventListener("click", onClick, true);
    return () => document.removeEventListener("click", onClick, true);
  }, []);

  function onLastLane() {
    if (phase === "shut") router.push(next.current);
    else setPhase("rest");
  }

  return (
    <div className={`wipe wipe-${phase}`} aria-hidden="true">
      {CARS.map((car, i) => (
        <div key={car} onAnimationEnd={i === CARS.length - 1 ? onLastLane : undefined}>
          <img src={`/models/${car}-side.webp`} alt="" width={480} height={160} />
        </div>
      ))}
    </div>
  );
}
