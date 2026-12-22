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
function pluck(at, note, gain, pan = 0, len = 1.6, bright = .5) { // Karplus-Strong string
  const p = Math.round(SR / hz(note)), b = Float32Array.from({ length: p }, noise);
  for (let k = 0; k < 2; k++) for (let i = 1; i < p; i++) b[i] = b[i] * bright + b[i - 1] * (1 - bright);
  add(at, len, (t, i) => { const j = i % p, v = b[j]; b[j] = (v + b[(j + 1) % p]) * .4985; return v * Math.min(1, (len - t) * 8); }, gain, pan);
}
const wood = (at, note, gain, pan = 0) => add(at, .7, t => (Math.sin(6.2832 * hz(note) * t) + .35 * Math.sin(6.2832 * hz(note) * 3.93 * t) * Math.exp(-t * 26)) * Math.exp(-t * 9) * Math.min(1, t * 900), gain, pan);
const kick = (at, g) => add(at, .28, t => Math.sin(6.2832 * (48 * t + 5.5 * (1 - Math.exp(-t * 32)))) * Math.exp(-t * 13), g);
const shake = (at, g) => { let y = 0; add(at, .09, t => { const x = noise(), h = x - y; y = x; return h * Math.exp(-t * 55) * Math.min(1, t * 400); }, g, .3); };
const clap = (at, g) => { let y = 0; add(at, .16, t => { y += .35 * (noise() - y); return (noise() - y) * Math.exp(-t * 28); }, g, -.15); };
const thud = (at, g, pan) => { let y = 0; add(at, .22, t => { y += .06 * (noise() - y); return (Math.sin(6.2832 * 92 * t) * .7 + y * 2.2) * Math.exp(-t * 20); }, g, pan); };
const whoosh = (at, g) => { let y = 0; add(at, .6, t => { const e = Math.sin(Math.PI * Math.min(1, t / .6)); y += (.03 + .2 * e) * (noise() - y); return y * e * e; }, g); };
const pad = (at, len, notes, g) => notes.forEach((m, k) => add(at, len, t => { const f = hz(m); return (Math.sin(6.2832 * f * t) + .4 * Math.sin(6.2832 * f * 2.003 * t)) * Math.min(1, t * 1.6, (len - t) * 1.6); }, g, k % 2 ? .4 : -.4));

const chords = { G: [55, 59, 62, 67], C: [55, 60, 64, 67], D: [57, 62, 66, 69], Em: [55, 59, 64, 67], Am: [57, 60, 64, 69] };
const bars = ["G", "G", "C", "G", "D", "Em", "C", "D", "G", "C", "Em", "Am", "D", "C", "D", "G", "C", "G", "G"]; // two seconds each
bars.forEach((name, b) => {
  const at = b * 2, c = chords[name], full = b >= 2 && b < 16 && b !== 10, last = b >= 17;
  if (at >= TL.end - .5) return;
  pad(at, Math.min(2.15, TL.end - at), c, .02);
  (last ? [0] : [0, 1, 2, 3, 4, 5, 6, 7]).forEach(k => pluck(at + k * .25, c[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12 * (k % 4 === 3), k ? .15 : .21, k % 2 ? .35 : -.35));
  if (last) c.forEach((m, k) => pluck(at + k * .05, m + 12, .17, k / 4 - .4, 2.6));
  if (b) pluck(at, c[0] - 24 + (c[0] > 56 ? 0 : 12), .4, 0, 1.8, .22);
  if (full) for (let k = 0; k < 4; k++) { kick(at + k * .5, k % 2 ? .22 : .42); shake(at + k * .5 + .25, .13); shake(at + k * .5, .06); if (k % 2) clap(at + k * .5, .1); }
});
[[14, 74], [14.25, 76], [14.5, 79], [15, 83], [15.5, 79], [32.5, 74], [32.75, 79], [33, 83], [33.5, 86], [34, 83]].forEach(([t, m]) => wood(t, m, .15, .2));
Object.values(TL.cuts).slice(1).forEach(t => whoosh(t - .32, .55));
add(TL.line2 + .25, .5, t => Math.sin(6.2832 * (300 * t + 500 * t * t)) * Math.exp(-t * 8) * Math.min(1, t * 200), .12);
const order = "fpfppfpffppf"; // same order as the real log in film.js
[...order].forEach((r, i) => { const t = TL.plants1 + i * TL.gap1; r === "p" ? (wood(t, [79, 81, 83, 86, 88, 91][order.slice(0, i).split("p").length - 1], .24, .45)) : thud(t, .34, -.45); });
[..."wwppwppwwwpp"].forEach((s, i) => thud(TL.plants2 + i * TL.gap2, .27, s === "p" ? .45 : -.45));
[67, 71, 74, 79].forEach((m, k) => wood(TL.verdict1 + k * .06, m, .2, k / 4 - .4));
[64, 63].forEach((m, k) => wood(TL.verdict2 + k * .22, m, .22));

// One short room echo, then a gentle limit.
const d1 = Math.round(.031 * SR), d2 = Math.round(.047 * SR), d3 = Math.round(.25 * SR);
for (let i = N - 1; i >= 0; i--) { const e = (B, d) => i >= d ? B[i - d] : 0; const l = L[i], r = R[i]; L[i] = l + .16 * e(R, d1) + .1 * e(L, d2) + .07 * e(R, d3); R[i] = r + .16 * e(L, d2) + .1 * e(R, d1) + .07 * e(L, d3); }
const out = Buffer.alloc(44 + N * 4); let peak = 0;
const shape = x => Math.tanh(x * 1.5);
for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(shape(L[i])), Math.abs(shape(R[i])));
out.write("RIFF"); out.writeUInt32LE(36 + N * 4, 4); out.write("WAVEfmt ", 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write("data", 36); out.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { const f = Math.min(1, (N - i) / (SR * 1.2)); out.writeInt16LE(Math.round(shape(L[i]) / peak * .8 * f * 32767), 44 + i * 4); out.writeInt16LE(Math.round(shape(R[i]) / peak * .8 * f * 32767), 46 + i * 4); }
writeFileSync(process.argv[2], out);
