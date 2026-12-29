"use client";

import { useTexture } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import type { Pin } from "@/lib/world";
import { Drawn, Stage } from "./stage";

/** The World Tour's toy planet, after game/shaders/globe_earth.gdshader and globe_air.gdshader. */

const rad = THREE.MathUtils.degToRad;
const SUN = new THREE.Vector3(-0.45, 0.5, 0.74).normalize();
const INK = "#0b1230";

const VERTEX = /* glsl */ `
  varying vec3 vOwn;
  varying vec3 vTurned;
  varying vec3 vNormal;
  varying vec3 vView;
  void main() {
    vOwn = position;
    vTurned = normalize(mat3(modelMatrix) * position);
    vec4 view = modelViewMatrix * vec4(position, 1.0);
    vNormal = normalize(normalMatrix * normal);
    vView = normalize(-view.xyz);
    gl_Position = projectionMatrix * view;
  }`;

const MAP = /* glsl */ `
  uniform vec3 uSun;
  varying vec3 vOwn;
  varying vec3 vTurned;
  varying vec3 vNormal;
  varying vec3 vView;
  const float TAU = 6.2831853;
  // where a point of the ball lies on the picture; the seam on the far side gets no blurred line
  vec2 mapAt(out vec2 dx, out vec2 dy) {
    vec3 p = normalize(vOwn);
    vec2 at = vec2(atan(p.x, p.z) / TAU + 0.5, 1.0 - acos(clamp(p.y, -1.0, 1.0)) / 3.14159265);
    dx = dFdx(at); dy = dFdy(at);
    dx.x -= floor(dx.x + 0.5);
    dy.x -= floor(dy.x + 0.5);
    return at;
  }
  float daylight() { return smoothstep(-0.55, 0.35, dot(vTurned, uSun)); }`;

const EARTH = /* glsl */ `
  uniform sampler2D uMap, uIds, uClouds;
  uniform float uDrift, uSelected, uWash;
  ${MAP}
  float covered(vec2 at) {
    vec2 size = vec2(textureSize(uIds, 0));
    vec2 p = at * size - 0.5;
    vec2 f = fract(p);
    vec2 i = floor(p);
    float c[4];
    for (int k = 0; k < 4; k++) {
      vec2 t = i + vec2(float(k % 2), float(k / 2));
      ivec2 cell = ivec2(int(mod(t.x, size.x)), int(clamp(t.y, 0.0, size.y - 1.0)));
      c[k] = abs(texelFetch(uIds, cell, 0).r * 255.0 - uSelected) < 0.5 ? 1.0 : 0.0;
    }
    return mix(mix(c[0], c[1], f.x), mix(c[2], c[3], f.x), f.y);
  }
  void main() {
    vec2 dx, dy;
    vec2 at = mapAt(dx, dy);
    vec3 c = textureGrad(uMap, at, dx, dy).rgb;
    c *= 1.0 - 0.24 * textureGrad(uClouds, at - vec2(uDrift + 0.006, -0.012), dx, dy).a;
    float inside = smoothstep(0.35, 0.65, covered(at));
    if (inside > 0.0) {
      float deep = inside;
      vec2 reach = 6.0 / vec2(textureSize(uIds, 0));
      for (int k = 0; k < 8; k++) {
        float turn = float(k) * TAU / 8.0;
        deep = min(deep, covered(at + vec2(cos(turn), sin(turn)) * reach));
      }
      c = mix(c, vec3(1.0, 0.62, 0.05), inside * 0.42 * uWash);
      c = mix(c, vec3(1.0), (inside - deep) * min(uWash * 1.4, 1.0));
    }
    c *= mix(vec3(0.42, 0.44, 0.76), vec3(1.0), daylight());
    float facing = max(dot(vNormal, vView), 0.0);
    c *= mix(vec3(0.62, 0.66, 0.9), vec3(1.0), smoothstep(0.34, 0.38, facing));
    gl_FragColor = vec4(c, 1.0);
    #include <colorspace_fragment>
  }`;

const CLOUDS = /* glsl */ `
  uniform sampler2D uClouds;
  ${MAP}
  void main() {
    vec2 dx, dy;
    vec2 at = mapAt(dx, dy);
    vec4 cloud = textureGrad(uClouds, at, dx, dy);
    gl_FragColor = vec4(cloud.rgb * mix(vec3(0.42, 0.46, 0.72), vec3(1.0), daylight()), cloud.a * smoothstep(0.1, 0.35, dot(vNormal, vView)));
    #include <colorspace_fragment>
  }`;

