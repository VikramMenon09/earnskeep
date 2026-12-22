// Writes music.wav: every sound is synthesized here. node video/src/sound.mjs out.wav
import { writeFileSync } from "node:fs";
import "./timeline.js";
const TL = globalThis.TL, SR = 48000, N = Math.round(TL.end * SR), L = new Float32Array(N), R = new Float32Array(N);
let seed = 7; const noise = () => (seed = (seed * 16807) % 2147483647) / 1073741823.5 - 1;
const hz = m => 440 * 2 ** ((m - 69) / 12);
function add(at, len, fn, gain = 1, pan = 0) {
  const s = Math.round(at * SR), n = Math.round(len * SR), l = gain * Math.sqrt((1 - pan) / 2), r = gain * Math.sqrt((1 + pan) / 2);
  for (let i = 0; i < n && s + i < N; i++) { const v = fn(i / SR, i); L[s + i] += v * l; R[s + i] += v * r; }
}
const sine = (f, t) => Math.sin(6.2832 * f * t);
// Soft electric-piano note, warm pad, low bass, and a quiet interface tick. No drums.
const key = (at, note, gain, pan = 0, len = 3) => { const f = hz(note); add(at, len, t => (sine(f, t) + .28 * sine(2 * f, t) * Math.exp(-t * 3) + .07 * sine(5 * f, t) * Math.exp(-t * 14)) * Math.exp(-t * 1.7) * Math.min(1, t * 120) * Math.min(1, (len - t) * 4), gain, pan); };
const pad = (at, len, notes, g) => notes.forEach((m, k) => add(at, len, t => (sine(hz(m), t) + .5 * sine(hz(m) * 1.003, t) + .12 * sine(hz(m) * 2, t)) * Math.min(1, t / .9, (len - t) / .9), g, k % 2 ? .45 : -.45));
const bass = (at, note, g) => add(at, 2.1, t => (sine(hz(note), t) + .25 * sine(2 * hz(note), t)) * Math.min(1, t * 40, (2.1 - t) * 3) * Math.exp(-t * .5), g);
const tick = (at, g, pan) => { let y = 0; add(at, .05, t => { y += .3 * (noise() - y); return (y + .4 * sine(1500, t)) * Math.exp(-t * 130) * Math.min(1, t * 2500); }, g, pan); };

const chords = { D: [38, 57, 62, 66], Bm: [35, 57, 62, 66], G: [43, 55, 59, 66], A: [45, 57, 61, 64], Em: [40, 55, 59, 66] };
["D", "D", "G", "G", "Bm", "D", "G", "Em", "Bm", "G", "D", "A", "G", "D", "Em", "Em", "G", "A", "D", "D", "D"].forEach((name, b) => {
  const at = b * 2, [low, ...c] = chords[name], still = b < 2 || b >= 19;
  if (at >= TL.end) return;
  pad(at, Math.min(2.8, TL.end - at), c, .05);
  if (b) bass(at, low, .2);
  (still ? [0] : [0, .5, 1, 1.5]).forEach((d, k) => key(at + d, c[[0, 1, 2, 1][k]] + (k === 2 ? 12 : 0), k ? .1 : .15, k % 2 ? .3 : -.3));
});
for (let i = 0; i < 12; i++) { tick(TL.results1 + i * TL.gap1, .3, 0); tick(TL.results2 + i * TL.gap2, .2, 0); }
Object.values(TL.cuts).slice(1).forEach(t => tick(t, .2, 0));
[[TL.verdict1, 66], [TL.verdict1 + .02, 74], [TL.verdict2, 62], [TL.verdict2 + .02, 69]].forEach(([t, m]) => key(t, m, .2, .1, 3));

// One short room echo, then a gentle limit.
const d1 = Math.round(.031 * SR), d2 = Math.round(.047 * SR), d3 = Math.round(.25 * SR);
for (let i = N - 1; i >= 0; i--) { const e = (B, d) => i >= d ? B[i - d] : 0; const l = L[i], r = R[i]; L[i] = l + .16 * e(R, d1) + .1 * e(L, d2) + .07 * e(R, d3); R[i] = r + .16 * e(L, d2) + .1 * e(R, d1) + .07 * e(L, d3); }
const out = Buffer.alloc(44 + N * 4); let peak = 0;
const shape = x => Math.tanh(x);
for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(shape(L[i])), Math.abs(shape(R[i])));
out.write("RIFF"); out.writeUInt32LE(36 + N * 4, 4); out.write("WAVEfmt ", 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write("data", 36); out.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { const f = Math.min(1, (N - i) / (SR * 1.2)); out.writeInt16LE(Math.round(shape(L[i]) / peak * .8 * f * 32767), 44 + i * 4); out.writeInt16LE(Math.round(shape(R[i]) / peak * .8 * f * 32767), 46 + i * 4); }
writeFileSync(process.argv[2], out);
