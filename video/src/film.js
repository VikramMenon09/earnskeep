const $ = (s, r = document) => r.querySelector(s), clamp = x => Math.min(1, Math.max(0, x));
const out = (t, at, d = .6) => 1 - Math.pow(1 - clamp((t - at) / d), 4);
const spring = (t, at, d = .8) => { const x = clamp((t - at) / d); return x <= 0 ? 0 : 1 - Math.exp(-6 * x) * Math.cos(9 * x) * (1 - x); };
const wipe = (el, p) => { el.style.clipPath = `inset(-10% ${100 - 105 * p}% -20% -2%)`; };
const facts = RUNS["orbit-refunds"].runs, filler = RUNS["quality-mindset"].runs;
// The order each run finished in the real log.
const LOG1 = ["refund window, without skill: fail (3.6s)", "refund window, with skill: pass (3.7s)", "broken lamp code, without skill: fail (4.1s)", "broken lamp code, with skill: pass (2.7s)", "refund window, with skill: pass (4.1s)", "refund window, without skill: fail (3.9s)", "broken lamp code, with skill: pass (3.0s)", "refund window, without skill: fail (3.3s)", "broken lamp code, without skill: fail (3.8s)", "refund window, with skill: pass (3.5s)", "broken lamp code, with skill: pass (2.8s)", "broken lamp code, without skill: fail (4.4s)"];
const LOG2 = ["refund window, without skill: fail (4.0s)", "broken lamp code, without skill: fail (4.1s)", "refund window, with skill: fail (6.2s)", "broken lamp code, with skill: fail (4.3s)", "refund window, without skill: fail (3.8s)", "refund window, with skill: fail (6.5s)", "broken lamp code, with skill: fail (5.5s)", "refund window, without skill: fail (3.5s)", "broken lamp code, without skill: fail (4.3s)", "broken lamp code, without skill: fail (4.2s)", "broken lamp code, with skill: fail (4.2s)", "refund window, with skill: fail (5.6s)"];
const slots = [];
for (const [id, arm] of [["pw", "without"], ["pp", "with"]]) for (const [r, task] of ["refund window", "broken lamp code"].entries()) {
  const box = document.getElementById(id), lab = document.createElement("div");
  lab.className = "lab"; lab.textContent = task; lab.style.cssText = `${arm === "with" ? "right" : "left"}:60px;top:${88 + r * 350}px`; box.append(lab);
  for (let n = 0; n < 3; n++) {
    const x = 60 + n * 225, y = 92 + r * 350, m = document.createElement("div"), p = document.createElement("div");
    m.className = "mound"; m.style.cssText = `left:${x + 25}px;top:${y + 292}px`; p.className = "plant"; p.style.cssText = `left:${x}px;top:${y + 42}px`;
    box.append(m, p); slots.push({ arm, task, n, p });
  }
}
function sequence(log) {
  const seen = {};
  return log.map(line => {
    const [, task, arm, result] = line.match(/^(.*), (with|without) skill: (pass|fail)/), k = task + arm;
    const n = seen[k] = (seen[k] ?? -1) + 1;
    return { slot: slots.find(s => s.task === task && s.arm === arm && s.n === n), kind: result === "pass" ? "bloom" : "stalk", line };
  });
}
const seq1 = sequence(LOG1), seq2 = sequence(LOG2);
const pick = (runs, arm) => runs.find(r => r.arm === arm && r.task === "refund window" && (arm === "with" || r.reply.length < 330)).reply;
$("#replies .a span").textContent = pick(facts, "without");
$("#replies .b span").textContent = pick(facts, "with");
const SMALL = `orbit-refunds: 1 task x 3 runs x 2 (with, without) = 6 Claude runs on haiku
Each run stops at $0.05, so at most $0.30 at list price. It uses your Claude login and limits.
Too small: even a perfect score would end in "can't tell". Use --runs 4 or more.`;
const STALE = `RE-TEST  orbit-refunds: helps on claude-haiku-5-5, tested 2026-12-21
         the skill changed
current  quality-mindset: can't tell on claude-haiku-5-5, tested 2026-12-21`;
function term(el, text, t, at, hot) {
  el.innerHTML = text.split("\n").map((l, i) => `<div style="opacity:${out(t, at + i * .3, .25)};${hot.includes(i) ? "color:#ffc21f;font-weight:700" : ""}">${l.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</div>`).join("");
}
function planted(seq, t, from, gap) {
  for (const [i, s] of seq.entries()) {
    const p = spring(t, from + i * gap);
    if (s.slot.p.dataset.k !== s.kind) { s.slot.p.innerHTML = `<svg><use href="#${s.kind}"/></svg>`; s.slot.p.dataset.k = s.kind; }
    s.slot.p.style.transform = `scale(${.5 + .5 * p},${p})`; s.slot.p.style.opacity = p > 0 ? 1 : 0;
  }
  const n = Math.min(seq.length, Math.floor((t - from) / gap) + 1);
  $(".log").textContent = n > 0 ? `[${n}/12] ${seq[n - 1].line}` : "";
}
window.seek = t => {
  const c = TL.cuts, now = Object.keys(c).filter(k => t >= c[k]).pop(), id = now === "filler" ? "trial" : now;
  document.querySelectorAll(".s").forEach(s => s.style.visibility = s.id === id ? "visible" : "hidden");
  const u = t - c[now], el = document.getElementById(id);
  if (now === "open") {
    wipe($(".l1", el), out(t, .15, .7)); wipe($(".l2", el), out(t, TL.line2, .8));
    const p = spring(t, TL.line2 + .3, 1.4); $(".flower", el).style.transform = `scale(${.4 + .6 * p},${p}) rotate(${Math.sin(t * 1.6) * 1.2}deg)`;
  }
  if (id === "trial") {
    const second = now === "filler", from = second ? TL.plants2 : TL.plants1, v = second ? TL.verdict2 : TL.verdict1;
    const slide = second ? 1 : out(t, c.trial, .8);
    $("#pw").style.transform = `translateX(${(slide - 1) * 100}%)`; $("#pp").style.transform = `translateX(${(1 - slide) * 100}%)`;
    const head = $(".head", el), text = second ? "And a skill of general advice?" : t < TL.plants1 ? "Same task. Same start. One difference." : "Each plant is one real run.";
    head.textContent = text; head.style.clipPath = `inset(0 ${100 - 100 * out(t, second ? c.filler : t < TL.plants1 ? c.trial + .5 : TL.plants1 - .1, .7)}% 0 0)`;
    planted(second ? seq2 : seq1, t, from, second ? TL.gap2 : TL.gap1);
    const p = out(t, v, .5);
    $(".v", el).textContent = second ? "Can’t tell" : "Helps"; $(".v", el).style.cssText += `;transform:translateY(${(1 - p) * 60}px);opacity:${p}`;
    $(".c", el).innerHTML = second ? "0 of 6 without<br>0 of 6 with" : "0 of 6 without<br>6 of 6 with"; $(".c", el).style.opacity = out(t, v + .25, .4);
  }
  if (now === "replies") { wipe($(".big", el), out(u, 0, .6)); for (const [q, at] of [[".a", .3], [".b", .8]]) { const p = out(u, at, .7); $(q, el).style.transform = `translateY(${(1 - p) * 900}px)`; } }
  if (now === "small" || now === "stale") { wipe($(".big", el), out(u, 0, .6)); const p = out(u, .2, .6), b = $(".term", el); b.style.transform = `translateY(${(1 - p) * 700}px)`; now === "small" ? term(b, SMALL, u, .55, [2]) : term(b, STALE, u, .55, [0, 1]); }
  if (now === "end") {
    wipe($(".big", el), out(u, .05, .7)); wipe($(".t2", el), out(u, .6, .7)); el.querySelectorAll(".t3").forEach((e, i) => { const p = out(u, 1.2 + i * .3, .5); e.style.opacity = p; e.style.transform = `translateY(${(1 - p) * 30}px)`; });
    const p = spring(u, .2, 1.4); $(".flower", el).style.transform = `scale(${.4 + .6 * p},${p}) rotate(${Math.sin(t * 1.6) * 1.2}deg)`;
  }
};
