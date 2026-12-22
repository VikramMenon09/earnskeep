const $ = s => document.querySelector(s), all = s => document.querySelectorAll(s);

all("[data-copy]").forEach(b => b.onclick = async () => {
  try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; $("#said").textContent = "Copied"; }
  catch { getSelection().selectAllChildren(b.previousElementSibling); b.textContent = "Selected"; $("#said").textContent = "Couldn’t copy. The command is selected."; }
  setTimeout(() => { b.textContent = "Copy"; $("#said").textContent = ""; }, 1800);
});

function show(skill) {
  all("[data-skill]").forEach(b => b.setAttribute("aria-pressed", b.dataset.skill === skill));
  all(".runs").forEach(r => r.hidden = r.id !== "runs-" + skill);
}
$(".tabs").hidden = false;
all("[data-skill]").forEach(b => b.onclick = () => show(b.dataset.skill));
show("orbit-refunds");
all(".runs").forEach(r => r.querySelectorAll(".sides:first-of-type details:first-child").forEach(d => d.open = true));

const size = { tasks: 1, runs: 3 }, most = { tasks: 4, runs: 8 }, cap = 48; // the tool's own --max-runs default
function choose(n, k) { let c = 1; for (let i = 1; i <= k; i++) c = c * (n - k + i) / i; return c; }
function resize() {
  const luck = 1 / choose(2 * size.runs, size.runs) ** size.tasks, total = size.tasks * size.runs * 2;
  const enough = luck <= 0.025, pct = luck < 0.001 ? "under 0.1%" : `${(luck * 100).toPrecision(2).replace(/\.0$/, "")}%`;
  const over = k => total / size[k] * (size[k] + 1) > cap;
  const capped = Object.keys(size).some(k => size[k] < most[k] && over(k));
  $(".outcome").replaceChildren(Object.assign(document.createElement("strong"), { textContent: enough ? "Big enough" : "Too small" }),
    `${total} Claude runs. ` + (enough ? `A perfect score would be luck ${pct} of the time.` : `Even a perfect score would be luck ${pct} of the time, so the result would be “can’t tell”.`) + (capped ? " It won’t go past 48 runs unless you raise the limit." : ""));
  for (const k in size) {
    $("#" + k).textContent = size[k];
    $(`[data-step=${k}][data-by="-1"]`).ariaDisabled = size[k] === 1;
    $(`[data-step=${k}][data-by="1"]`).ariaDisabled = size[k] === most[k] || over(k);
  }
}
all("[data-step]").forEach(b => b.onclick = () => { if (b.ariaDisabled === "true") return; size[b.dataset.step] += +b.dataset.by; resize(); });
resize();
