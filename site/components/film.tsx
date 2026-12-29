"use client";

import { useEffect, useRef, useState } from "react";
import { PlayMark } from "./play-mark";

/** The gameplay film: silent and looping. It loads near the screen, rests off it, and waits for a
 * press when the visitor asked for less motion. The whole picture is the button. */
export function Film() {
  const video = useRef<HTMLVideoElement>(null);
  const stopped = useRef(false); // by the visitor, so scrolling does not start it again
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    const el = video.current!;
    stopped.current = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const watcher = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && !stopped.current) el.play().catch(() => {}); // a browser may refuse; the button stays
      else el.pause();
    }, { threshold: 0.25 });
    watcher.observe(el);
    return () => watcher.disconnect();
  }, []);

  function toggle() {
    const el = video.current!;
    stopped.current = !el.paused;
    if (el.paused) el.play();
    else el.pause();
  }

  return (
    <div className={playing ? "film film-playing" : "film"}>
      <video
        ref={video} src="/media/film.mp4" muted loop playsInline preload="none" poster="/media/film.webp" width={1280} height={720}
        aria-label="Gameplay film without sound: races on several tracks"
        onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)}
      />
      <button type="button" className="film-button" aria-label={playing ? "Pause the film" : "Play the film"} onClick={toggle}>
        <span><PlayMark playing={playing} /></span>
      </button>
    </div>
  );
}
