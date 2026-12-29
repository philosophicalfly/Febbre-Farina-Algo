"use client";

import { useGLTF } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useEffect, useMemo, type RefObject } from "react";
import * as THREE from "three";
import { ink, toon, type Air } from "./toon";

const OUTLINED = ["Paint", "Trim", "Rubber", "Accent"];
const SEAT = "#9a6a3c";

type Props = { slug: string; paint: string; air: Air; /** radians a second the wheels turn */ spin: RefObject<number> };

/** One of the game's cars in the game's materials, chosen by the names the model gives its parts. */
export function Car({ slug, paint, air, spin }: Props) {
  const { scene } = useGLTF(`/models/${slug}.glb`);

  const { model, wheels, body, outline } = useMemo(() => {
    const model = scene.clone(true);
    const body = toon(air, { color: paint, sheen: 0.28 });
    const outline = ink(air);
    const look = (name: string, color: string) => {
      if (name === "Paint") return body;
      if (name === "Window") return toon(air, { color: "#10151d", sheen: 1.6, opacity: 0.8 });
      if (name === "Seat") return toon(air, { color: SEAT });
      if (name === "HeadLight") return toon(air, { color: "#fff3cf", glow: 0.55 });
      if (name === "TailLight") return toon(air, { color: "#ff2a22", glow: 0.45 });
      return toon(air, { color, sheen: name === "Chrome" || name === "Rim" ? 0.8 : 0 });
    };
    const meshes: THREE.Mesh[] = [];
    model.traverse((o) => { if (o instanceof THREE.Mesh) meshes.push(o); });
    for (const mesh of meshes) {
      const source = mesh.material as THREE.MeshStandardMaterial;
      mesh.material = look(source.name, `#${source.color.getHexString()}`);
      if (source.name === "Window") mesh.renderOrder = 1;
      if (!OUTLINED.includes(source.name)) continue;
      const line = new THREE.Mesh(mesh.geometry, outline);
      line.position.copy(mesh.position);
      line.quaternion.copy(mesh.quaternion);
      line.scale.copy(mesh.scale);
      mesh.parent?.add(line);
    }
    const wheels = ["FL", "FR", "RL", "RR"].flatMap((at) => model.getObjectByName(`Wheel_${at}`) ?? []);
    return { model, wheels, body, outline };
    // the paint is changed below without building the car again
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, air]);

  useEffect(() => {
    body.uniforms.uColor.value.set(paint);
  }, [body, paint]);

  useEffect(() => () => {
    model.traverse((o) => { if (o instanceof THREE.Mesh) (o.material as THREE.Material).dispose(); });
  }, [model]);

  useFrame(({ gl }, delta) => {
    gl.getDrawingBufferSize(outline.uniforms.uSize.value);
    outline.uniforms.uWidth.value = Math.max(1.5, outline.uniforms.uSize.value.y / 560);
    for (const wheel of wheels) wheel.rotateX(-spin.current * Math.min(delta, 0.05));
  });

  return <primitive object={model} />;
}
