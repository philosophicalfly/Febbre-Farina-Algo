"use client";

import { useEffect, useRef, useState } from "react";
import { startEngine, type EngineSound } from "@/lib/engine-sound";
import { useRevs } from "@/lib/use-revs";
import { HoldButton } from "./hold-button";
import { Tachometer, type TachometerHandle } from "./tachometer";

const LAMPS = 5;
const COUNTDOWN = 3000; // ms, as in the game

type Phase = "idle" | "lights" | "done";
type Verdict = { title: string; text: string };

const verdict = (rpm: number): Verdict =>
  rpm > 8000 ? { title: "Wheelspin", text: "Above 8 the tyres spin and the grid drives off without you. Ease off a little earlier." }
  : rpm >= 5000 ? { title: "Perfect start", text: "Needle in the green at GO: that is a free boost." }
  : { title: "Plain start", text: "Below 5 you just drive away. No harm done, and no boost either." };

/** The start of a race, to try out: five lamps, a throttle to hold, and the game's own limits. */
export function StartTrainer() {
  const dial = useRef<TachometerHandle>(null);
  const engine = useRef<EngineSound>(undefined);
  const timers = useRef<ReturnType<typeof setTimeout>[]>([]);
  const [phase, setPhase] = useState<Phase>("idle");
  const [lamps, setLamps] = useState(0);
  const [result, setResult] = useState<Verdict>();
  const [sound, setSound] = useState(false);
  const { rpm, hold } = useRevs((now, pull) => {
    dial.current?.show(now);
    engine.current?.set(now, pull);
  });

  useEffect(() => () => {
    timers.current.forEach(clearTimeout);
    engine.current?.stop();
  }, []);

  function start() {
    timers.current.forEach(clearTimeout);
    setPhase("lights");
    setResult(undefined);
    setLamps(0);
    const after = (ms: number, run: () => void) => setTimeout(run, ms);
    timers.current = [
      ...Array.from({ length: LAMPS }, (_, i) => after((COUNTDOWN / LAMPS) * i + 300, () => setLamps(i + 1))),
      after(COUNTDOWN + 300, () => {
        setLamps(0);
        setPhase("done");
        setResult(verdict(rpm.current));
      }),
    ];
  }

  async function toggleSound() {
    if (sound) {
      engine.current?.stop();
      engine.current = undefined;
      setSound(false);
      return;
    }
    setSound(true);
    engine.current = await startEngine("i5");
    engine.current.set(rpm.current, false);
  }

  return (
    <div className="trainer card">
      <div className="trainer-dial">
        <div className="lamps" role="img" aria-label={`${lamps} of ${LAMPS} start lamps lit`}>
          {Array.from({ length: LAMPS }, (_, i) => <i key={i} className={i < lamps ? "lamp lamp-on" : "lamp"} />)}
        </div>
        <Tachometer handle={dial} gear="1" />
      </div>
      <div className="trainer-side">
        <div className="trainer-verdict" aria-live="polite">
          <p className="trainer-title">{phase === "lights" ? "Wait for it" : (result?.title ?? "Try the start")}</p>
          <p>
            {phase === "lights" ? "Hold the throttle and keep the needle in the green until the lamps go out."
              : (result?.text ?? "Start the lights, then hold the throttle. Let go for a moment to bring the needle down.")}
          </p>
        </div>
        <div className="trainer-buttons">
          <button type="button" className="btn btn-red" onClick={start} disabled={phase === "lights"}>
            <span>{phase === "done" ? "Go again" : "Start the lights"}</span>
          </button>
          <HoldButton tone="dark" onHold={hold}>Hold to rev</HoldButton>
        </div>
        <button type="button" className="text-button" aria-pressed={sound} onClick={toggleSound}>
          {sound ? "Engine sound is on" : "Turn on the engine sound"}
        </button>
      </div>
    </div>
  );
}
