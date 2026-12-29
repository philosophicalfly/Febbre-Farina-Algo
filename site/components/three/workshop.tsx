"use client";

import { useGLTF, useTexture } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useEffect, useMemo, useRef, type RefObject } from "react";
import * as THREE from "three";

/** The game's workshop in evening light, after game/shaders/workshop.gdshader, workshop_floor.gdshader and
 * window_shaft.gdshader. The room is one model whose vertex colour says in its alpha what a thing is made of.
 * All measures are the game's own (game/scripts/ui/widgets/garage_view.gd). */

const BACK = -13; // m, the far wall
const FRONT = 12;
const LAMPS = [[-2.6, 3.8, -1.6], [2.6, 3.8, -1.6], [-2.6, 3.8, -6], [2.6, 3.8, -6], [-6, 3.8, -10], [6, 3.8, -10], [0, 3.8, 7]].map(
  ([x, y, z]) => new THREE.Vector3(x, y, z),
);
const WINDOWS = [-9.5, -6.4, 6.4, 9.5];
const SUN_RAY = new THREE.Vector3(0.12, -0.42, 0.9); // the way the evening falls in
const DUSK = "#ff7a2c";
const ROLLERS = [-1.48, -1.06, 1.07, 1.49].flatMap((x) => [-0.74, 0.74].map((z) => [x, 0.1, z] as const));
const MOTES = 60;

const LIGHT = /* glsl */ `
  const int LAMPS = 7;
  uniform sampler2D uGrain, uFloorDark, uWallDark;
  uniform vec3 uLamps[LAMPS];
  uniform vec3 uLampColour, uDusk, uSunRay;
  uniform float uWindows[4];
  const float WALL_Z = ${BACK.toFixed(1)};
  const vec2 WINDOW_HALF = vec2(1.05, 0.65);
  const float WINDOW_Y = 3.3;

  float sunbeam(vec3 at) {
    vec2 from = at.xy - uSunRay.xy * (at.z - WALL_Z) / uSunRay.z;
    float light = 0.0;
    for (int i = 0; i < 4; i++) {
      vec2 off = vec2(from.x - uWindows[i], from.y - WINDOW_Y);
      vec2 pane = smoothstep(WINDOW_HALF + 0.07, WINDOW_HALF - 0.07, abs(off));
      float bars = smoothstep(0.02, 0.09, abs(off.y)) * smoothstep(0.02, 0.09, abs(abs(off.x) - 0.52)) * smoothstep(0.02, 0.09, abs(off.x));
      light += pane.x * pane.y * bars;
    }
    return light;
  }
  vec3 roomLight(vec3 at, vec3 n) {
    vec3 sum = mix(vec3(0.17, 0.14, 0.16), vec3(0.3, 0.27, 0.31), n.y * 0.5 + 0.5);
    for (int i = 0; i < LAMPS; i++) {
      vec3 to = uLamps[i] - at;
      float far = length(to);
      to /= far;
      float shade = smoothstep(0.12, 0.62, to.y); // the lampshade keeps it off the walls above
      float lit = clamp(dot(n, to) * 0.75 + 0.25, 0.0, 1.0);
      sum += uLampColour * lit * (0.2 + shade) * 2.3 / (1.0 + far * far * 0.13);
    }
    float bright = max(sum.r, 0.001);
    sum *= mix(1.0, (floor(bright * 6.0) + smoothstep(0.35, 0.65, fract(bright * 6.0))) / 6.0 / bright, 0.45);
    return sum + uDusk * sunbeam(at) * clamp(dot(n, -uSunRay), 0.0, 1.0) * 2.2;
  }
  // darkness where things meet the floor and the far wall
  float contact(vec3 at, vec3 n) {
    float dark = texture2D(uFloorDark, vec2(at.x + n.x * 0.3 + 12.0, at.z + n.z * 0.3 - WALL_Z + 0.5) / vec2(24.0, 26.0)).r;
    float low = n.y > 0.7 ? 1.0 - smoothstep(0.02, 0.1, at.y) : 1.0 - smoothstep(0.0, 1.1, at.y);
    float open = 1.0 - (n.y > 0.7 ? 0.72 : 0.5) * dark * low;
    open *= 1.0 - 0.35 * (1.0 - abs(n.y)) * (1.0 - smoothstep(0.0, 0.5, at.y));
    float onWall = step(0.5, n.z) * (1.0 - smoothstep(0.12, 0.2, at.z - WALL_Z));
    return open * (1.0 - 0.6 * onWall * texture2D(uWallDark, vec2(at.x + 12.0, at.y + 0.14) / vec2(24.0, 6.0)).r);
  }
  // the lamps' shine on something smooth. tight: 8 dull to 200 polished
  vec3 glint(vec3 at, vec3 n, float tight) {
    vec3 back = reflect(normalize(at - cameraPosition), n);
    float sum = 0.0;
    for (int i = 0; i < LAMPS; i++) {
      vec3 to = uLamps[i] - at;
      sum += pow(max(dot(back, normalize(to)), 0.0), tight) / (1.0 + dot(to, to) * 0.02);
    }
    return uLampColour * sum;
  }`;

