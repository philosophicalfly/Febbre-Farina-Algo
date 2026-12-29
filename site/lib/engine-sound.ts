import type { Engine } from "@/content/cars";

/** The game's own engine loops: idle, and one recorded at 4500 rpm that is pitched up and down. */

const LOOP_RPM = 4500;
let audio: AudioContext | undefined;
const loops = new Map<string, Promise<AudioBuffer>>();

function load(context: AudioContext, name: string) {
  const known = loops.get(name);
  if (known) return known;
  const loop = fetch(`/audio/${name}.mp3`).then((r) => r.arrayBuffer()).then((data) => context.decodeAudioData(data));
  loops.set(name, loop);
  return loop;
}

export type EngineSound = { set: (rpm: number) => void; stop: () => void };

/** Must be called from a press: browsers keep sound off until then. */
export async function startEngine(engine: Engine): Promise<EngineSound> {
  audio ??= new AudioContext();
  const context = audio;
  await context.resume();
  const [idle, rev] = await Promise.all([load(context, `${engine}-idle`), load(context, `${engine}-rev`)]);
  const out = context.createGain();
  out.gain.value = 0;
  out.gain.linearRampToValueAtTime(0.35, context.currentTime + 0.15);
  out.connect(context.destination);
  const voice = (buffer: AudioBuffer) => {
    const source = context.createBufferSource();
    const gain = context.createGain();
    source.buffer = buffer;
    source.loop = true;
    // an mp3 begins and ends with a breath of silence
    source.loopStart = 0.06;
    source.loopEnd = buffer.duration - 0.06;
    source.connect(gain).connect(out);
    source.start(0, 0.06);
    return { source, gain };
  };
  const low = voice(idle);
  const high = voice(rev);
  return {
    set(rpm) {
      const now = context.currentTime;
      const share = Math.min(1, Math.max(0, (rpm - 1000) / 1600));
      low.gain.gain.setTargetAtTime(1 - share, now, 0.03);
      high.gain.gain.setTargetAtTime(share, now, 0.03);
      low.source.playbackRate.setTargetAtTime(Math.max(0.8, rpm / 1000), now, 0.03);
      high.source.playbackRate.setTargetAtTime(rpm / LOOP_RPM, now, 0.03);
    },
    stop() {
      out.gain.setTargetAtTime(0, context.currentTime, 0.12);
      setTimeout(() => {
        low.source.stop();
        high.source.stop();
        out.disconnect();
      }, 700);
    },
  };
}
