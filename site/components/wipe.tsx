"use client";

import { usePathname } from "next/navigation";
import { useState } from "react";

/** The game's red panel that sweeps over the screen when the page changes. */
export function Wipe() {
  const path = usePathname();
  const [first] = useState(path);
  const [moved, setMoved] = useState(false);
  if (!moved && path !== first) setMoved(true);
  return moved ? <div key={path} className="wipe" aria-hidden="true" /> : null;
}