const AIR = /* glsl */ `
  varying vec2 vAt;
  void main() {
    float off = length(vAt);
    float px = fwidth(off);
    float ink = 1.0 - smoothstep(1.022 - px, 1.022 + px, off);
    float bright = 1.0 - smoothstep(1.05 - px, 1.05 + px, off);
    float thin = 1.0 - smoothstep(1.085 - px, 1.085 + px, off);
    vec3 c = mix(mix(vec3(0.24, 0.55, 1.0), vec3(0.62, 0.92, 1.0), bright), vec3(0.006, 0.012, 0.045), ink);
    gl_FragColor = vec4(c, max(max(ink, bright * 0.85), thin * 0.3));
    #include <colorspace_fragment>
  }`;

/** The map pin of the game, with the cup in it. */
function pinPicture(fill: string, cup: string) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const c = canvas.getContext("2d")!;
  c.lineJoin = "round";
  c.beginPath();
  c.moveTo(128, 246);
  c.bezierCurveTo(100, 200, 40, 160, 40, 98);
  c.arc(128, 98, 88, Math.PI, 0);
  c.bezierCurveTo(216, 160, 156, 200, 128, 246);
  c.closePath();
  c.fillStyle = fill;
  c.fill();
  c.lineWidth = 14;
  c.strokeStyle = INK;
  c.stroke();
  c.fillStyle = "#fff6da";
  c.beginPath();
  c.arc(128, 98, 62, 0, Math.PI * 2);
  c.fill();
  c.fillStyle = cup;
  c.beginPath();
  c.moveTo(98, 62); c.lineTo(158, 62); c.lineTo(152, 96); c.quadraticCurveTo(146, 112, 134, 114);
  c.lineTo(134, 126); c.lineTo(150, 132); c.lineTo(106, 132); c.lineTo(122, 126); c.lineTo(122, 114);
  c.quadraticCurveTo(110, 112, 104, 96);
  c.closePath();
  c.fill();
  c.lineWidth = 7;
  c.strokeStyle = cup;
  c.beginPath(); c.arc(98, 80, 12, Math.PI * 0.5, Math.PI * 1.5); c.stroke();
  c.beginPath(); c.arc(158, 80, 12, -Math.PI * 0.5, Math.PI * 0.5); c.stroke();
  c.fillStyle = "#20242c";
  c.fillRect(100, 132, 56, 12);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

/** The game's mark of a locked country: a small padlock on a disc. */
function lockPicture(fill: string) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const c = canvas.getContext("2d")!;
  const disc = (r: number, colour: string) => { c.fillStyle = colour; c.beginPath(); c.arc(64, 64, r, 0, Math.PI * 2); c.fill(); };
  disc(62, INK);
  disc(52, fill);
  c.fillStyle = c.strokeStyle = INK;
  c.lineWidth = 10;
  c.beginPath();
  c.arc(64, 54, 17, Math.PI, 0);
  c.stroke();
  c.fillRect(38, 54, 52, 40);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

const spot = (lat: number, lon: number) =>
  new THREE.Vector3(Math.sin(rad(lon)) * Math.cos(rad(lat)), Math.sin(rad(lat)), Math.cos(rad(lon)) * Math.cos(rad(lat)));

type Props = { open: Pin[]; locked: Pin[]; /** counted through the open pins, then the locked ones */ selected: number; onSelect: (i: number) => void };

