"use client";

import { useGLTF, useTexture } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import * as THREE from "three";
import { Car } from "./car";
import { Shadow } from "./shadow";
import { Drawn, Stage } from "./stage";
import { air, BEND, THROUGH_AIR, toon } from "./toon";

/** The first screen: the title car on a coast road at sunset, in the light of the game's own sunset
 * (game/tools/febbre/skies.py). The car stands still; the world comes past it and bends. */

const SPEED = 46; // m/s
const LENGTH = 460; // m of road ahead
const ROAD = 7.4; // m, half its width
const SKY = { top: "#4c3e94", horizon: "#ff824c", sun: "#ff9c54" };
const SUN: [number, number, number] = [0.42, 0.13, -1];
/** Where the camera stands, and the height it looks at. On phones the car stays above the words. */
const VIEWS = {
  wide: [-1.5, 1.7, 7.4, 1.35],
  phone: [0.9, 1.9, 9, 0.5],
  shortPhone: [0.9, 1.9, 10.5, -0.4],
};
const AIR = air([0.7, 0.62, 0.35], "#ffd2a4", "#a58fbf", "#f5804f", [120, 430]);
AIR.uAir.value.set(...new THREE.Vector3(...SUN).normalize().toArray(), 0.6); // a sunset's share (sun_air.gd)
AIR.uAirColour.value.set("#ff7430");
/** Shafts of sun between the shadows: metres of road between two, how many a phone and a computer draw,
 * and a gold that shows before the orange sky. */
const SHAFTS = { every: 9, phone: 24, wide: 50, colour: "#ffb866" };

// the roadside: [model, metres from the middle, metres between two, turn, size]
const ROADSIDE: [name: string, x: number, every: number, turn: number, size: number, from?: number][] = [
  ["white_wall", 9.6, 12, Math.PI / 2, 1],
  ["iron_lamps", 11.2, 46, 0, 1.15, 10],
  ["coconut_palm", 13.5, 46, 2.6, 1, 32],
  ["bougainvillea", -10.4, 15, 0, 1.2],
  ["iron_lamps", -11.4, 46, 0, 1.15, 33],
  ["stone_pine", -19, 77, 0.4, 1.15, 20],
  ["cypress", -14.5, 33, 0, 0.95, 8],
  ["medit_rose", -24, 92, Math.PI / 2, 1.25, 2],
  ["medit_cream", -25, 92, Math.PI / 2, 1.25, 33],
  ["medit_ochre", -24, 92, Math.PI / 2, 1.25, 63],
  ["yacht", 74, 230, 0.8, 1.5, 120],
  ["white_sails", 120, 230, 0.3, 1.8, 40],
  ["sea_rocks", 44, 153, 1.2, 1, 60],
];

const QUAD = /* glsl */ `
  varying vec2 vAt;
  void main() { vAt = position.xy; gl_Position = vec4(position.xy, 1.0, 1.0); }`;

