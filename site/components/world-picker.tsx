"use client";

import dynamic from "next/dynamic";
import { useState, type ReactNode } from "react";
import type { Country, Pin } from "@/lib/world";
import { PickerTitle } from "./picker-title";
import { Shot } from "./shot";

const Globe = dynamic(() => import("./three/globe"), { ssr: false });

type Props = { open: Country[]; locked: Pin[]; /** shows a row with every open country */ row?: boolean; children?: ReactNode };

/** The globe, and a card about the chosen country. Its other pins are locked and keep their names to themselves. */
export function WorldPicker({ open, locked, row, children }: Props) {
  const [index, setIndex] = useState(0); // of the open countries first, then of the locked ones
  const isLocked = index >= open.length;
  const step = (by: number) => setIndex(isLocked ? 0 : (index + by + open.length) % open.length);

  return (
    <div className="world">
      <div className="world-globe">
        <img className="still" src="/media/globe.webp" alt="" width={1000} height={1000} loading="lazy" />
        <Globe open={open} locked={locked} selected={index} onSelect={setIndex} />
      </div>
      <div className="world-card card">
        <PickerTitle name={isLocked ? "Locked" : open[index].name} kind="country" onStep={step} />
        {open.map((c, i) => (
          <div key={c.slug} hidden={i !== index}>
            <Shot id={c.slug} alt={`Racing at ${c.track}`} sizes="(max-width: 900px) 92vw, 480px" />
            <h4>{c.track}</h4>
            <p>{c.about}</p>
            <p className="world-facts">{c.distance}</p>
          </div>
        ))}
        {isLocked && (
          <div className="world-locked">
            <Padlock />
            <p>Win races to open it. The game keeps this one to itself until then, and so do we.</p>
          </div>
        )}
        {children}
      </div>
      {row && (
        <ul className="world-row" aria-label="Open countries">
          {open.map((c, i) => (
            <li key={c.slug}>
              <button type="button" aria-pressed={i === index} onClick={() => setIndex(i)}>
                <Shot id={c.slug} sizes="280px" />
                <span>{c.name}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Padlock() {
  return (
    <svg viewBox="0 0 48 56" width="72" height="84" aria-hidden="true">
      <path d="M13 26V17a11 11 0 0 1 22 0v9" fill="none" stroke="currentColor" strokeWidth="6" />
      <path d="M12 24h30a4 4 0 0 1 4 4v26H6a4 4 0 0 1-4-4V24z" fill="currentColor" />
      <path d="M24 34v10" stroke="var(--panel)" strokeWidth="6" strokeLinecap="round" />
    </svg>
  );
}
