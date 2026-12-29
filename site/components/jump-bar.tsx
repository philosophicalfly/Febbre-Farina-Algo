"use client";

import { useEffect, useState } from "react";

/** The parts of a long page, always in view, with the one being read marked. */
export function JumpBar({ parts }: { parts: { id: string; label: string }[] }) {
  const [current, setCurrent] = useState(parts[0].id);

  useEffect(() => {
    // the part being read is the last one that has passed a line a third down the screen
    const sections = parts.map(({ id }) => document.getElementById(id)!);
    const watcher = new IntersectionObserver(
      () => setCurrent((sections.findLast((s) => s.getBoundingClientRect().top < innerHeight / 3) ?? sections[0]).id),
      { rootMargin: "99999px 0px -67% 0px" }, // all above that line, so a jump of any length counts
    );
    for (const section of sections) watcher.observe(section);
    return () => watcher.disconnect();
  }, [parts]);

  return (
    <nav className="jump" aria-label="On this page">
      <ul className="wrap">
        {parts.map(({ id, label }) => (
          <li key={id}><a href={`#${id}`} aria-current={id === current ? "true" : undefined}>{label}</a></li>
        ))}
      </ul>
    </nav>
  );
}