function Sky() {
  const [clouds, range] = useTexture(["/world/sky-clouds.webp", "/world/sky-range.webp"], (loaded) => {
    for (const t of loaded) t.wrapS = THREE.RepeatWrapping;
  });
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        depthWrite: false,
        depthTest: false,
        uniforms: {
          uClouds: { value: clouds }, uRange: { value: range }, uTime: { value: 0 }, uAirColour: AIR.uAirColour,
          uTop: { value: new THREE.Color(SKY.top) }, uHorizon: { value: new THREE.Color(SKY.horizon) }, uSunColour: { value: new THREE.Color(SKY.sun) },
          uSunAt: { value: new THREE.Vector2() }, uTan: { value: new THREE.Vector2() }, uTilt: { value: 0 },
        },
        vertexShader: QUAD,
        fragmentShader: /* glsl */ `
          uniform sampler2D uClouds, uRange;
          uniform vec3 uTop, uHorizon, uSunColour, uAirColour;
          uniform vec2 uSunAt, uTan;
          uniform float uTime, uTilt;
          varying vec2 vAt;
          float disc(float off, float r) { float px = fwidth(off); return smoothstep(r + px, r - px, off); }
          float cut(float v) { float px = clamp(fwidth(v), 0.02, 0.5); return smoothstep(0.5 - px, 0.5 + px, v); }
          void main() {
            // how far to the side and up this pixel looks, on a flat backdrop
            vec2 look = vec2(vAt.x * uTan.x, vAt.y * uTan.y + uTilt);
            float up = clamp(look.y, 0.0, 1.4);
            float deep = 1.0 - pow(1.0 - min(up / 0.95, 1.0), 2.0);
            deep = mix(deep, floor(deep * 9.0) / 9.0, 0.6);
            vec3 c = mix(uHorizon, uTop, deep);
            float off = distance(look, uSunAt);
            float turn = atan(look.y - uSunAt.y, look.x - uSunAt.x);
            float ray = smoothstep(0.55, 0.62, 0.5 + 0.3 * sin(turn * 11.0) + 0.2 * sin(turn * 17.0 + 2.0));
            float glow = max(1.0 - off / 1.5, 0.0);
            c = mix(c, uAirColour, 0.6 * glow * glow * (1.0 - smoothstep(0.0, 0.6, look.y)));
            c = mix(c, uSunColour, ray * 0.13 * (1.0 - smoothstep(0.1, 0.8, off)));
            c = mix(c, uSunColour, 0.2 * disc(off, 0.17));
            c = mix(c, uSunColour, 0.4 * disc(off, 0.115));
            c = mix(c, vec3(1.0, 0.62, 0.22), disc(off, 0.078));
            c = mix(c, vec3(1.0, 0.86, 0.5), disc(off, 0.064));
            float round_ = look.x / 6.2832;
            if (look.y > 0.0 && look.y < 0.8) {
              vec4 cloud = texture2D(uClouds, vec2(round_ + 0.16 + uTime * 0.0006, look.y / 0.8));
              vec3 tone = mix(vec3(0.62, 0.32, 0.46), vec3(1.0, 0.78, 0.56), step(0.5, cloud.r));
              c = mix(c, tone, cut(cloud.a));
            }
            float high = look.y / 0.31;
            if (high > 0.0 && high < 1.0) {
              vec3 far = texture2D(uRange, vec2(round_ + 0.37, high * 0.5)).rgb;
              c = mix(c, mix(vec3(0.42, 0.2, 0.36), vec3(0.66, 0.3, 0.34), cut(far.g)), cut(far.r));
              vec3 near = texture2D(uRange, vec2(round_ + 0.02, 0.5 + high * 0.5)).rgb;
              c = mix(c, mix(vec3(0.2, 0.1, 0.24), vec3(0.36, 0.16, 0.26), cut(near.g)), cut(near.r));
            }
            gl_FragColor = vec4(c, 1.0);
            #include <colorspace_fragment>
          }`,
      }),
    [clouds, range],
  );
  useFrame(({ camera, clock }) => {
    const u = material.uniforms;
    const { fov, aspect } = camera as THREE.PerspectiveCamera;
    const tall = Math.tan(THREE.MathUtils.degToRad(fov / 2));
    const ahead = camera.getWorldDirection(new THREE.Vector3());
    const turn = Math.atan2(ahead.x, -ahead.z);
    u.uTan.value.set(tall * aspect, tall);
    u.uTilt.value = ahead.y / Math.hypot(ahead.x, ahead.z);
    u.uSunAt.value.set(SUN[0] - turn, SUN[1]);
    u.uTime.value = clock.elapsedTime;
  });
  return (
    <mesh material={material} frustumCulled={false} renderOrder={-10}>
      <planeGeometry args={[2, 2]} />
    </mesh>
  );
}

