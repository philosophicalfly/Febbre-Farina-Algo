/** Facts and texts about the game that more than one page uses. */

export const CONTROLS = [
  ["Accelerate", "W or up arrow", "Right trigger, or the bottom button"],
  ["Brake", "S or down arrow", "Left bumper"],
  ["Steer", "A and D, or the arrows", "Left stick or d-pad"],
  ["Drift, while held", "Shift", "Left trigger"],
  ["Boost", "Space, N or E", "Left button or right bumper"],
  ["Look back, while held", "B", "Top button"],
  ["Back to the middle of the road", "R", "Select"],
  ["Pause", "Esc or P", "Start"],
];

export const FAQ = [
  {
    q: "What is Febbre Farina?",
    a: "An arcade racing game in the style of the nineties, with ten Italian cars to start with and more to unlock. You race fifteen rivals in a World Tour, a championship or a quick race, or drive alone against the clock.",
  },
  {
    q: "Can I play with friends on one screen?",
    a: "Yes. Two, three or four players share the screen. Two of you can split it across, down the middle or along a diagonal. Two can share the keyboard; for three or four players add gamepads.",
  },
  {
    q: "Is there online multiplayer?",
    a: "Yes, when the game comes out. You open a private room, send your friends the code and race with up to sixteen cars, one race or a whole championship. Everything else works without internet.",
  },
  {
    q: "When does it come out, and on what?",
    a: "Early 2027 is the plan, for desktop and mobile. Desktop means Windows, macOS and Linux, including Batocera boxes. It was made for a small PC with an Intel HD 620, an ordinary office graphics chip, so it does not ask for much.",
  },
  {
    q: "Are the tracks made by AI?",
    a: "No. Outside the World Tour, tracks come from our own algorithm, tuned by hand. It works offline on your device, picks the best of many layouts and checks every track before you race it.",
  },
  {
    q: "Do I need a gamepad?",
    a: "No. Everything works on a keyboard. A gamepad is nicer for steering, and the game was tuned on one.",
  },
  {
    q: "Does the car steer or drift by itself?",
    a: "No. There is no steering help. If you let go in a bend, the car runs straight on. It drifts only while you hold the drift button.",
  },
];

export const DRIVING = [
  { title: "Read the signs", text: "White arrows mark an easy bend: just steer. Yellow arrows mean brake or drift, or you run wide.", pictures: ["sign-white", "sign-yellow"] },
  { title: "Hold the wheel in", text: "Nothing steers for you. Hold the wheel into a bend and the car stays where you put it. Let go and it runs wide.", pictures: ["wheel"] },
  { title: "Drift with the button", text: "Hold drift and pick a side. The side is locked until you let go. Turning costs speed, and a drift costs more.", pictures: ["drift"] },
  { title: "Boost on straights", text: "You start with three bottles of three seconds each. Two more lie on the road, and every player can take both on every lap.", pictures: ["boost"] },
];
