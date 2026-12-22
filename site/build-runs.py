"""Writes runs.js from the saved demo results, so the page only shows real runs. Usage: python3 site/build-runs.py"""
import json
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