/** Road, kerbs, land on the left and sea on the right: one long sheet that bends with the scene. */
function Ground({ travelled }: { travelled: { current: number } }) {
  const asphalt = useTexture("/world/asphalt.webp", (t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = 8;
  });
  const geometry = useMemo(() => new THREE.PlaneGeometry(1400, LENGTH + 30, 1, 90).rotateX(-Math.PI / 2).translate(0, 0, -LENGTH / 2 + 15), []);
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: { ...AIR, uAsphalt: { value: asphalt }, uGone: { value: 0 }, uTime: { value: 0 }, uRoad: { value: ROAD }, uMiddle: { value: 1 } },
        vertexShader: /* glsl */ `
          varying vec3 vOwn;
          varying vec3 vWorld;
          ${BEND}
          void main() {
            vOwn = position;
            vec4 world = bent(modelMatrix * vec4(position, 1.0));
            vWorld = world.xyz;
            gl_Position = projectionMatrix * viewMatrix * world;
          }`,
        fragmentShader: /* glsl */ `
          uniform sampler2D uAsphalt;
          uniform vec3 uFog;
          uniform vec2 uFogRange;
          uniform float uGone, uTime, uRoad, uMiddle;
          ${THROUGH_AIR}
          varying vec3 vOwn;
          varying vec3 vWorld;
          float line(float x, float at, float half_) { float px = fwidth(x); return smoothstep(half_ + px, half_ - px, abs(x - at)); }
          void main() {
            float x = vOwn.x;
            float along = vOwn.z - uGone;
            vec3 road = vec3(0.05, 0.038, 0.06) * (0.75 + 0.75 * texture2D(uAsphalt, vec2(x, along) / 9.0).r);
            float dash = step(fract(along / 11.0), 0.45);
            vec3 paint = vec3(0.95, 0.74, 0.62);
            road = mix(road, paint, line(x, 0.0, 0.1) * dash * uMiddle);
            road = mix(road, paint, line(abs(x), uRoad - 0.55, 0.11));
            vec3 kerb = mix(vec3(0.72, 0.012, 0.018), vec3(0.9, 0.72, 0.62), step(0.5, fract(along / 5.0)));
            vec3 land = mix(vec3(0.33, 0.17, 0.075), vec3(0.25, 0.14, 0.07), step(0.5, fract(along / 26.0 + 0.12 * sin(x * 0.4))));
            float ripple = step(0.93, sin(along * 0.22 + sin(x * 0.12) * 2.5) * cos(x * 0.09 + uTime * 0.25));
            vec3 sea = mix(vec3(0.17, 0.12, 0.34), vec3(0.95, 0.38, 0.2), 0.32 + 0.6 * ripple);
            // the sun's path on the water
            float glitter = step(0.35, sin(along * 0.9 + uTime * 1.5) * sin(x * 0.35)) * (1.0 - smoothstep(0.0, 70.0, abs(x - 80.0 - (-vWorld.z) * 0.3)));
            sea = mix(sea, vec3(1.0, 0.62, 0.3), glitter * 0.75);
            float edge = fwidth(x);
            vec3 c = mix(road, kerb, smoothstep(uRoad - edge, uRoad + edge, abs(x)));
            c = mix(c, land, smoothstep(uRoad + 0.9 - edge, uRoad + 0.9 + edge, abs(x)));
            c = mix(c, vec3(0.62, 0.36, 0.2), step(17.0, x));
            c = mix(c, vec3(1.0, 0.8, 0.66), step(21.0 + 0.6 * sin(along * 0.2 + uTime), x));
            c = mix(c, sea, step(22.2 + 0.8 * sin(along * 0.2 + uTime), x));
            c = mix(c, uFog, smoothstep(uFogRange.x, uFogRange.y, length(cameraPosition - vWorld)) * 0.94);
            c = throughAir(c, vWorld - cameraPosition);
            gl_FragColor = vec4(c, 1.0);
            #include <colorspace_fragment>
          }`,
      }),
    [asphalt],
  );
  useFrame(({ clock, size }) => {
    // on a phone the words stand where the middle line would run
    material.uniforms.uMiddle.value = size.width < size.height ? 0 : 1;
    material.uniforms.uGone.value = travelled.current;
    material.uniforms.uTime.value = clock.elapsedTime;
  });
  return <mesh geometry={geometry} material={material} frustumCulled={false} />;
}

