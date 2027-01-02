"use client";

import { useCallback, useEffect, useRef } from "react";

/** The numbers of the game (game/scripts/sim/car_sim.gd). */
export const IDLE = 900;
const LIMITER = 9200;
const LIMITER_CUT = 8800;
const REV_UP = 5000; // rpm a second
const REV_DOWN = 6000;

/** Engine revs that follow a held throttle, up to the limiter, as on the game's start grid.
 * `onFrame` runs every frame while the needle moves; `pull`: the throttle is held and the limiter leaves it open. */
export function useRevs(onFrame: (rpm: number, pull: boolean) => void) {
  const rpm = useRef(IDLE);
  const held = useRef(false);
  const frame = useRef(0);
  const tell = useRef(onFrame);
  useEffect(() => { tell.current = onFrame; });

  const run = useCallback(() => {
    if (frame.current) return;
    let last = performance.now();
    let cut = false; // the limiter closes the throttle until the revs have dropped
    const tick = (now: number) => {
      const step = Math.min((now - last) / 1000, 0.05);
      last = now;
      if (rpm.current >= LIMITER) cut = true;
      if (rpm.current < LIMITER_CUT) cut = false;
      const pull = held.current && !cut;
      rpm.current = Math.min(LIMITER, Math.max(IDLE, rpm.current + (pull ? REV_UP : -REV_DOWN) * step));
      tell.current(rpm.current, pull);
      frame.current = held.current || rpm.current > IDLE ? requestAnimationFrame(tick) : 0;
    };
    frame.current = requestAnimationFrame(tick);
  }, []);

  useEffect(() => () => cancelAnimationFrame(frame.current), []);

  const hold = useCallback((on: boolean) => {
    held.current = on;
    if (on) run();
  }, [run]);

  return { rpm, hold };
}
