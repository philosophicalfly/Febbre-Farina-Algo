import * as THREE from "three";

/** The game's cel shading (game/shaders/inc/toon.gdshaderinc) for the web: flat bands of light, shade
 * that leans towards violet, a painted sheen on car paint, and ink outlines from an inverted hull. */

/** Shared by everything in one scene: the light, and how the road bends away from the camera. */
export type Air = {
  uSun: { value: THREE.Vector3 };
  uLight: { value: THREE.Color };
  uShade: { value: THREE.Color };
  uFog: { value: THREE.Color };
  uFogRange: { value: THREE.Vector2 };
  uBend: { value: number };
  /** 0: hard bands of sunlight, 1: the even light of a room */
  uSoft: { value: number };
  uAir: { value: THREE.Vector4 };
  uAirColour: { value: THREE.Color };
};

export const air = (sun: [number, number, number], light: string, shade: string, fog = "#000000", range: [number, number] = [1e4, 2e4]): Air => ({
  uSun: { value: new THREE.Vector3(...sun).normalize() },
  uLight: { value: new THREE.Color(light) },
  uShade: { value: new THREE.Color(shade) },
  uFog: { value: new THREE.Color(fog) },
  uFogRange: { value: new THREE.Vector2(...range) },
  uBend: { value: 0 },
  uSoft: { value: 0 },
  uAir: { value: new THREE.Vector4() },
  uAirColour: { value: new THREE.Color() },
});

/** Sunlight caught in the air (game/shaders/inc/sun_air.gdshaderinc): what lies towards the sun fades into its
 * warm colour. `uAir`: the way to the sun, and how much light the air holds. */
export const THROUGH_AIR = /* glsl */ `
  uniform vec4 uAir;
  uniform vec3 uAirColour;
  vec3 throughAir(vec3 colour, vec3 sight) {
    float far = length(sight);
    float toward = max(dot(sight / far, uAir.xyz), 0.0);
    toward *= toward;
    return mix(colour, uAirColour, uAir.w * toward * toward * (1.0 - exp(-far * 0.007)));
  }`;

/** Moves a point in view of the camera sideways, more the further it is. */
export const BEND = /* glsl */ `
  uniform float uBend;
  vec4 bent(vec4 world) {
    float far = max(-world.z, 0.0);
    world.x += uBend * far * far;
    return world;
  }`;

const INSTANCE = /* glsl */ `
  #ifdef USE_INSTANCING
    mat4 model = modelMatrix * instanceMatrix;
  #else
    mat4 model = modelMatrix;
  #endif`;

type Look = { color?: string; vertexColors?: boolean; flat?: boolean; sheen?: number; glow?: number; opacity?: number };

export function toon(shared: Air, { color = "#ffffff", vertexColors = false, flat = false, sheen = 0, glow = 0, opacity = 1 }: Look) {
  return new THREE.ShaderMaterial({
    uniforms: { ...shared, uColor: { value: new THREE.Color(color) }, uSheen: { value: sheen }, uGlow: { value: glow }, uOpacity: { value: opacity } },
    defines: flat ? { FLAT: "" } : {},
    vertexColors,
    transparent: opacity < 1,
    side: THREE.DoubleSide,
    vertexShader: /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vWorld;
      varying vec3 vTint;
      ${BEND}
      void main() {
        ${INSTANCE}
        vec4 world = bent(model * vec4(position, 1.0));
        vWorld = world.xyz;
        vNormal = mat3(model) * normal;
        vTint = vec3(1.0);
        #ifdef USE_COLOR
          vTint = color.rgb;
        #endif
        gl_Position = projectionMatrix * viewMatrix * world;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uSun, uLight, uShade, uFog, uColor;
      uniform vec2 uFogRange;
      uniform float uSheen, uGlow, uOpacity, uSoft;
      varying vec3 vNormal;
      varying vec3 vWorld;
      varying vec3 vTint;
      ${THROUGH_AIR}
      vec3 linear(vec3 c) { return pow(c, vec3(2.2)); }
      void main() {
        vec3 view = normalize(cameraPosition - vWorld);
        #ifdef FLAT
          vec3 n = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
          vec3 base = uColor * linear(vTint);
        #else
          vec3 n = normalize(vNormal);
          vec3 base = uColor * vTint;
        #endif
        if (dot(n, view) < 0.0) n = -n;
        float half_ = dot(n, uSun) * 0.5 + 0.5;
        float edge = mix(0.01, 0.2, uSoft);
        float band = mix(mix(0.42, 0.74, smoothstep(0.46 - edge, 0.46 + edge, half_)), 1.0, smoothstep(0.62 - edge, 0.62 + edge, half_));
        vec3 c = base * mix(uShade, uLight, (band - 0.42) / 0.58) * mix(band, 1.0, uSoft * 0.35);
        if (uSheen > 0.0) {
          vec3 r = reflect(-view, n);
          float sky = mix(smoothstep(0.06, 0.2, r.y) * (1.0 - smoothstep(0.34, 0.6, r.y)), smoothstep(0.0, 1.0, r.y), uSoft);
          c += (base * 0.8 + vec3(0.015, 0.02, 0.03)) * sky * uSheen;
        }
        c = mix(c, uColor, uGlow);
        c = mix(c, uFog, smoothstep(uFogRange.x, uFogRange.y, length(cameraPosition - vWorld)));
        c = throughAir(c, vWorld - cameraPosition);
        gl_FragColor = vec4(c, uOpacity);
        #include <colorspace_fragment>
      }`,
  });
}

/** Back faces pushed outwards by `uWidth` pixels: the drawn line round a car. */
export function ink(shared: Air) {
  return new THREE.ShaderMaterial({
    uniforms: { uBend: shared.uBend, uWidth: { value: 1 }, uSize: { value: new THREE.Vector2(1, 1) } },
    side: THREE.BackSide,
    vertexShader: /* glsl */ `
      uniform float uWidth;
      uniform vec2 uSize;
      ${BEND}
      void main() {
        vec4 clip = projectionMatrix * viewMatrix * bent(modelMatrix * vec4(position, 1.0));
        vec2 out_ = (projectionMatrix * viewMatrix * vec4(mat3(modelMatrix) * normal, 0.0)).xy;
        clip.xy += out_ / max(length(out_), 1e-4) * uWidth * clip.w * 2.0 / uSize;
        gl_Position = clip;
      }`,
    fragmentShader: /* glsl */ `void main() { gl_FragColor = vec4(0.055, 0.045, 0.085, 1.0); }`,
  });
}