const place = new THREE.Object3D();

function Roadside({ travelled }: { travelled: { current: number } }) {
  const { nodes } = useGLTF("/models/scenery.glb");
  const material = useMemo(() => toon(AIR, { vertexColors: true, flat: true }), []);
  const rows = useMemo(
    () =>
      ROADSIDE.map(([name, x, every, turn, size, from = 0]) => {
        const source = nodes[name] as THREE.Mesh;
        const count = Math.ceil(LENGTH / every);
        // the packed model keeps its scale on its node: put it into the points once
        const geometry = source.geometry.clone();
        const mesh = new THREE.InstancedMesh(geometry, material, count);
        mesh.frustumCulled = false;
        return { mesh, own: source.matrixWorld.clone(), x, every, turn, size, from, span: count * every };
      }),
    [nodes, material],
  );
  useFrame(() => {
    for (const { mesh, own, x, every, turn, size, from, span } of rows) {
      for (let i = 0; i < mesh.count; i++) {
        const along = (((i * every + from - travelled.current) % span) + span) % span;
        const n = Math.round((i * every + from) / every); // a stone's own turn and size never change
        place.position.set(x + Math.sin(n * 7.3) * 0.02 * Math.abs(x), 0, 14 - along);
        place.rotation.y = turn + (every > 12 ? Math.sin(n * 3.1) * 0.12 : 0);
        place.scale.setScalar(size * (every > 12 ? 1 + Math.sin(n * 5.7) * 0.1 : 1));
        place.updateMatrix();
        mesh.setMatrixAt(i, place.matrix.multiply(own));
      }
      mesh.instanceMatrix.needsUpdate = true;
    }
  });
  return rows.map(({ mesh }, i) => <primitive key={i} object={mesh} />);
}

/** Shafts of sunlight beside the road (game/shaders/sun_beam.gdshader): soft strips that stand along the sun's
 * rays and turn about them to face the eye. */
