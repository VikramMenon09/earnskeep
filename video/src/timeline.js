// Shared by the picture (film.js) and the sound (sound.mjs). Seconds. 120 beats a minute, cuts on the bar.
const TL = { end: 37, cuts: { open: 0, trial: 4, replies: 16, filler: 20, small: 26, stale: 29, end: 32 },
  plants1: 7, plants2: 21, gap1: .5, gap2: .25, verdict1: 13.5, verdict2: 24.25, line2: 1.5 };
if (typeof globalThis !== "undefined") globalThis.TL = TL;