const ROOM_VERTEX = /* glsl */ `
  varying vec3 vAt;
  varying vec3 vNormal;
  varying vec3 vTint;
  flat varying int vStuff;
  void main() {
    vec4 world = modelMatrix * vec4(position, 1.0);
    vAt = world.xyz;
    vNormal = mat3(modelMatrix) * normal;
    vTint = pow(color.rgb, vec3(2.2));
    vStuff = int(color.a * 255.0 + 0.5);
    gl_Position = projectionMatrix * viewMatrix * world;
  }`;

const ROOM_FRAGMENT = /* glsl */ `
  ${LIGHT}
  varying vec3 vAt;
  varying vec3 vNormal;
  varying vec3 vTint;
  flat varying int vStuff;
  const int PAINT = 1, STEEL = 2, WOOD = 3, BRICK = 4, RUBBER = 5, GLOW = 6, EVENING = 7;
  void main() {
    vec3 at = vAt;
    vec3 n = normalize(vNormal);
    bool image = at.y < -0.001;
    if (image) { at.y = -at.y; n.y = -n.y; } // the reflection is lit as the thing itself
    vec3 c = vTint;
    if (vStuff == GLOW) {
      c *= 1.1;
    } else if (vStuff == EVENING) {
      float up = (at.y - WINDOW_Y) / WINDOW_HALF.y * 0.5 + 0.5;
      c = mix(uDusk * 1.15, vec3(0.107, 0.047, 0.214), smoothstep(0.15, 1.0, floor(up * 7.0) / 7.0));
    } else {
      vec3 side = abs(n);
      vec2 uv = side.y > 0.6 ? at.xz : (side.x > 0.6 ? at.zy : at.xy);
      float rough = texture2D(uGrain, uv * 0.31).r - 0.5;
      float fine = texture2D(uGrain, uv * 1.7).g - 0.5;
      float tight = 0.0;
      if (vStuff == WOOD) { // long fibres, darker rings, each plank from another place
        vec2 along = side.y > 0.6 ? uv.yx : uv;
        float own = fract(dot(c, vec3(91.7, 53.1, 77.3))) * 9.0;
        float fibre = texture2D(uGrain, along * vec2(1.9, 0.09) + own).g - 0.5;
        float ring = texture2D(uGrain, along * vec2(0.55, 0.035) + own).r - 0.5;
        c *= (1.0 + 1.5 * fibre + 1.2 * ring) * (1.0 - 0.5 * smoothstep(0.13, 0.2, ring));
        tight = 10.0;
      } else if (vStuff == BRICK) {
        c *= 1.0 + 0.9 * rough + 0.9 * fine;
      } else if (vStuff == STEEL) { // brushed and worn
        c *= 1.0 + 0.5 * (texture2D(uGrain, uv * vec2(0.4, 6.0)).g - 0.5) + 0.5 * rough;
        tight = 34.0;
      } else if (vStuff == PAINT) { // chipped here and there
        float chip = smoothstep(0.25, 0.28, fine + 0.6 * rough);
        c = mix(c * (1.0 + 0.35 * rough), vec3(0.045, 0.04, 0.045), chip * 0.75);
        tight = 60.0 * (1.0 - chip) + 6.0;
      } else if (vStuff == RUBBER) {
        c *= 1.0 + 0.6 * fine + 0.4 * rough;
        tight = 7.0;
      } else {
        c *= 1.0 + 0.25 * fine;
      }
      vec3 shine = tight > 0.0 && !image ? glint(at, n, tight) * mix(vec3(0.16), c, 0.5) * (tight / 60.0) : vec3(0.0);
      c = (c * roomLight(at, n) + shine) * contact(at, n);
    }
    gl_FragColor = vec4(c, 1.0);
    #include <colorspace_fragment>
  }`;

