"""Writes the saved demo results into runs.js and index.html, so the page only shows real runs. Usage: python3 site/build-runs.py"""
import json
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = {}
for f in sorted((root / "examples/demo/.earnskeep").glob("*.json")):
    d = json.loads(f.read_text())
    out[d["skill"]["name"]] = {
        "verdict": d["result"]["verdict"], "chance": d["result"].get("chance"),
        "with": d["result"]["with"], "without": d["result"]["without"],
        "opened": sum(r["opened"] for r in d["runs"]),
        "runs": [{k: r[k] for k in ("task", "arm", "passed", "reply")} | {"seconds": round(r["seconds"], 1)} for r in d["runs"]]}
(root / "site/runs.js").write_text("window.RUNS = " + json.dumps(out, indent=1, ensure_ascii=False) + ";\n")

ABOUT = {"orbit-refunds": "The shop’s refund rules", "quality-mindset": "General advice: be accurate, aim for excellence"}
WHY = {"helps": lambda s: f"Luck alone would give a gap this big {s['chance'] * 100:.2g}% of the time.",
       "can't tell": lambda s: "No run passed either way. The skill didn’t get these tasks done, or the checks are wrong."}
table, groups = [], []
for name, s in out.items():
    tasks = list(dict.fromkeys(r["task"] for r in s["runs"]))
    assert s["verdict"] in WHY
    word, cls = s["verdict"].capitalize().replace("'", "’"), "helps" if s["verdict"] == "helps" else "unsure"
    table.append('<tbody role="rowgroup">')
    group = [f'<div class="runs" id="runs-{name}"><h3>{name}</h3><p>{ABOUT[name]}. Result: {word.lower()}.</p>']
    for i, task in enumerate(tasks):
        cells = []
        group.append(f'<h4>{task.capitalize()}</h4><div class="sides">')
        for arm in ("without", "with"):
            runs = [r for r in s["runs"] if r["task"] == task and r["arm"] == arm]
            won = sum(r["passed"] for r in runs)
            cells.append(f'<td role="cell" data-label="{arm.capitalize()} skill" class="{"full" if won else "none"}">{won} of {len(runs)}</td>')
            group.append("<div>" + "".join(
                f'<details><summary><span>{arm.capitalize()} skill, run {n}</span><b class="{"pass" if r["passed"] else "fail"}">{"Passed" if r["passed"] else "Failed"}</b><span class="secs">{r["seconds"]} s</span></summary><p>{escape(r["reply"])}</p></details>'
                for n, r in enumerate(runs, 1)) + "</div>")
        group.append("</div>")
        first = f'<th role="rowheader" scope="rowgroup" rowspan="{len(tasks)}" aria-rowspan="{len(tasks)}" class="skill">{name}<span>{ABOUT[name]}</span></th>' if not i else ""
        last = f'<td role="cell" rowspan="{len(tasks)}" aria-rowspan="{len(tasks)}" class="verdict"><strong class="{cls}">{word}</strong><span>{WHY[s["verdict"]](s)}</span></td>' if not i else ""
        table.append(f'<tr role="row">{first}<th role="rowheader" scope="row" class="task">{task.capitalize()}</th>{"".join(cells)}{last}</tr>')
    table.append("</tbody>")
    groups.append("\n".join(group) + "</div>")

page = root / "site/index.html"
html = page.read_text()
for mark, body in (("table", table), ("replies", groups)):
    start, end = f"<!-- {mark} -->", f"<!-- /{mark} -->"
    html = html[:html.index(start) + len(start)] + "\n" + "\n".join(body) + "\n" + html[html.index(end):]
page.write_text(html)
