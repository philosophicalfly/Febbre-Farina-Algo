"use client";

import { useEffect, useRef, useState } from "react";
import { PlayMark } from "./play-mark";

const SONGS = [
  { file: "rising-speed", title: "Rising Speed" },
  { file: "turbo-sunrise", title: "Turbo Sunrise" },
  { file: "midnight-highway", title: "Midnight Highway" },
];

const time = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

/** The game's car stereo, with songs from its radio. */
export function Radio() {
  const audio = useRef<HTMLAudioElement>(null);
  const [song, setSong] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [at, setAt] = useState(0);
  const wanted = useRef(false);

  useEffect(() => {
    if (wanted.current) audio.current!.play().catch(() => {});
  }, [song]);

  function toggle() {
    const el = audio.current!;
    wanted.current = el.paused;
    if (el.paused) el.play();
    else el.pause();
  }
  const skip = (by: number) => {
    setAt(0);
    setSong((song + by + SONGS.length) % SONGS.length);
  };

  return (
    <div className="radio">
      <audio
        ref={audio} src={`/audio/${SONGS[song].file}.mp3`} preload="none"
        onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)}
        onTimeUpdate={(e) => setAt(e.currentTarget.currentTime)} onEnded={() => { wanted.current = true; skip(1); }}
      />
      <div className="radio-display" aria-live="polite">
        <span>CH {song + 1}</span>
        <strong>{SONGS[song].title}</strong>
        <span aria-hidden="true">{time(at)}</span>
      </div>
      <div className="radio-keys">
        <button type="button" onClick={() => skip(-1)} aria-label="Previous song">Previous</button>
        <button type="button" className="radio-play" aria-label={playing ? "Pause" : "Play"} onClick={toggle}><PlayMark playing={playing} /></button>
        <button type="button" onClick={() => skip(1)} aria-label="Next song">Next</button>
      </div>
    </div>
  );
}
