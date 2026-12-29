"use client";

import { Canvas, type CanvasProps } from "@react-three/fiber";
import { createContext, Suspense, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";

type Props = { children: ReactNode; camera: CanvasProps["camera"]; label: string; still?: boolean };

const DrawnContext = createContext(() => {});

/** Stands beside the models of a scene: once they are loaded, the canvas may cover its picture. */
export function Drawn() {
  const drawn = useContext(DrawnContext);
  useEffect(drawn, [drawn]);
  return null;
}

function hasWebGL() {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

/** A canvas over a picture (the `.still` before it). It starts when it comes near the screen and rests
 * when it leaves it. Without WebGL, or with reduced motion for scenes that only move, the picture stays. */
export function Stage({ children, camera, label, still }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"waiting" | "drawn" | "none">("waiting");
  const [seen, setSeen] = useState(false);
  const [ready, setReady] = useState(false);
  const drawn = useCallback(() => setReady(true), []);

  useEffect(() => {
    const watcher = new IntersectionObserver(
      ([entry]) => {
        setSeen(entry.isIntersecting);
        if (!entry.isIntersecting) return;
        setState((now) => {
          if (now !== "waiting") return now;
          const calm = still && matchMedia("(prefers-reduced-motion: reduce)").matches;
          return calm || !hasWebGL() ? "none" : "drawn";
        });
      },
      { rootMargin: "200px" },
    );
    watcher.observe(box.current!);
    return () => watcher.disconnect();
  }, [still]);

  return (
    <div ref={box} className={`stage${ready ? " stage-ready" : ""}`} role="img" aria-label={label}>
      {state === "drawn" && (
        <Canvas
          flat
          className="stage-canvas"
          camera={camera}
          dpr={[1, 1.75]}
          frameloop={seen ? "always" : "never"}
          gl={{ antialias: true, powerPreference: "high-performance" }}
        >
          <DrawnContext value={drawn}>
            <Suspense fallback={null}>{children}</Suspense>
          </DrawnContext>
        </Canvas>
      )}
    </div>
  );
}