function Planet({ open, locked, selected, onSelect }: Props) {
  const countries = useMemo(() => [...open, ...locked], [open, locked]);
  const [map, ids, clouds] = useTexture(["/world/earth.webp", "/world/ids.webp", "/world/clouds.webp"], ([map, ids, clouds]) => {
    for (const t of [map, clouds]) {
      t.colorSpace = THREE.SRGBColorSpace;
      t.wrapS = THREE.RepeatWrapping;
      t.anisotropy = 8;
    }
    ids.minFilter = ids.magFilter = THREE.NearestFilter;
    ids.generateMipmaps = false;
  });
  const gl = useThree((s) => s.gl);
  const ball = useRef<THREE.Group>(null);
  const pins = useRef<(THREE.Sprite | null)[]>([]);
  const cloudBall = useRef<THREE.Mesh>(null);
  // where the globe is looking, and where it is going: longitude and latitude in radians
  const look = useRef({ x: rad(-25), y: rad(8), toX: rad(-25), toY: rad(8) });

  const { earth, sky, air } = useMemo(() => {
    const shared = { uSun: { value: SUN }, uClouds: { value: clouds } };
    return {
      earth: new THREE.ShaderMaterial({
        vertexShader: VERTEX, fragmentShader: EARTH,
        uniforms: { ...shared, uMap: { value: map }, uIds: { value: ids }, uDrift: { value: 0 }, uSelected: { value: 0 }, uWash: { value: 0 } },
      }),
      sky: new THREE.ShaderMaterial({ vertexShader: VERTEX, fragmentShader: CLOUDS, uniforms: shared, transparent: true, depthWrite: false }),
      air: new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, fragmentShader: AIR,
        vertexShader: `varying vec2 vAt; void main() { vAt = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      }),
    };
  }, [map, ids, clouds]);
  const pictures = useMemo(() => ({
    open: pinPicture("#2f7bff", "#3d6fd0"), chosen: pinPicture("#ffb60a", "#e09a00"),
    locked: lockPicture("#8d9ab5"), chosenLock: lockPicture("#ffb60a"),
  }), []);
  const spots = useMemo(() => countries.map(({ lat, lon }) => spot(lat, lon)), [countries]);

  useEffect(() => {
    const { lat, lon } = countries[selected];
    const to = look.current;
    // the short way round
    const turns = Math.round((to.x - rad(lon)) / (Math.PI * 2));
    to.toX = rad(lon) + turns * Math.PI * 2;
    to.toY = THREE.MathUtils.clamp(rad(lat), -0.95, 0.95) * 0.85;
    earth.uniforms.uSelected.value = countries[selected].onMap;
    earth.uniforms.uWash.value = 0;
  }, [countries, selected, earth]);

  // drag to turn; a finger moving up or down still scrolls the page
  useEffect(() => {
    const el = gl.domElement;
    el.style.touchAction = "pan-y";
    let from: { x: number; y: number } | null = null;
    const down = (e: PointerEvent) => { from = { x: e.clientX, y: e.clientY }; };
    const move = (e: PointerEvent) => {
      if (!from) return;
      const scale = 3.2 / el.clientHeight;
      const to = look.current;
      to.toX -= (e.clientX - from.x) * scale;
      if (e.pointerType === "mouse") to.toY = THREE.MathUtils.clamp(to.toY + (e.clientY - from.y) * scale, -1.1, 1.1);
      from = { x: e.clientX, y: e.clientY };
    };
    const up = () => { from = null; };
    el.addEventListener("pointerdown", down);
    addEventListener("pointermove", move);
    addEventListener("pointerup", up);
    addEventListener("pointercancel", up);
    return () => {
      el.removeEventListener("pointerdown", down);
      removeEventListener("pointermove", move);
      removeEventListener("pointerup", up);
      removeEventListener("pointercancel", up);
    };
  }, [gl]);

  useFrame(({ camera, clock }, delta) => {
    const step = Math.min(delta, 0.05);
    const l = look.current;
    l.x = THREE.MathUtils.damp(l.x, l.toX, 4.5, step);
    l.y = THREE.MathUtils.damp(l.y, l.toY, 4.5, step);
    ball.current!.rotation.set(l.y, -l.x, 0);
    ball.current!.updateMatrixWorld();
    const drift = clock.elapsedTime * 0.004;
    cloudBall.current!.rotation.y = drift * Math.PI * 2;
    earth.uniforms.uDrift.value = drift;
    earth.uniforms.uWash.value = Math.min(1, earth.uniforms.uWash.value + step * 2);
    pins.current.forEach((pin, i) => {
      if (!pin) return;
      const at = spots[i].clone().applyMatrix4(ball.current!.matrixWorld);
      const toEye = camera.position.clone().sub(at).normalize();
      const facing = at.normalize().dot(toEye);
      pin.visible = facing > 0.12;
      const size = (i >= open.length ? (i === selected ? 0.2 : 0.1) : i === selected ? 0.42 : 0.24) * THREE.MathUtils.smoothstep(facing, 0.12, 0.3);
      const now = THREE.MathUtils.damp(pin.scale.x, size, 9, step);
      pin.scale.setScalar(Math.max(now, 0.001));
    });
  });

  return (
    <>
      <mesh material={air} position-z={-0.02} renderOrder={-1}>
        <planeGeometry args={[2.4, 2.4]} />
      </mesh>
      <group ref={ball}>
        <mesh material={earth}><sphereGeometry args={[1, 96, 64]} /></mesh>
        <mesh ref={cloudBall} material={sky} scale={1.025} renderOrder={2}><sphereGeometry args={[1, 96, 64]} /></mesh>
        {spots.map((at, i) => (
          <sprite
            key={countries[i].onMap}
            ref={(s) => { pins.current[i] = s; }}
            position={at}
            center={new THREE.Vector2(0.5, 0.04)}
            renderOrder={i === selected ? 6 : i < open.length ? 5 : 4}
            onClick={(e) => { e.stopPropagation(); onSelect(i); }}
            onPointerOver={() => { gl.domElement.style.cursor = "pointer"; }}
            onPointerOut={() => { gl.domElement.style.cursor = "grab"; }}
          >
            <spriteMaterial map={i < open.length ? (i === selected ? pictures.chosen : pictures.open) : i === selected ? pictures.chosenLock : pictures.locked} depthTest={false} transparent />
          </sprite>
        ))}
      </group>
    </>
  );
}

export default function Globe(props: Props) {
  return (
    <Stage
      label="A drawn globe with cups on the open countries of the World Tour and padlocks on the others. Drag to turn it."
      camera={{ fov: 25.5, near: 1, far: 20, position: [0, 0, 5.45] }}
    >
      <Planet {...props} />
      <Drawn />
    </Stage>
  );
}