const FLOOR_FRAGMENT = /* glsl */ `
  ${LIGHT}
  uniform float uMirror; // 1: there is a room below to be seen
  varying vec3 vAt;
  void main() {
    vec2 uv = vAt.xz;
    float wide = texture2D(uGrain, uv * 0.045).r - 0.5;
    float blot = texture2D(uGrain, uv * 0.17 + 0.3).g - 0.5;
    float fine = texture2D(uGrain, uv * 1.9).r - 0.5;
    vec3 c = vec3(0.073, 0.068, 0.073) * (1.0 + 0.9 * wide + 0.6 * blot + 0.5 * fine);
    float crack = abs(texture2D(uGrain, uv * 0.11 + 0.7).r - texture2D(uGrain, uv * 0.13 + 0.1).g);
    c *= 1.0 - 0.55 * (1.0 - smoothstep(0.0, 0.012, crack)) * smoothstep(0.02, 0.12, wide);
    float oil = smoothstep(0.1, 0.2, blot + 0.4 * wide); // soaked in, and shining more
    c *= 1.0 - 0.4 * oil;
    vec3 n = vec3(0.0, 1.0, 0.0);
    float open = contact(vAt, n);
    vec3 lit = (c * roomLight(vAt, n) + glint(vAt, n, 90.0) * 0.12 * (0.5 + oil)) * open;
    float slant = 1.0 - clamp(normalize(cameraPosition - vAt).y, 0.0, 1.0);
    float seen = uMirror * clamp(0.2 + 0.6 * slant * slant * slant + 0.15 * oil - 0.5 * max(fine + blot, 0.0), 0.0, 0.7);
    gl_FragColor = vec4(lit, 1.0);
    #include <colorspace_fragment>
    gl_FragColor.a = 1.0 - seen; // the room below comes on top of the floor's own light
  }`;

const FLAT_VERTEX = /* glsl */ `
  varying vec3 vAt;
  varying vec2 vUv;
  void main() {
    vec4 world = modelMatrix * vec4(position, 1.0);
    vAt = world.xyz;
    vUv = uv;
    gl_Position = projectionMatrix * viewMatrix * world;
  }`;

const SHAFT_FRAGMENT = /* glsl */ `
  uniform sampler2D uGrain;
  uniform vec3 uDusk;
  uniform float uTime;
  varying vec2 vUv;
  void main() {
    float across = 1.0 - abs(vUv.x * 2.0 - 1.0);
    float smoke = texture2D(uGrain, vec2(vUv.x * 0.4 + uTime * 0.006, vUv.y * 0.5 - uTime * 0.01)).r;
    float strength = 0.26 * smoothstep(0.0, 0.5, across) * smoothstep(0.0, 0.08, vUv.y) * (1.0 - smoothstep(0.25, 1.0, vUv.y)) * (0.4 + 1.2 * smoke);
    gl_FragColor = vec4(uDusk, strength);
    #include <colorspace_fragment>
  }`;

