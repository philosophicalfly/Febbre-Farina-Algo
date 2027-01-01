"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { CARS, ENGINE_NAME, LOCKED, type Engine } from "@/content/cars";
import { startEngine, type EngineSound } from "@/lib/engine-sound";
import { IDLE, useRevs } from "@/lib/use-revs";
import { HoldButton } from "./hold-button";
import { Padlock } from "./padlock";
import { PickerTitle } from "./picker-title";

const CarStage = dynamic(() => import("./three/car-stage"), { ssr: false });

const BARS = [["speed", "Speed"], ["acceleration", "Acceleration"], ["grip", "Grip"], ["drift", "Drift"]] as const;

const ENGINES = Object.keys(ENGINE_NAME) as Engine[];

/** Pick a car, a paint, and listen to it. Under it, the cars of each engine and the shapes of the locked ones. */
export function Garage() {
  const [index, setIndex] = useState(0);
  const [paints, setPaints] = useState<number[]>(() => CARS.map(() => 0));
  const engine = useRef<EngineSound>(undefined);
  const revving = useRef(false);
  const { rpm, hold } = useRevs((now) => {
    engine.current?.set(now);
    if (now > IDLE || revving.current) return;
    engine.current?.stop();
    engine.current = undefined;
  });
  const car = CARS[index];
  const paint = car.paints[paints[index]];

  useEffect(() => () => engine.current?.stop(), []);

  async function rev(on: boolean) {
    revving.current = on;
    hold(on);
    if (!on || engine.current) return;
    const sound = await startEngine(car.engine);
    // the press may be over before the sound has arrived
    if (revving.current && !engine.current) engine.current = sound;
    else sound.stop();
  }

  function choose(i: number) {
    engine.current?.stop();
    engine.current = undefined;
    setIndex((i + CARS.length) % CARS.length);
  }

  return (
    <div className="garage">
      <div className="garage-view">
        <img className="still car-still" src={`/models/${car.slug}.webp`} alt="" width={480} height={224} loading="lazy" />
        <CarStage slug={car.slug} paint={paint.hex} name={car.name} rpm={rpm} />
      </div>

      <div className="garage-card card">
        <PickerTitle name={car.name} kind="car" onStep={(by) => choose(index + by)} />
        <p>{car.line}</p>
        <p className="garage-facts">{ENGINE_NAME[car.engine]}, {car.drive.toLowerCase()}-wheel drive</p>
        <dl className="bars">
          {BARS.map(([key, label]) => (
            <div key={key}>
              <dt>{label}</dt>
              <dd><span className="bar"><i style={{ width: `${car.stats[key] * 100}%` }} /></span><b>{Math.round(car.stats[key] * 100)}</b></dd>
            </div>
          ))}
        </dl>
        <fieldset className="paints">
          <legend>Paint: {paint.name}</legend>
          {car.paints.map((p, i) => (
            <label key={p.hex} title={p.name}>
              <input type="radio" name="paint" checked={i === paints[index]} onChange={() => setPaints(paints.with(index, i))} />
              <span style={{ background: p.hex }} />
              <span className="sr-only">{p.name}</span>
            </label>
          ))}
        </fieldset>
        <HoldButton tone="red" onHold={rev}>Hold to rev it</HoldButton>
      </div>

      <div className="car-rows">
        {ENGINES.map((engine) => (
          <section key={engine} className="car-row">
            <h3>{ENGINE_NAME[engine]}</h3>
            {CARS.map((c, i) => c.engine === engine && (
              <button key={c.slug} type="button" aria-pressed={i === index} onClick={() => choose(i)}>
                <img src={`/models/${c.slug}.webp`} alt="" width={480} height={224} loading="lazy" />
                <span>{c.name}</span>
              </button>
            ))}
            <Link className="car-locked" href="/download/">
              <span className="car-shapes">
                {Array.from({ length: LOCKED[engine] }, (_, i) => (
                  <img key={i} src={`/models/locked-${engine}-${i + 1}.webp`} alt="" width={240} height={112} loading="lazy" />
                ))}
              </span>
              <span className="car-lock"><Padlock width={18} />{`${LOCKED[engine]} more locked`}</span>
            </Link>
          </section>
        ))}
      </div>
    </div>
  );
}
