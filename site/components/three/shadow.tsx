"use client";

import { useMemo } from "react";
import * as THREE from "three";

/** A dark soft patch under the car, long towards the camera as the sun stands ahead. */
export function Shadow() {
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        vertexShader: `varying vec2 vUv; void main() { vUv = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        fragmentShader: `varying vec2 vUv; void main() { vec2 p = pow(abs(vUv), vec2(4.0)); gl_FragColor = vec4(0.02, 0.01, 0.04, 0.72 * (1.0 - smoothstep(0.25, 1.0, p.x + p.y))); }`,
      }),
    [],
  );
  return (
    <mesh material={material} rotation-x={-Math.PI / 2} position={[0, 0.02, 0.15]}>
      <planeGeometry args={[2.5, 5.4]} />
    </mesh>
  );
}