/** The soft light in the air under a lamp (game/shaders/lamp_air.gdshader). It stands upright and turns to the eye. */
const HALO_VERTEX = /* glsl */ `
  varying vec2 vOff;
  void main() {
    vec3 lamp = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
    vec3 toEye = cameraPosition - lamp;
    vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), toEye));
    vOff = vec2(position.x * 5.0, position.y > 0.0 ? -1.6 : 4.0);
    gl_Position = projectionMatrix * viewMatrix * vec4(lamp + across * vOff.x - vec3(0.0, vOff.y, 0.0), 1.0);
  }`;
const HALO_FRAGMENT = /* glsl */ `
  uniform vec3 uLampColour;
  varying vec2 vOff;
  void main() {
    float miss = length(vOff);
    float near = max(1.0 - miss / 1.6, 0.0);
    float halo = atan(sqrt(max(2.56 - miss * miss, 0.0)) / max(miss, 0.35)) / 1.35 * near * near;
    float down = max(vOff.y, 0.0);
    float aside = vOff.x / (0.25 + down * 0.42);
    float cone = exp(-3.0 * aside * aside) * smoothstep(0.0, 0.8, down) * (1.0 - smoothstep(1.0, 4.0, down));
    gl_FragColor = vec4(uLampColour * vec3(1.0, 0.72, 0.42), halo * 0.3 + cone * 0.1);
    #include <colorspace_fragment>
  }`;

