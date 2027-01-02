"use client";

import { useEffect, useRef, useState } from "react";
import { FILM } from "@/content/film";
import { PlayMark } from "./play-mark";

/** The gameplay film, looping. It loads near the screen, rests off it, and waits for a press when the
 * visitor asked for less motion. The whole picture is the button. Browsers only let a film start by
 * itself without sound, so the first press, here or on a link to #film, starts it over with its song. */
export function Film() {
  const video = useRef<HTMLVideoElement>(null);
  const stopped = useRef(false); // by the visitor, so scrolling does not start it again
  const [playing, setPlaying] = useState(false);
  const [silent, setSilent] = useState(true);

  function playWithSound() {
    const el = video.current!;
    stopped.current = false;
    el.muted = false;
    el.currentTime = 0;
    setSilent(false);
    el.play();
  }

  useEffect(() => {
    const el = video.current!;
    stopped.current = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const watcher = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && !stopped.current) el.play().catch(() => {}); // a browser may refuse; the button stays
      else el.pause();
    }, { threshold: 0.25 });
    watcher.observe(el);
    const links = document.querySelectorAll('a[href="#film"]');
    links.forEach((link) => link.addEventListener("click", playWithSound));
    return () => {
      watcher.disconnect();
      links.forEach((link) => link.removeEventListener("click", playWithSound));
    };
  }, []);

  function toggle() {
    const el = video.current!;
    if (el.muted) return playWithSound();
    stopped.current = !el.paused;
    if (el.paused) el.play();
    else el.pause();
  }

  return (
    <div className={playing ? "film film-playing" : "film"}>
      <video
        ref={video} muted={silent} loop playsInline preload="none" poster="/media/film.webp" width={1920} height={1080}
        aria-label={`Gameplay film with a song from the game. It says: ${FILM.words.join(". ")}.`}
        onPlay={(e) => {
          setPlaying(true);
          if (!e.currentTarget.muted) document.querySelectorAll("audio").forEach((radio) => radio.pause()); // one song at a time
        }}
        onPause={() => setPlaying(false)}
      >
        <source src="/media/film-small.mp4" type="video/mp4" media="(max-width: 700px)" />
        <source src="/media/film-av1.mp4" type='video/mp4; codecs="av01.0.12M.10, mp4a.40.2"' media="(min-width: 1000px) and (min-resolution: 1.5dppx), (min-width: 1900px)" />
        <source src="/media/film.mp4" type="video/mp4" />
      </video>
      <button type="button" className="film-button" aria-label={!playing ? "Play the film" : silent ? "Play the film with sound" : "Pause the film"} onClick={toggle}>
        <span><PlayMark playing={playing && !silent} /></span>
        {playing && silent && <strong className="film-sound">Play with sound</strong>}
      </button>
    </div>
  );
}
