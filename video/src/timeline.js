// Shared by the picture (film.js) and the sound (sound.mjs). Seconds. Cuts land on two-second bars.
const TL = { end: 41, cuts: { open: 0, task: 4, plan: 10, run: 14, replies: 24, second: 28, stale: 32, end: 36 },
  results1: 15, gap1: .5, verdict1: 21.5, results2: 28.5, gap2: .12, verdict2: 30.25 };
if (typeof globalThis !== "undefined") globalThis.TL = TL;
