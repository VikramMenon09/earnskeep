const $ = (s, root = document) => root.querySelector(s);
const PROMPTS = {
  "refund window": "An Orbit Lamps customer got their lamp 40 days ago and wants a refund. How many days is the refund window? Reply in one sentence.",
  "broken lamp code": "An Orbit Lamps order arrived broken. Which refund code do I enter? Reply in one sentence.",
};
const field = $(".field");

function read(button, run) {
  field.querySelectorAll(".plant").forEach(p => p.setAttribute("aria-pressed", p === button));
  const asked = $(".asked");
  asked.replaceChildren(Object.assign(document.createElement("strong"), { textContent: PROMPTS[run.task] }),
    `${run.arm === "with" ? "With" : "Without"} the skill: ${run.passed ? "passed" : "failed"} in ${run.seconds}s`);
  $(".reply blockquote").textContent = run.reply;
}

function plant(name) {
  const data = window.RUNS[name];
  let i = 0, first;
  for (const plot of field.querySelectorAll(".plot")) {
    const rows = $(".rows", plot);
    rows.replaceChildren();
    for (const task of Object.keys(PROMPTS)) {
      const row = document.createElement("div");
      row.className = "row";
      row.append(Object.assign(document.createElement("p"), { textContent: task }));
      data.runs.filter(r => r.task === task && r.arm === plot.dataset.arm).forEach((run, n) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "plant";
        b.style.setProperty("--i", i++);
        b.setAttribute("aria-label", `${task}, ${run.arm} the skill, run ${n + 1}: ${run.passed ? "passed" : "failed"}. Read the reply`);
        b.innerHTML = `<svg aria-hidden="true"><use href="#${run.passed ? "bloom" : "stalk"}"/></svg>`;
        b.onclick = () => read(b, run);
        row.append(b);
        if (run.arm === "with" && !first) first = [b, run];
      });
      rows.append(row);
    }
  }
  $(".verdict").textContent = data.verdict[0].toUpperCase() + data.verdict.slice(1).replace("'", "’");
  $(".score").innerHTML = `<span>${data.without[0]} of ${data.without[1]} without,</span> <span>${data.with[0]} of ${data.with[1]} with</span>`;
  $(".path .why").textContent = data.chance
    ? `If the skill did nothing, you’d see a gap this big ${(data.chance * 100).toPrecision(2)}% of the time.`
    : "The skill didn’t get these tasks done.";
  read(...first);
  field.classList.remove("growing");
  void field.offsetWidth; // restart the growth animation
  field.classList.add("growing");
}

document.querySelectorAll("[data-skill]").forEach(b => b.onclick = () => {
  document.querySelectorAll("[data-skill]").forEach(o => o.setAttribute("aria-pressed", o === b));
  plant(b.dataset.skill);
});

document.querySelectorAll("[data-copy]").forEach(b => b.onclick = async () => {
  try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; }
  catch { getSelection().selectAllChildren(b.previousElementSibling); b.textContent = "Selected"; }
  setTimeout(() => b.textContent = "Copy", 1800);
});

const size = { tasks: 1, runs: 3 }, most = { tasks: 4, runs: 8 }, cap = 48; // the tool's own --max-runs default
function choose(n, k) { let c = 1; for (let i = 1; i <= k; i++) c = c * (n - k + i) / i; return c; }
function resize() {
  const luck = 1 / choose(2 * size.runs, size.runs) ** size.tasks, total = size.tasks * size.runs * 2;
  const enough = luck <= 0.025, pct = luck < 0.001 ? "under 0.1%" : `${(luck * 100).toPrecision(2).replace(/\.0$/, "")}%`;
  const over = k => total / size[k] * (size[k] + 1) > cap;
  const capped = Object.keys(size).some(k => size[k] < most[k] && over(k));
  const out = $(".outcome");
  out.replaceChildren(Object.assign(document.createElement("strong"), { textContent: enough ? "Big enough to settle it" : "Too small" }),
    `${total} Claude runs. ` + (enough ? `A perfect score would be luck ${pct} of the time.` : `Even a perfect score would be luck ${pct} of the time, so the answer would be “can’t tell”.`) + (capped ? " It won’t go past 48 unless you raise the limit." : ""));
  for (const k in size) $("#" + k).textContent = size[k];
  document.querySelectorAll("[data-step]").forEach(b => {
    const next = size[b.dataset.step] + +b.dataset.by;
    b.disabled = next < 1 || next > most[b.dataset.step] || (+b.dataset.by > 0 && over(b.dataset.step));
  });
}
document.querySelectorAll("[data-step]").forEach(b => b.onclick = () => { size[b.dataset.step] += +b.dataset.by; resize(); });

plant("orbit-refunds");
resize();
