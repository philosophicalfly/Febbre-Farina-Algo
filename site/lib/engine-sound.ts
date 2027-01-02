import type { Engine } from "@/content/cars";
import LOOPS from "@/content/engines.json";

/** The game's engine, mixed as the game does it (game/scripts/vehicle/car_audio.gd): sixteen loops for each
 * engine, eight recorded under throttle and eight off it. The two nearest the needle play, blended by where it
 * stands between them, and the throttle blends the two sets. Each engine is one file of slots
 * (`engines` in scripts/build-assets.mjs). */

type Loop = { rpm: number; length: number };

const VOLUME = 0.5;
const THROTTLE_ON = 0.045; // seconds the sound takes to follow the throttle, and to let go of it
const THROTTLE_OFF = 0.085;
const NEEDLE = 0.015;
const WHISTLE = 0.16;
const BLOW_OFF = 0.35;
const TOP = 7800;
const LIFT = 0.1; // seconds: the limiter shuts the throttle for less, a foot for more

const buffers = new Map<string, Promise<AudioBuffer>>();
let audio: AudioContext | undefined;

function load(name: string) {
  const known = buffers.get(name);
  if (known) return known;
  const buffer = fetch(`/audio/${name}.mp3`).then((r) => r.arrayBuffer()).then((data) => new OfflineAudioContext(1, 1, 44100).decodeAudioData(data));
  buffer.catch(() => buffers.delete(name)); // the next press tries again
  buffers.set(name, buffer);
  return buffer;
}

/** Fetches an engine ahead of the press that starts it. */
export const loadEngine = (engine: Engine) => Promise.all([load(engine), engine === "i5" ? load("turbo") : undefined]);

export type EngineSound = { /** `throttle`: pressed, and not cut by the limiter */ set: (rpm: number, throttle: boolean) => void; stop: () => void };

/** Must be called from a press: browsers keep sound off until then. */
export async function startEngine(engine: Engine): Promise<EngineSound> {
  audio ??= new AudioContext();
  const context = audio;
  const [[loops, turbo]] = await Promise.all([loadEngine(engine), context.resume()]);
  const sources: AudioBufferSourceNode[] = [];
  const gain = (value: number, to: AudioNode) => {
    const node = context.createGain();
    node.gain.value = value;
    node.connect(to);
    return node;
  };
  const out = gain(0, context.destination);
  out.gain.linearRampToValueAtTime(VOLUME, context.currentTime + 0.1);

  /** One slot of a file, going round. It holds more than one round, so neither end of the slot is ever heard. */
  function loop(buffer: AudioBuffer, slot: number, length: number, to: AudioNode) {
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    source.loopStart = slot * LOOPS.slot + LOOPS.margin;
    source.loopEnd = source.loopStart + length;
    const volume = gain(0, to);
    source.connect(volume);
    source.start(0, source.loopStart);
    sources.push(source);
    return { source, volume };
  }

  const set = (loopsOfSet: Loop[], firstSlot: number, level: number) => {
    const bus = gain(level, out);
    return { bus, voices: loopsOfSet.map(({ rpm, length }, i) => ({ rpm, ...loop(loops, firstSlot + i, length, bus) })) };
  };
  const { on, off } = LOOPS.engines[engine];
  const pulling = set(on, 0, 0);
  const coasting = set(off, on.length, 1);
  const whistle = turbo && loop(turbo, 0, LOOPS.whistle, out);
  let boost = 0;
  let shut = 0; // seconds since the throttle closed
  let then = context.currentTime;

  function blowOff() {
    const source = context.createBufferSource();
    source.buffer = turbo!;
    source.connect(gain(BLOW_OFF * boost, out));
    source.start(0, LOOPS.slot);
  }

  return {
    set(rpm, throttle) {
      const now = context.currentTime;
      const follow = (param: AudioParam, value: number, lag: number) => param.setTargetAtTime(value, now, lag);
      const lag = throttle ? THROTTLE_ON : THROTTLE_OFF;
      follow(pulling.bus.gain, throttle ? 1 : 0, lag);
      follow(coasting.bus.gain, throttle ? 0 : 1, lag);
      for (const { voices } of [pulling, coasting]) {
        const above = voices.findIndex((v) => v.rpm > rpm);
        const high = above < 0 ? voices.length - 1 : Math.max(above, 1);
        const low = above < 0 ? high : high - 1;
        const between = low === high ? 0 : Math.max(0, (rpm - voices[low].rpm) / (voices[high].rpm - voices[low].rpm));
        voices.forEach((voice, i) => {
          follow(voice.source.playbackRate, rpm / voice.rpm, NEEDLE);
          follow(voice.volume.gain, i === low ? Math.cos((between * Math.PI) / 2) : i === high ? Math.sin((between * Math.PI) / 2) : 0, NEEDLE);
        });
      }
      if (!whistle) return;
      // the turbo spools from 1500 to 3000 rpm and lets its air out when the foot comes off
      const spool = throttle ? Math.min(1, Math.max(0, (rpm - 1500) / 1500)) : 0;
      shut = throttle ? 0 : shut + now - then;
      if (shut > LIFT && boost > 0.45) {
        blowOff();
        boost = 0;
      }
      boost += (spool - boost) * (1 - Math.exp((then - now) / 0.25));
      then = now;
      follow(whistle.volume.gain, WHISTLE * boost ** 1.5, NEEDLE);
      follow(whistle.source.playbackRate, (0.42 + 0.72 * boost) * (0.85 + (0.25 * rpm) / TOP), NEEDLE);
    },
    stop() {
      out.gain.cancelScheduledValues(context.currentTime);
      out.gain.setTargetAtTime(0, context.currentTime, 0.12);
      setTimeout(() => {
        sources.forEach((source) => source.stop());
        out.disconnect();
      }, 700);
    },
  };
}
