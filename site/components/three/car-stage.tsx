"use client";

import { OrbitControls } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { Suspense, useEffect, useRef, type RefObject } from "react";
import * as THREE from "three";
import { Car } from "./car";
import { Shadow } from "./shadow";
import { Drawn, Stage } from "./stage";
import { air } from "./toon";
import { Workshop } from "./workshop";

/** The garage: the game's workshop, with the car on rollers and its wheels turning with the engine. */

const AIR = { ...air([-0.35, 0.8, 0.7], "#ffeed6", "#d8c4c0"), uSoft: { value: 1 } };
const DECK = 0.24; // m, the height the car stands at

function Scene({ slug, paint, rpm }: { slug: string; paint: string; rpm: RefObject<number> }) {
  const spin = useRef(0);
  const body = useRef<THREE.Group>(null);
  const portrait = useThree((s) => s.size.width < s.size.height * 1.2);
  const phone = useThree((s) => s.size.width < 700);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useEffect(() => {
    camera.fov = portrait ? 48 : 38;
    camera.updateProjectionMatrix();
  }, [camera, portrait]);
  useFrame(({ clock }) => {
    spin.current = Math.max(0, rpm.current - 900) / 55;
    // the engine shakes the car a little on its springs
    const shake = Math.min(rpm.current / 9000, 1) * 0.006;
    body.current!.position.y = DECK + Math.sin(clock.elapsedTime * 60) * shake;
  });
  return (
    <>
      <Workshop spin={spin} mirror={!phone} />
      <group ref={body} rotation-y={Math.PI / 2}>
        <group scale={[0.86, 1, 0.94]}><Shadow /></group>{/* between the deck's yellow sides */}
        <Suspense fallback={null}><Car key={slug} slug={slug} paint={paint} air={AIR} spin={spin} /><Drawn /></Suspense>
      </group>
      <OrbitControls
        target={[0, 0.85, 0]}
        enablePan={false}
        enableZoom={false}
        minPolarAngle={1.15}
        maxPolarAngle={1.48}
        rotateSpeed={0.7}
        autoRotate={!matchMedia("(prefers-reduced-motion: reduce)").matches}
        autoRotateSpeed={0.9}
      />
      <PanY />
    </>
  );
}

/** OrbitControls takes every touch; give the up and down ones back to the page. */
function PanY() {
  const gl = useThree((s) => s.gl);
  useFrame(() => {
    if (gl.domElement.style.touchAction !== "pan-y") gl.domElement.style.touchAction = "pan-y";
  });
  return null;
}

export default function CarStage({ slug, paint, name, rpm }: { slug: string; paint: string; name: string; rpm: RefObject<number> }) {
  return (
    <Stage
      label={`${name} in 3D. Drag to turn it.`}
      camera={{ fov: 38, near: 0.3, far: 60, position: [-3.2, 2.1, 6.6] }}
    >
      <Scene slug={slug} paint={paint} rpm={rpm} />
    </Stage>
  );
}
