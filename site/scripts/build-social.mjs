// Makes the upright videos for Instagram and Facebook from takes of the real game, each in English and Portuguese:
// `node scripts/build-social.mjs TAKES OUT`, or `... TAKES OUT 01-drift` for one of them. TAKES holds the folders "tall" and
// "wide" with takes of scripts/capture.gd. Needs ffmpeg, and Godot in GODOT.
import { mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { bar, cut, drawWords, ffmpeg } from "./video.mjs";

const [takes, out, only] = process.argv.slice(2);
if (!out) throw new Error("Usage: node scripts/build-social.mjs TAKES OUT [VIDEO]");

const SIZE = [1080, 1920];
/** Instagram lays its own words and buttons over the top 14 %, the bottom 35 % and 6 % of each side. */
const SAFE = { top: 270, bottom: 1248, width: 870 };
const MARK = { width: 300, y: SAFE.top + 6 };
const WORDS_Y = 400;
const END_BARS = 2;
const END = {
  en: [["ADD TO YOUR", "WISHLIST"], ["EARLY 2027", "febbrefarina.com"]],
  pt: [["ADICIONE À SUA", "LISTA DE DESEJOS"], ["INÍCIO DE 2027", "febbrefarina.com"]],
};

const tall = (take, second, bars) => ({ take: `tall/${take}`, second, bars });
/** A wide take in the upright picture: whole, or without its left part so that the place in the race can be read. */
const whole = (take, second, bars) => ({ take: `wide/${take}`, second, bars, framed: { left: 0, y: 800 } });
const right = (take, second, bars) => ({ take: `wide/${take}`, second, bars, framed: { left: 1000, y: 790 } });

/** song: [name, first bar]. clips: the last one runs under the ending. words: [bar, bars, English, Portuguese]; the first
 * ones stand there from the first frame on. */
const VIDEOS = {
  "01-drift": {
    song: ["nitro_nights", 4],
    clips: [
      tall("wt_br_1_race_cavallari_f535_tall", 12.7, 1.5), tall("algo_9016_race_mascherati_racer_tall", 20.5, 1),
      tall("algo_9014_race_mascherati_racer_tall", 7.4, 1.5), tall("wt_jp_1_race_fido_bravata_tall", 21.5, 2), tall("wt_jp_1_race_tomatti_tiger_tall", 6.6, 2),
    ],
    words: [[0, 2.4, ["DRIFT OR", "MOW THE GRASS"], ["DRIFT OU", "CORTA GRAMA"]], [2.5, 1.5, ["NOT LIKE", "THAT"], ["ASSIM", "NÃO"]], [4, 2, ["THE LAWN", "SAYS THANKS"], ["O JARDINEIRO", "AGRADECE"]]],
  },
  "02-nineties": {
    song: ["neon_horizon", 4],
    clips: [
      tall("wt_br_1_race_tomatti_tiger_tallcine", 3.1, 1), tall("algo_9016_race_elfa_gvt_tallcine", 9.1, 1), tall("wt_jp_1_race_mascherati_racer_tallcine", 3.1, 1),
      tall("wt_it_3_race_cavallari_f535_tallcine", 23.9, 1), tall("wt_no_1_race_fido_cupola_tallcine", 3.1, 1), tall("algo_9012_race_fido_bravata_tallcine", 9.1, 1),
      tall("algo_9016_race_mascherati_racer_tall", 23.5, 2),
    ],
    words: [[0, 2, ["REMEMBER", "ARCADES?"], ["LEMBRA DO", "FLIPERAMA?"]], [2, 2, ["90S SOUL", "MODERN DESIGN"], ["ALMA DOS ANOS 90", "CARA DE HOJE"]], [4, 2, ["PURE ARCADE", "ZERO SIMULATOR"], ["ARCADE PURO", "ZERO SIMULADOR"]]],
  },
  "03-last-to-first": {
    song: ["redline_run", 2],
    clips: [
      right("algo_9017_race_fido_cupola_film", 1.1, 2), right("algo_9017_race_fido_cupola_film", 12.4, 1), right("algo_9017_race_fido_cupola_film", 16, 1),
      right("algo_9017_race_fido_cupola_film", 21.6, 1), right("algo_9017_race_fido_cupola_film", 27.9, 1), tall("algo_9013_race_tomatti_tiger_tall", 19, 2),
    ],
    words: [[0, 2, ["YOU START LAST", "GOOD LUCK"], ["VOCÊ LARGA EM ÚLTIMO", "BOA SORTE"]], [2, 2, ["15 RIVALS", "ZERO MERCY"], ["15 RIVAIS", "ZERO DÓ"]], [4, 2, ["FIRST PLACE?", "EARN IT"], ["PRIMEIRO LUGAR?", "SÓ NA RAÇA"]]],
  },
  "04-sofa": {
    song: ["turbo_sunrise", 4],
    clips: [whole("wt_it_3_split4_elfa_gvt_film", 5.6, 2), whole("wt_br_1_split2_fido_cupola_film", 10.6, 2), whole("wt_it_3_split4_elfa_gvt_film", 21, 2), tall("wt_it_3_race_elfa_gvt_tall", 7, 2)],
    words: [[0, 2, ["FOUR FRIENDS", "ONE SCREEN"], ["QUATRO AMIGOS", "UMA TELA"]], [2, 2, ["OR TWO", "ALSO FINE"], ["OU DOIS", "TAMBÉM VALE"]], [4, 2, ["STILL FRIENDS", "AFTERWARDS?"], ["A AMIZADE", "AGUENTA?"]]],
  },
  "05-online": {
    song: ["apex_fever", 4],
    clips: [
      tall("wt_br_1_race_cavallari_f535_tall", 19.3, 1.5), tall("wt_jp_1_race_mascherati_racer_tallcine", 7, 1), tall("algo_9012_race_fido_bravata_tallcine", 18.1, 1.5),
      tall("wt_no_1_race_mascherati_racer_tall", 12.6, 1.5), tall("wt_it_3_race_elfa_gvt_tall", 14.8, 1.5), tall("wt_jp_1_race_tomatti_tiger_tall", 14.4, 2),
    ],
    words: [[0, 2.3, ["SIXTEEN PLAYERS", "ONE CORNER"], ["16 JOGADORES", "UMA CURVA"]], [2.5, 2.2, ["ONLINE RACES", "WITH FRIENDS"], ["CORRIDA ONLINE", "COM OS AMIGOS"]], [4.8, 2.2, ["NOBODY", "BRAKES"], ["NINGUÉM", "FREIA"]]],
  },
  "06-engines": {
    song: ["final_lap", 4], quiet: true,
    clips: [tall("algo_9012_race_fido_bravata_tall", 1.3, 2), tall("wt_no_1_race_mascherati_racer_tall", 1.3, 2), tall("wt_jp_1_race_tomatti_tiger_tall", 1.3, 2), tall("wt_br_1_race_cavallari_f535_tall", 14.4, 2)],
    words: [[0, 1, ["SOUND ON"], ["LIGA O SOM"]], [1, 1, ["FIVE", "CYLINDERS"], ["CINCO", "CILINDROS"]], [2, 2, ["SIX", "CYLINDERS"], ["SEIS", "CILINDROS"]], [4, 2, ["EIGHT", "GOODBYE, EARS"], ["OITO", "TCHAU, OUVIDO"]]],
  },
  "07-rio": {
    song: ["turbo_sunrise", 12],
    clips: [
      tall("wt_br_1_race_cavallari_f535_tall", 19.3, 1), tall("wt_br_1_race_tomatti_tiger_tallcine", 6.1, 1), tall("wt_it_3_race_cavallari_f535_tallcine", 9.1, 1), tall("wt_jp_1_race_tomatti_tiger_tall", 19.6, 1),
      tall("wt_no_1_race_fido_cupola_tallcine", 3.1, 1), tall("wt_no_1_race_mascherati_racer_tall", 6.6, 1), tall("wt_br_1_race_cavallari_f535_tall", 26.4, 2),
    ],
    words: [[0, 2, ["RACE THROUGH", "RIO"], ["ACELERA", "NO RIO"]], [2, 2, ["THEN ITALY", "THEN JAPAN"], ["DEPOIS ITÁLIA", "DEPOIS JAPÃO"]], [4, 2, ["21 COUNTRIES", "TO WIN"], ["21 PAÍSES", "PRA CONQUISTAR"]]],
  },
  "08-endless": {
    song: ["midnight_highway", 4],
    clips: [
      tall("algo_9012_race_fido_bravata_tall", 9.1, 0.5), tall("algo_9014_race_cavallari_f535_tall", 20.7, 0.5), tall("algo_9016_race_mascherati_racer_tall", 7.5, 0.5), tall("algo_9010_race_elfa_gvt_tall", 11, 0.5),
      tall("algo_9019_race_fido_cupola_tall", 13, 0.5), tall("algo_9013_race_tomatti_tiger_tall", 19, 0.5), tall("algo_9018_race_fido_cupola_tall", 4.3, 0.5), tall("algo_9016_race_elfa_gvt_tallcine", 21, 0.5),
      tall("algo_9012_race_fido_bravata_tallcine", 21.1, 0.5), tall("algo_9019_race_fido_cupola_tall", 8.3, 0.5), tall("algo_9010_race_elfa_gvt_tall", 20.5, 0.5), tall("algo_9014_race_mascherati_racer_tall", 4, 0.5),
      tall("algo_9013_race_tomatti_tiger_tall", 3.4, 2),
    ],
    words: [[0, 2, ["NEVER THE SAME", "TRACK TWICE"], ["NUNCA A", "MESMA PISTA"]], [2, 2, ["THE GAME DRAWS", "A NEW ONE"], ["O JOGO DESENHA", "OUTRA"]], [4, 2, ["NO AI", "JUST DICE"], ["SEM IA", "SÓ NOS DADOS"]]],
  },
  "09-corner": {
    song: ["final_lap", 12],
    clips: [tall("wt_it_3_race_cavallari_f535_tall", 5.3, 2), tall("algo_9014_race_mascherati_racer_tall", 7.2, 1), tall("wt_it_3_race_elfa_gvt_tall", 6.5, 2), tall("wt_it_3_race_elfa_gvt_tall", 23.6, 2)],
    words: [[0, 2, ["THIS CORNER", "HATES YOU"], ["ESSA CURVA", "TE ODEIA"]], [2, 1, ["SO DOES", "THIS ONE"], ["ESSA", "TAMBÉM"]], [3, 2, ["NO STEERING HELP", "JUST PRACTICE"], ["SEM AJUDA", "SÓ TREINO"]]],
  },
  "10-loop": {
    song: ["rising_speed", 4], loop: true,
    clips: [tall("wt_jp_1_race_tomatti_tiger_tall", 2.2, 1), tall("wt_jp_1_race_tomatti_tiger_tall", 6.8, 1), tall("algo_9014_race_cavallari_f535_tall", 20.5, 2)],
    words: [[0, 2, ["ONE MORE", "RACE"], ["SÓ MAIS", "UMA"]]],
  },
};

const temporary = path.join(takes, "temporary");

async function make(name, language) {
  const { song: [song, first], clips, words, quiet, loop } = VIDEOS[name];
  const bars = clips.reduce((sum, clip) => sum + clip.bars, 0), ending = bars - END_BARS;
  const captions = words.map(([at, long, en, pt], i) => ({
    out: path.join(temporary, `${i}.mov`), width: SIZE[0], height: 440, seconds: long * bar(song) - 0.06, fit: SAFE.width, here: i === 0, at, y: WORDS_Y,
    lines: { en, pt }[language].map((text) => ({ text, size: 168 })),
  }));
  const [call, small] = END[language];
  captions.push({
    out: path.join(temporary, "end.mov"), width: SIZE[0], height: SAFE.bottom - SAFE.top, seconds: END_BARS * bar(song), fit: SAFE.width, logo: 860, stay: !loop, at: ending, y: SAFE.top,
    lines: [...call.map((text) => ({ text, size: 140, red: true })), ...small.map((text) => ({ text, size: 76 }))],
  });
  await drawWords(captions);
  const master = path.join(temporary, "master.mov"), folder = path.join(out, language);
  cut({
    takes, size: SIZE, clips, loop, words: captions.map(({ out: file, at, y }) => ({ file, at, y })), mark: { ...MARK, from: 1, to: ending },
    song: { name: song, parts: [[first, bars]], volume: quiet ? -17 : -5 }, engines: quiet ? -2 : -9, out: master,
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
