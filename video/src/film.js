const $ = (s, r = document) => r.querySelector(s), clamp = x => Math.min(1, Math.max(0, x));
const ease = (t, at, d = .35) => 1 - Math.pow(1 - clamp((t - at) / d), 3);
const rise = (el, p) => { el.style.opacity = p; el.style.transform = `translateY(${(1 - p) * 14}px)`; };
// The order each run finished in the real logs.
const LOG1 = ["refund window, without skill: fail (3.6s)", "refund window, with skill: pass (3.7s)", "broken lamp code, without skill: fail (4.1s)", "broken lamp code, with skill: pass (2.7s)", "refund window, with skill: pass (4.1s)", "refund window, without skill: fail (3.9s)", "broken lamp code, with skill: pass (3.0s)", "refund window, without skill: fail (3.3s)", "broken lamp code, without skill: fail (3.8s)", "refund window, with skill: pass (3.5s)", "broken lamp code, with skill: pass (2.8s)", "broken lamp code, without skill: fail (4.4s)"];
const LOG2 = ["refund window, without skill: fail (4.0s)", "broken lamp code, without skill: fail (4.1s)", "refund window, with skill: fail (6.2s)", "broken lamp code, with skill: fail (4.3s)", "refund window, without skill: fail (3.8s)", "refund window, with skill: fail (6.5s)", "broken lamp code, with skill: fail (5.5s)", "refund window, without skill: fail (3.5s)", "broken lamp code, without skill: fail (4.3s)", "broken lamp code, without skill: fail (4.2s)", "broken lamp code, with skill: fail (4.2s)", "refund window, with skill: fail (5.6s)"];
const TASK = `[[task]]
name = "broken lamp code"
prompt = """An Orbit Lamps order arrived broken. \\
Which refund code do I enter? \\
Reply in one sentence."""
expect = [{ reply_contains = "ORB-7K" }]`;
const PLAN = `orbit-refunds: 2 tasks x 3 runs x 2 (with, without) = 12 Claude runs on haiku
Each run stops at $0.05, so at most $0.60 at list price.
It uses your Claude login and limits.
Start 12 Claude runs? [y/N]`;
const STALE = `RE-TEST  orbit-refunds: helps on claude-haiku-5-5, tested 2026-12-21
         the skill changed
current  quality-mindset: can't tell on claude-haiku-5-5, tested 2026-12-21`;
const lines = (el, text, t, at, step = .16) => el.innerHTML = text.split("\n").map((l, i) => `<div style="opacity:${ease(t, at + i * step, .25)}">${l.replace(/</g, "&lt;").replace(/^RE-TEST/, "<b class='g'>RE-TEST</b>") || " "}</div>`).join("");
const pick = arm => RUNS["orbit-refunds"].runs.find(r => r.arm === arm && r.task === "refund window").reply;
$("#replies .w .q").textContent = pick("without"); $("#replies .p .q").textContent = pick("with");

function test(t, log, from, gap, verdictAt, word, why, cls) {
  const el = $("#run"), n = Math.max(0, Math.min(log.length, Math.floor((t - from) / gap + 1e-6) + 1)), done = log.slice(0, n);
  $(".log", el).innerHTML = done.map((l, i) => `<div>[${i + 1}/12] ${l.replace(/pass/, "<span class='g'>pass</span>")}</div>`).join("");
  ["refund window", "broken lamp code"].forEach((task, r) => ["without", "with"].forEach((arm, c) => {
    const mine = done.filter(l => l.startsWith(`${task}, ${arm} skill`)), cell = el.querySelectorAll("tr")[r + 1].children[c + 1], won = mine.filter(l => l.includes("pass")).length;
    cell.innerHTML = mine.length ? (won ? `<b>${won} of ${mine.length}</b>` : `${won} of ${mine.length}`) : "";
  }));
  const res = $(".res", el); $("b", res).textContent = word; $("b", res).className = cls; $("span", res).textContent = why; rise(res, ease(t, verdictAt));
}
window.seek = t => {
  const c = TL.cuts, now = Object.keys(c).filter(k => t >= c[k]).pop(), id = now === "second" ? "run" : now, u = t - c[now], el = document.getElementById(id);
  document.querySelectorAll(".s").forEach(s => s.style.visibility = s === el ? "visible" : "hidden");
  if (now === "open") { rise($("h1", el), ease(t, .1, .5)); rise($("p", el), ease(t, 1, .5)); }
  else if (now !== "end" && now !== "second") rise($("h1", el), ease(u, 0));
  if (now === "task") { lines($(".code", el), TASK, u, .5, .35); rise($(".under", el), ease(u, 3)); }
  if (now === "plan") { lines($(".code", el), PLAN, u, .4, .35); rise($(".under", el), ease(u, 2)); }
  if (now === "stale") { lines($(".code", el), STALE, u, .4, .3); rise($(".under", el), ease(u, 1.6)); }
  if (now === "replies") { rise($(".w", el), ease(u, .15)); rise($(".p", el), ease(u, .4)); }
  if (now === "run") { $("h1", el).textContent = "Each task runs with the skill and without it"; $(".name", el).textContent = "orbit-refunds"; test(t, LOG1, TL.results1, TL.gap1, TL.verdict1, "Helps", "Luck alone would give a gap this big 0.25% of the time.", "g"); }
  if (now === "second") { $("h1", el).textContent = "If it can’t tell, it says so"; $(".name", el).textContent = "quality-mindset"; test(t, LOG2, TL.results2, TL.gap2, TL.verdict2, "Can’t tell", "No run passed either way. The skill didn’t get these tasks done, or the checks are wrong.", "m"); }
  if (now === "end") el.querySelectorAll(".a").forEach((e, i) => rise(e, ease(u, .1 + i * .3, .45)));
};