/** Three slanting sheets of evening light under each window. */
function shaftGeometry() {
  const down = SUN_RAY.clone().multiplyScalar(3.9 / -SUN_RAY.y);
  const points: number[] = [];
  const uvs: number[] = [];
  for (const x of WINDOWS) {
    for (const k of [0, 1, 2]) {
      const a = new THREE.Vector3(x - 0.7 + k * 0.7, 3.9, BACK + 0.25);
      const b = a.clone().add(new THREE.Vector3(0.35, -1.2, 0));
      const c = a.clone().add(down);
      const d = c.clone().add(new THREE.Vector3(0.35, 0, -2));
      for (const p of [a, b, c, b, d, c]) points.push(p.x, p.y, p.z);
      uvs.push(0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  return geometry;
}

function dustGeometry() {
  const spots = Array.from({ length: MOTES }, (_, i) => [((i * 0.618) % 1) * 18 - 9, ((i * 0.377) % 1) * 3.4 + 0.3, ((i * 0.733) % 1) * -11 + 1]);
  return new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(spots.flat(), 3));
}

/** Letters painted on a sign. */
function lettering(text: string, colour: string) {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 96;
  const c = canvas.getContext("2d")!;
  const family = getComputedStyle(document.documentElement).getPropertyValue("--font-title");
  c.font = `80px ${family || "sans-serif"}`;
  c.textAlign = "center";
  c.textBaseline = "middle";
  c.fillStyle = colour;
  c.fillText(text, 256, 52);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshBasicMaterial({ map, transparent: true });
}

type Props = { /** radians a second the rollers turn */ spin: RefObject<number>; /** shows the room in the polished floor */ mirror: boolean };

export function Workshop({ spin, mirror }: Props) {
  const { nodes } = useGLTF("/models/workshop.glb");
  const [grain, floorDark, wallDark] = useTexture(["/world/grain.webp", "/world/floor-dark.webp", "/world/wall-dark.webp"], ([grain, ...dark]) => {
    grain.wrapS = grain.wrapT = THREE.RepeatWrapping;
    for (const t of dark) t.flipY = false; // the game counts its rows from the top
  });
  const rollers = useRef<THREE.Group>(null);
  const dust = useRef<THREE.Points>(null);

  const made = useMemo(() => {
    const uniforms = {
      uGrain: { value: grain }, uFloorDark: { value: floorDark }, uWallDark: { value: wallDark }, uLamps: { value: LAMPS },
      uWindows: { value: WINDOWS }, uLampColour: { value: new THREE.Color("#ffe7c4") }, uDusk: { value: new THREE.Color(DUSK) },
      uSunRay: { value: SUN_RAY.clone().normalize() }, uTime: { value: 0 }, uMirror: { value: 0 },
    };
    const air = { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms };
    const halos = new THREE.InstancedMesh(
      new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ ...air, vertexShader: HALO_VERTEX, fragmentShader: HALO_FRAGMENT }), LAMPS.length,
    );
    LAMPS.forEach((at, i) => halos.setMatrixAt(i, new THREE.Matrix4().setPosition(at)));
    halos.frustumCulled = false;
    const material = new THREE.ShaderMaterial({ uniforms, vertexColors: true, vertexShader: ROOM_VERTEX, fragmentShader: ROOM_FRAGMENT });
    return {
      uniforms,
      halos,
      material,
      floor: new THREE.ShaderMaterial({
        uniforms, vertexShader: FLAT_VERTEX, fragmentShader: FLOOR_FRAGMENT, transparent: true, premultipliedAlpha: true,
        blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      }),
      shafts: new THREE.ShaderMaterial({ ...air, vertexShader: FLAT_VERTEX, fragmentShader: SHAFT_FRAGMENT }),
      motes: new THREE.PointsMaterial({ color: "#ffb86b", size: 0.022, transparent: true, opacity: 0.45, depthWrite: false }),
      shaftShape: shaftGeometry(),
      dustShape: dustGeometry(),
      noSmoking: lettering("NO SMOKING", "#ffd21a"),
    };
  }, [grain, floorDark, wallDark]);

  const { room, image, wheels } = useMemo(() => {
    const dressed = (name: string) => {
      const mesh = nodes[name].clone() as THREE.Mesh;
      mesh.material = made.material;
      return mesh;
    };
    return { room: dressed("room"), image: dressed("room"), wheels: ROLLERS.map(() => dressed("roller")) };
  }, [nodes, made]);

  useEffect(() => {
    made.uniforms.uMirror.value = mirror ? 1 : 0;
  }, [made, mirror]);
  useEffect(() => () => {
    for (const thing of Object.values(made)) if ("dispose" in thing) thing.dispose();
    made.noSmoking.map!.dispose();
  }, [made]);

  useFrame(({ clock }, delta) => {
    made.uniforms.uTime.value = clock.elapsedTime;
    for (const roller of rollers.current!.children) roller.rotation.y -= spin.current * 2 * Math.min(delta, 0.05);
    dust.current!.position.set(Math.sin(clock.elapsedTime * 0.05) * 0.5, Math.sin(clock.elapsedTime * 0.09) * 0.2, 0);
  });

  return (
    <>
      <primitive object={room} />
      {mirror && <group scale-y={-1}><primitive object={image} /></group>}
      <mesh material={made.floor} rotation-x={-Math.PI / 2} position-z={(FRONT + BACK) / 2} renderOrder={-10}>
        <planeGeometry args={[24, FRONT - BACK + 1]} />
      </mesh>
      <group ref={rollers}>
        {ROLLERS.map(([x, y, z], i) => <group key={`${x} ${z}`} position={[x, y, z]} rotation-x={Math.PI / 2}><primitive object={wheels[i]} /></group>)}
      </group>
      <mesh geometry={made.shaftShape} material={made.shafts} frustumCulled={false} renderOrder={2} />
      <primitive object={made.halos} renderOrder={2} />
      <points ref={dust} geometry={made.dustShape} material={made.motes} renderOrder={2} />
      <mesh material={made.noSmoking} position={[-1.4, 3.3, BACK + 0.36]}><planeGeometry args={[3.1, 0.58]} /></mesh>
    </>
  );
}