function Shafts({ travelled, count }: { travelled: { current: number }; count: number }) {
  const mesh = useMemo(() => {
    const material = new THREE.ShaderMaterial({
      uniforms: { ...AIR, uGone: { value: 0 }, uSpan: { value: count * SHAFTS.every }, uGold: { value: new THREE.Color(SHAFTS.colour) } },
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: /* glsl */ `
        uniform vec4 uAir;
        uniform float uGone, uSpan;
        attribute vec4 aFoot; // metres aside and along the road, half its width, its length
        varying vec2 vAt;
        varying float vLight;
        ${BEND}
        void main() {
          vec3 rays = normalize(uAir.xyz + vec3(0.0, 0.9, 0.0));
          vec3 foot = bent(vec4(aFoot.x, 0.0, 12.0 - mod(aFoot.y - uGone, uSpan), 1.0)).xyz;
          vec3 toEye = cameraPosition - foot;
          float far = length(toEye);
          vec3 aside = cross(rays, toEye / far);
          float across = length(aside);
          float forward = max(dot(-toEye / far, uAir.xyz), 0.0);
          vLight = 1.1 * uAir.w * (0.3 + 0.7 * forward) * smoothstep(0.1, 0.4, across) * smoothstep(8.0, 25.0, far) * (1.0 - smoothstep(0.55, 0.9, far / uSpan));
          vAt = vec2(position.x, position.y * 0.5 + 0.5);
          vec3 world = foot + rays * vAt.y * aFoot.w + aside / max(across, 0.001) * vAt.x * aFoot.z;
          gl_Position = projectionMatrix * viewMatrix * vec4(world, 1.0);
        }`,
      fragmentShader: /* glsl */ `
        uniform vec3 uGold;
        varying vec2 vAt;
        varying float vLight;
        void main() {
          float soft = 1.0 - vAt.x * vAt.x;
          gl_FragColor = vec4(uGold, vLight * soft * soft * smoothstep(0.0, 0.5, vAt.y) * (1.0 - smoothstep(0.45, 1.0, vAt.y)));
          #include <colorspace_fragment>
        }`,
    });
    const dice = (i: number, k: number) => Math.abs(Math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1;
    const feet = Array.from({ length: count }, (_, i) => [
      (i % 3 === 0 ? 1 : -1) * (10 + dice(i, 1) * 15), i * SHAFTS.every + dice(i, 2) * 5, 0.7 + dice(i, 3) * 1.9, 18 + dice(i, 4) * 16,
    ]);
    const geometry = new THREE.InstancedBufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    geometry.setIndex([0, 1, 2, 0, 2, 3]);
    geometry.setAttribute("aFoot", new THREE.InstancedBufferAttribute(new Float32Array(feet.flat()), 4));
    geometry.instanceCount = count;
    const mesh = new THREE.Mesh(geometry, material);
    mesh.frustumCulled = false;
    return mesh;
  }, [count]);
  useFrame(() => {
    mesh.material.uniforms.uGone.value = travelled.current;
  });
  return <primitive object={mesh} />;
}

function Scene() {
  const travelled = useRef(0);
  const spin = useRef(SPEED / 0.31);
  const car = useRef<THREE.Group>(null);
  const pointer = useThree((s) => s.pointer);
  const portrait = useThree((s) => s.size.width < s.size.height);
  const short = useThree((s) => s.size.width > s.size.height * 0.58);

  useFrame(({ camera, clock }, delta) => {
    const t = clock.elapsedTime;
    const step = Math.min(delta, 0.05);
    travelled.current += SPEED * step;
    const bend = Math.sin(t * 0.17) * 0.00042 + Math.sin(t * 0.071 + 1) * 0.00026;
    AIR.uBend.value = bend;
    // the car leans into what the road does, and moves a little towards the pointer
    const body = car.current!;
    const side = (portrait ? 0 : 1.7) + bend * 1500 + pointer.x * 0.7;
    const yaw = -bend * 260 - (side - body.position.x) * 0.12;
    body.position.x = THREE.MathUtils.damp(body.position.x, side, 2.2, step);
    body.position.y = Math.sin(t * 23) * 0.004;
    body.rotation.y = THREE.MathUtils.damp(body.rotation.y, yaw, 4, step);
    body.rotation.z = THREE.MathUtils.damp(body.rotation.z, bend * 45, 4, step);
    const [x, y, z, aim] = VIEWS[portrait ? (short ? "shortPhone" : "phone") : "wide"];
    camera.position.set(x + pointer.x * 0.25, y + pointer.y * 0.12, z);
    camera.lookAt(portrait ? 0 : -0.6, aim, -8);
  });

  return (
    <>
      <Sky />
      <Ground travelled={travelled} />
      <Roadside travelled={travelled} />
      <Shafts travelled={travelled} count={portrait ? SHAFTS.phone : SHAFTS.wide} />
      <group ref={car}>
        <Shadow />
        <Car slug="fido_cupola" paint="#cf1420" air={AIR} spin={spin} />
      </group>
    </>
  );
}

export default function HeroRoad() {
  return (
    <Stage
      still
      label="A red coupé drives along a coast road at sunset, past palms, lamps and painted houses"
      camera={{ fov: 46, near: 0.3, far: 900, position: [-1.5, 1.7, 7.4] }}
    >
      <Scene />
      <Drawn />
    </Stage>
  );
}
