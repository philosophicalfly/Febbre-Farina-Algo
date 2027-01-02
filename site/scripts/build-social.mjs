// Makes the upright videos for Instagram and Facebook from takes of the real game, each in English and Portuguese:
// `node scripts/build-social.mjs TAKES OUT`, or `... TAKES OUT 01-drift` for one of them. TAKES holds the folders of takes
// that scripts/capture.gd films. Needs ffmpeg, and Godot in GODOT.
import { mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { bar, cut, drawWords, ffmpeg, heightOf } from "./video.mjs";

const [takes, out, only] = process.argv.slice(2);
if (!out) throw new Error("Usage: node scripts/build-social.mjs TAKES OUT [VIDEO]");

const SIZE = [1080, 1920];
/** Instagram lays its own words and buttons over the top 14 %, the bottom 35 % and 6 % of each side. */
const SAFE = { top: 270, bottom: 1248, edge: 65 };
/** Two lines of this size end above the horizon of an upright take: the words stand in the sky. */
const WORDS = 80;
const END_BARS = 2;
const END = {
  en: [["ADD TO YOUR", "WISHLIST"], ["Early 2027", "febbrefarina.com"]],
  pt: [["ADICIONE À SUA", "LISTA DE DESEJOS"], ["Início de 2027", "febbrefarina.com"]],
};
const LEFT = -1, RIGHT = 1;

const clip = (take, second, bars, lead) => ({ take, second, bars, lead });
/** One drive through many Quick Play tracks: the car goes on where it was, so many bars on each. */
const worlds = (song, second, bars, tracks) => tracks.map((track, i) => clip(`quick/algo_${track}_race_lataura_devil_tall`, second + i * bars * bar(song), bars));

/** song: [name, first bar]. Every song opens with two quiet bars; its drums come in on the third. clips: the last one runs
 * under the ending; for `clip` see `cut` in video.mjs. words: [bar, bars, side, English, Portuguese]. */
const VIDEOS = {
  "01-drift": {
    song: ["nitro_nights", 1],
    clips: [
      clip("tall/wt_jp_1_race_lataura_devil_tall", 23.1, 2, 1), clip("off2/wt_jp_1_race_lataura_devil_tall", 23.5, 4, 1),
      clip("tall/wt_br_1_race_lataura_devil_tallcine", 15.45, 0.5), clip("quick/algo_9012_race_lataura_devil_tall", 7.4, 0.5), clip("tall/wt_no_1_race_lataura_devil_tallcine", 13.2, 0.5),
      clip("tall/wt_it_3_race_cavallari_256_tall", 13.7, 0.5), clip("tall/algo_9046_race_cavallari_256_tallcine", 7.3, 0.5), clip("quick/algo_9035_race_lataura_devil_tall", 10.1, 0.5),
      clip("tall/wt_br_1_race_cavallari_256_tall", 21.6, 2),
    ],
    words: [
      [0, 0.95, LEFT, ["There's two ways", "to take this corner."], ["Tem dois jeitos de", "fazer essa curva."]],
      [1, 1, RIGHT, ["There's this..."], ["Tem esse..."]],
      [3, 1.25, LEFT, ["...and there's", "whatever I just did."], ["...e tem isso aí", "que eu fiz."]],
      [4.5, 1.5, RIGHT, ["Grass needed", "cutting anyway."], ["Pelo menos", "aparei a grama."]],
    ],
  },
  "02-nineties": {
    song: ["neon_horizon", 0],
    clips: [
      clip("tall/wt_it_3_race_lataura_devil_tallcine", 3.4, 1), clip("tall/wt_br_1_race_cavallari_256_tall", 2.42, 2, 1),
      clip("tall/wt_jp_1_race_tomatti_tiger_tallcine", 3.4, 1), clip("tall/algo_9022_race_cavallari_f535_tallcine", 12.4, 1), clip("tall/wt_no_1_race_mascherati_racer_tallcine", 3.4, 1), clip("tall/algo_9041_race_fido_bravata_tallcine", 25.1, 1),
      clip("tall/algo_9046_race_cavallari_256_tallcine", 11.4, 0.5), clip("tall/wt_br_1_race_fido_cupola_tallcine", 24.2, 0.5), clip("tall/wt_it_3_race_elfa_gvt_tallcine", 9.9, 0.5),
      clip("tall/algo_9020_race_lataura_devil_tallcine", 15, 0.5), clip("tall/wt_jp_1_race_cavallari_256_tallcine", 16.5, 0.5), clip("tall/algo_9022_race_cavallari_f535_tallcine", 14.7, 0.5),
      clip("tall/wt_br_1_race_lataura_devil_tall", 21.9, 2),
    ],
    words: [
      [0, 1, LEFT, ["If you ever begged", "your mom for"], ["Se você já implorou", "por mais uma ficha"]],
      [1, 1.25, RIGHT, ["one more coin,", "hi, this is for you."], ["no fliperama, oi,", "esse é pra você."]],
      [3.25, 1.5, LEFT, ["It's that kind of", "racing game,"], ["É aquele tipo", "de corrida,"]],
      [5, 1.75, RIGHT, ["it just looks the way", "you remember it."], ["só que bonito como", "na sua memória."]],
    ],
  },
  "03-last-to-first": {
    song: ["rising_speed", 1],
    clips: [
      clip("r1/algo_9022_race_cavallari_256_tallcine", 2.42, 1, 1), clip("r2/algo_9022_race_cavallari_256_tall", 2.42, 1), // the cut is the start
      clip("r2/algo_9022_race_cavallari_256_tallcine", 16.17, 1, 0.25), clip("r2/algo_9022_race_cavallari_256_tall", 26.65, 2, 0.25),
      clip("r1/algo_9022_race_cavallari_256_tallcine", 23.52, 0.5, 0.25), clip("r2/algo_9022_race_cavallari_256_tall", 29.9, 0.5, 0.25),
      clip("r1/algo_9022_race_cavallari_256_tallcine", 25.58, 0.5, 0.25), clip("r2/algo_9022_race_cavallari_256_tall", 32.83, 0.5, 0.25),
      clip("r2/algo_9022_race_cavallari_256_tall", 34.47, 2, 0.5), clip("r2/algo_9022_race_cavallari_256_tall", 58.27, 2),
    ],
    words: [
      [0, 1, LEFT, ["So they start", "you dead last."], ["Aí o jogo te bota", "pra largar em último."]],
      [1.25, 1.25, RIGHT, ["15 cars ahead and", "nobody moves over,"], ["15 carros na frente", "e ninguém abre,"]],
      [2.5, 0.75, LEFT, ["I checked."], ["eu testei."]],
      [3.25, 1.25, RIGHT, ["Ok, 7th. I can", "work with 7th."], ["Tá, sétimo. Dá pra", "trabalhar com sétimo."]],
      [7.5, 1.5, RIGHT, ["FIRST.", "Nobody talk to me."], ["PRIMEIRO.", "Ninguém fala comigo."]],
    ],
  },
  "04-sofa": {
    song: ["turbo_sunrise", 0],
    clips: [
      clip("tall/wt_jp_1_split4_cavallari_256_tall", 4.6, 2), clip("tall/wt_it_3_split4_fido_cupola_tall", 21.08, 2), clip("tall/wt_br_1_split2_lataura_devil_tall", 13.35, 2), clip("tall/algo_9046_split4_elfa_gvt_tall", 9.52, 1),
      clip("tall/wt_jp_1_split4_cavallari_256_tall", 20.9, 1), clip("tall/wt_it_3_split4_fido_cupola_tall", 26.68, 1, 0.5), clip("tall/wt_br_1_split2_lataura_devil_tall", 24.52, 1), clip("tall/wt_jp_1_race_tomatti_tiger_tall", 23.9, 2),
    ],
    words: [
      [0, 1.75, LEFT, ["“One quick race", "before dinner.”"], ["“Só uma corridinha", "antes da janta.”"]],
      [2.25, 1.5, RIGHT, ["That was three", "hours ago."], ["Isso faz", "três horas."]],
      [6, 1.25, LEFT, ["Four of us", "on one TV"], ["Quatro na", "mesma TV"]],
      [7.25, 1.5, RIGHT, ["and nobody's", "speaking anymore."], ["e ninguém mais", "se fala."]],
    ],
  },
  "05-online": {
    song: ["midnight_highway", 0],
    clips: [
      clip("tall/wt_no_1_race_fido_cupola_tall", 13.4, 3, 2), clip("tall/wt_it_3_race_elfa_gvt_tallcine", 19.2, 2, 1), clip("tall/algo_9022_race_cavallari_f535_tallcine", 21.6, 1), clip("tall/wt_jp_1_race_tomatti_tiger_tallcine", 11.9, 1, 0.25),
      clip("tall/wt_no_1_race_mascherati_racer_tallcine", 24.1, 1.5), clip("off1/wt_br_1_race_cavallari_256_tall", 15.53, 1.5, 0.5), clip("r2/algo_9029_race_cavallari_256_tall", 13.4, 2),
    ],
    words: [
      [0, 1.75, LEFT, ["16 cars went", "into this corner."], ["Entraram 16 carros", "nessa curva."]],
      [2, 0.95, RIGHT, ["I'd love to tell you", "16 came out."], ["Queria te dizer", "que saíram 16."]],
      [5.25, 1.75, LEFT, ["You can do this online", "with your friends,"], ["Dá pra jogar online", "com os amigos,"]],
      [7.25, 1.75, RIGHT, ["if you want", "fewer friends."], ["se você quiser ter", "menos amigos."]],
    ],
  },
  "06-engines": {
    song: ["midnight_highway", 52], quiet: true,
    clips: [
      clip("tall/algo_9041_race_fido_bravata_tallcine", 2.42, 2, 0.5), clip("tall/wt_no_1_race_mascherati_racer_tallcine", 2.42, 2, 0.5), clip("tall/algo_9022_race_cavallari_f535_tallcine", 2.42, 2, 0.5),
      clip("tall/wt_br_1_race_lataura_devil_tall", 2.5, 2), clip("tall/wt_jp_1_race_cavallari_256_tallcine", 8.8, 1), clip("tall/wt_no_1_race_lataura_devil_tall", 14.9, 1), clip("tall/wt_it_3_race_cavallari_256_tall", 26.1, 2),
    ],
    words: [
      [0, 1, LEFT, ["Headphones on, trust me."], ["Põe o fone, confia."]],
      [1, 1, RIGHT, ["That's the", "five-cylinder."], ["Esse é o", "cinco cilindros."]],
      [2.25, 1.25, LEFT, ["This is the V6."], ["Agora o V6."]],
      [4.25, 1.25, RIGHT, ["V8, hello."], ["V8, opa."]],
      [6.25, 1.15, LEFT, ["And then somebody", "let me drive the V12."], ["Aí me deixaram", "pegar o V12."]],
    ],
  },
  "07-rio": {
    song: ["turbo_sunrise", 0],
    clips: [
      clip("rio/wt_br_1_race_lataura_devil_tall", 28.4, 2), clip("tall/wt_br_1_race_cavallari_256_tall", 27.4, 3, 1.5),
      clip("tall/wt_it_3_race_cavallari_256_tall", 12.1, 1), clip("tall/wt_jp_1_race_lataura_devil_tall", 23.1, 1), clip("tall/wt_no_1_race_lataura_devil_tall", 13.2, 1),
      clip("tall/wt_no_1_race_lataura_devil_tallcine", 6.1, 1), clip("rio/wt_br_1_race_lataura_devil_tall", 34.23, 1, 0.25), clip("tall/wt_br_1_race_lataura_devil_tall", 21.9, 2),
    ],
    words: [
      [0, 1.5, LEFT, ["You can race past", "Sugarloaf at sunset,"], ["Dá pra correr do lado", "do Pão de Açúcar."]],
      [2, 1.25, RIGHT, ["which is a", "terrible idea,"], ["Péssima ideia,"]],
      [3.5, 1.25, LEFT, ["I kept looking", "at the view."], ["fiquei olhando", "a vista."]],
      [5, 0.9, RIGHT, ["Then it's Italy,"], ["Depois vem Itália,"]], [6, 0.9, LEFT, ["Japan,"], ["Japão"]], [7, 1, RIGHT, ["and Norway", "in the dark."], ["e a Noruega", "de noite."]],
    ],
  },
  "08-endless": {
    song: ["nitro_nights", 0],
    clips: [
      ...worlds("nitro_nights", 1, 0.5, [9024, 9010, 9015, 9016]), ...worlds("nitro_nights", 6.2, 0.25, [9046, 9020, 9012, 9067, 9035, 9017, 9023, 9013]),
      ...worlds("nitro_nights", 9.8, 0.5, [9049, 9022, 9031, 9041]), ...worlds("nitro_nights", 4, 0.25, [9068, 9015, 9028, 9010, 9018, 9046, 9030, 9064]),
      ...worlds("nitro_nights", 9, 0.5, [9019, 9023, 9035]), clip("quick/algo_9016_race_lataura_devil_tall", 11.2, 0.5), clip("quick/algo_9046_race_lataura_devil_tall", 10.2, 2),
    ],
    words: [
      [0, 1.5, LEFT, ["Every time I hit", "Quick Play"], ["Toda vez que eu", "aperto Corrida Rápida"]],
      [2, 2, RIGHT, ["it builds a track nobody", "has ever driven."], ["ele monta uma pista", "que ninguém correu."]],
      [5, 1.5, LEFT, ["No AI, it basically", "rolls dice."], ["Sem IA,", "é no dado mesmo."]],
      [8, 1.5, RIGHT, ["So no, I can't", "send you a guide."], ["Então não,", "não tem tutorial."]],
    ],
  },
  "09-corner": {
    song: ["rising_speed", 0],
    clips: [
      clip("off3/wt_it_3_race_cavallari_f535_tall", 12.55, 3, 2), clip("off2/wt_it_3_race_cavallari_f535_tall", 13.03, 2, 1), clip("off1/wt_it_3_race_cavallari_f535_tall", 12.5, 1, 0.5),
      clip("tall/wt_it_3_race_cavallari_f535_tall", 12.4, 2, 1), clip("tall/wt_it_3_race_cavallari_f535_tallcine", 13.65, 1), clip("tall/wt_it_3_race_cavallari_f535_tall", 15.9, 1), clip("tall/wt_it_3_race_cavallari_256_tall", 22.7, 2),
    ],
    words: [
      [0, 1.75, LEFT, ["I have a personal", "problem with", "this corner."], ["Eu tenho um", "problema pessoal", "com essa curva."]],
      [3, 1.75, RIGHT, ["The game doesn't steer", "for you, by the way."], ["O jogo não vira", "o volante por você, tá?"]],
      [5, 1, LEFT, ["Ok. Again."], ["Tá. De novo."]],
      [7, 1.5, RIGHT, ["THERE we go."], ["AÍ SIM."]],
    ],
  },
  "10-loop": {
    song: ["turbo_sunrise", 4], loop: true,
    clips: [clip("tall/wt_no_1_race_lataura_devil_tall", 2.5, 1, 0.5), clip("tall/wt_no_1_race_lataura_devil_tall", 13.2, 1, 0.25), clip("tall/wt_no_1_race_lataura_devil_tall", 26.4, 2, 0.5)],
    words: [[0, 1.75, LEFT, ["Last one and then", "I'm going to bed."], ["Última e", "eu vou dormir."]]],
  },
};

async function make(name, language) {
  const temporary = path.join(takes, "temporary", name);
  const { song: [song, first], clips, words, quiet, loop } = VIDEOS[name];
  const BAR = bar(song), ending = clips.reduce((sum, { bars }) => sum + bars, 0) - END_BARS;
  const captions = words.map(([at, bars, side, en, pt], i) => {
    const lines = { en, pt }[language].map((text) => ({ text, size: WORDS }));
    return {
      out: path.join(temporary, `${i}.mov`), width: SIZE[0], height: heightOf(lines), seconds: bars * BAR, edge: SAFE.edge, side, here: at === 0, at, y: SAFE.top + 4, lines,
    };
  });
  const [call, small] = END[language];
  captions.push({
    out: path.join(temporary, "end.mov"), width: SIZE[0], height: 540, seconds: END_BARS * BAR, edge: SAFE.edge, logo: 460, stay: !loop, at: ending, y: SAFE.top,
    lines: [...call.map((text) => ({ text, size: 76, red: true })), ...small.map((text) => ({ text, size: 46 }))],
  });
  await drawWords(captions);
  const master = path.join(temporary, "master.mov"), folder = path.join(out, language);
  cut({
    takes, size: SIZE, clips, loop, words: captions.map(({ out: file, at, y }) => ({ file, at, y })),
    song: { name: song, parts: [[first, ending + END_BARS]], volume: quiet ? -14 : -5 }, engines: quiet ? -2 : -9, out: master,
  });
  mkdirSync(path.join(folder, "covers"), { recursive: true });
  ffmpeg("-i", master, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "25M", "-bufsize", "50M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
    path.join(folder, `${name}.mp4`));
  ffmpeg("-ss", "0.5", "-i", master, "-frames:v", "1", "-q:v", "2", path.join(folder, "covers", `${name}.jpg`));
  rmSync(temporary, { recursive: true });
}

for (const name of only ? [only] : Object.keys(VIDEOS)) {
  for (const language of ["en", "pt"]) await make(name, language);
}
