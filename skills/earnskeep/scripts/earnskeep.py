#!/usr/bin/env python3
"""earnskeep: does this agent skill help with YOUR tasks? Runs them with and without it."""
from __future__ import annotations

import sys

if sys.version_info < (3, 11):
    sys.exit("earnskeep needs Python 3.11 or newer (this is %d.%d)." % sys.version_info[:2])

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

VERSION = "0.1.0"
ALPHA = 0.025  # per direction, so 5% overall
MAX_ERROR_SHARE = 0.2
SAFE_TOOLS = ["Read", "Glob", "Grep", "Edit", "Write", "Skill"]
IGNORED = {".git", ".earnskeep", "__pycache__", ".DS_Store", "node_modules"}
CHECKS = {"reply_contains", "reply_lacks", "reply_matches", "file_exists", "file_contains", "command"}
STARTER = '''# Describe a few jobs you actually do. Each one runs with and without the skill.
# A run passes only if every check in `expect` passes.

[[task]]
name = "short name"
prompt = """What you would really type to Claude."""
expect = [
  { reply_contains = "text the answer must include" },   # ignores upper/lower case
  # { reply_lacks = "text it must not include" },
  # { reply_matches = "a regular expression" },
  # { file_exists = "report.md" },
  # { file_contains = ["report.md", "Total"] },
  # { command = "npm test" },                            # passes on exit code 0
]
# files = "fixtures/my-project"   # a file or folder copied into each clean workspace
# tools = ["Bash"]                # extra Claude Code tools; Bash runs commands as you
'''


LIVE: set[subprocess.Popen] = set()  # every child process, so stopping stops them all
STOP = threading.Event()


class Problem(Exception):
    """Something the user can fix. Printed without a traceback."""


# ---------- reading the inputs ----------

def tree_hash(path: Path) -> str:
    h = hashlib.sha256()
    if path.is_file():
        files = [(path.name, path)]
    else:
        files = []
        for root, dirs, names in os.walk(path, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in IGNORED)
            files += [(str((Path(root) / n).relative_to(path)), Path(root) / n)
                      for n in names if n not in IGNORED]
    for rel, file in sorted(files):
        if not file.is_file():
            continue
        data = file.read_bytes()
        h.update(f"{rel}\0{len(data)}\0".encode())
        h.update(data)
    return h.hexdigest()


def refuse_outside_links(folder: Path) -> None:
    for item in folder.rglob("*"):
        if item.is_symlink() and not item.resolve().is_relative_to(folder):
            raise Problem(f"{item} links outside its folder, so I won't copy it.")
        if item.is_symlink() and not item.exists():
            raise Problem(f"{item} is a broken link. Fix or remove it first.")


def load_skill(raw: str) -> dict:
    path = Path(raw).expanduser()
    if path.name == "SKILL.md":
        path = path.parent
    path = path.resolve()
    if not (path / "SKILL.md").is_file():
        raise Problem(f"No SKILL.md in {path}. Point me at the skill's folder.")
    refuse_outside_links(path)
    return {"name": path.name, "path": str(path), "hash": tree_hash(path)}


def load_tasks(raw: str) -> tuple[list[dict], str]:
    file = Path(raw)
    if not file.is_file():
        raise Problem(f"No {raw} here. Run `earnskeep init` to create one.")
    try:
        data = tomllib.loads(file.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise Problem(f"{raw} isn't valid TOML: {e}")
    tasks = data.get("task")
    if not isinstance(tasks, list) or not tasks:
        raise Problem(f"{raw} has no [[task]] entries.")
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode())
    seen = set()
    for i, t in enumerate(tasks, 1):
        name = t.get("name")
        where = f"Task {i}" + (f" ({name})" if name else "")
        if unknown := set(t) - {"name", "prompt", "expect", "files", "tools"}:
            raise Problem(f"{where}: unknown setting {', '.join(sorted(unknown))}.")
        for key in ("name", "prompt"):
            if not isinstance(t.get(key), str) or not t[key].strip():
                raise Problem(f"{where}: needs a `{key}`.")
        if name in seen:
            raise Problem(f"Two tasks are called {name!r}.")
        seen.add(name)
        tools = t.setdefault("tools", [])
        if not isinstance(tools, list) or not all(isinstance(x, str) and re.fullmatch(r"\w+", x) for x in tools):
            raise Problem(f'{where}: `tools` must be a list of tool names, like ["Bash"].')
        if not isinstance(t.get("expect"), list) or not t["expect"]:
            raise Problem(f"{where}: needs at least one check in `expect`.")
        for check in t["expect"]:
            validate_check(where, check)
        if "files" in t:
            source = (file.parent / t["files"]).resolve()
            if not source.exists():
                raise Problem(f"{where}: files {t['files']!r} not found.")
            if not source.is_relative_to(file.parent.resolve()):
                raise Problem(f"{where}: files must sit in the same folder as {file.name}, or below it.")
            if file.resolve().is_relative_to(source):
                raise Problem(f"{where}: files can't include {file.name} itself, or Claude would see the answers. "
                              "Put them in a subfolder.")
            refuse_outside_links(source)
            digest.update(tree_hash(source).encode())
            t["files"] = str(source)
    return tasks, digest.hexdigest()


def validate_check(where: str, check: object) -> None:
    if not isinstance(check, dict) or len(check) != 1 or not set(check) <= CHECKS:
        raise Problem(f"{where}: each check is one of {', '.join(sorted(CHECKS))}.")
    (kind, value), = check.items()
    if kind == "file_contains":
        good = isinstance(value, list) and len(value) == 2 and all(isinstance(v, str) and v for v in value)
    else:
        good = isinstance(value, str) and value != ""
    if not good:
        raise Problem(f"{where}: {kind} needs " +
                      ('["path", "text"].' if kind == "file_contains" else "some text."))
    if kind == "reply_matches":
        try:
            re.compile(value)
        except re.error as e:
            raise Problem(f"{where}: bad regular expression {value!r}: {e}")


# ---------- running Claude ----------

class Claude:
    """Runs Claude Code headless, with the user's own skills, settings and MCP servers left out."""

    def __init__(self) -> None:
        self.exe = shutil.which("claude")
        if not self.exe:
            raise Problem("Claude Code isn't installed (no `claude` on your PATH).")

    def version(self) -> str:
        try:
            out = subprocess.run([self.exe, "--version"], capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.TimeoutExpired) as e:
            raise Problem(f"`claude --version` failed: {e}")
        return out.split()[0] if out.split() else "unknown"

    def __call__(self, prompt: str, cwd: Path, model: str, tools: list[str], timeout: float, budget: float) -> dict:
        settings = {} if "Bash" in tools else {"disableSkillShellExecution": True, "disableAllHooks": True}
        cmd = [self.exe, "-p", "--model", model, "--output-format", "stream-json", "--verbose",
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               # Edits inside the workspace are accepted; anything that would prompt is denied.
               "--permission-mode", "acceptEdits", "--permission-prompts", "none",
               "--tools", ",".join(SAFE_TOOLS + tools), "--allowedTools", ",".join(["Skill"] + tools),
               "--settings", json.dumps(settings), "--max-budget-usd", str(budget)]
        env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
        start = time.monotonic()
        proc = start_process(cmd, cwd=cwd, env=env, text=True, encoding="utf-8", errors="replace",
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out, err = proc.communicate(prompt, timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_group(proc)
            out, err = proc.communicate()
            return {**parse_stream(out), "status": "timeout", "seconds": time.monotonic() - start}
        finally:
            LIVE.discard(proc)
        run = parse_stream(out)
        run["seconds"] = time.monotonic() - start
        if run["status"] == "error" and not run["error"]:
            run["error"] = (err.strip() or f"claude exited with code {proc.returncode}")[-400:]
        return run


def start_process(cmd, **options) -> subprocess.Popen:
    proc = subprocess.Popen(cmd, start_new_session=True, **options)
    LIVE.add(proc)
    if STOP.is_set():
        kill_group(proc)
    return proc


def kill_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        proc.kill()


def parse_stream(out: str) -> dict:
    run = {"status": "error", "reply": "", "error": "", "model": None, "cost": None, "tokens": None, "opened": []}
    for line in out.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            run["model"] = event.get("model")
        elif kind == "assistant":
            for block in event.get("message", {}).get("content", []):
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    data = block.get("input") or {}
                    if block.get("name") == "Skill":
                        run["opened"].append(str(data.get("skill", "")))
                    elif block.get("name") == "Read" and str(data.get("file_path", "")).endswith("SKILL.md"):
                        run["opened"].append(Path(data["file_path"]).parent.name)
        elif kind == "result":
            run["cost"] = event.get("total_cost_usd")
            usage = event.get("usage") or {}
            run["tokens"] = sum(usage.get(k) or 0 for k in (
                "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
            run["reply"] = event.get("result") or ""
            if not event.get("is_error"):
                run["status"] = "done"
            elif str(event.get("subtype", "")).startswith("error_max"):
                run["status"] = "limit"  # ran out of turns or budget: a real failure to finish
            else:
                run["error"] = (run["reply"] or str(event.get("subtype")))[:400]
    return run


# ---------- one run ----------

def failed_check(check: dict, reply: str, cwd: Path) -> str | None:
    (kind, value), = check.items()
    if kind == "reply_contains":
        ok = value.lower() in reply.lower()
    elif kind == "reply_lacks":
        ok = value.lower() not in reply.lower()
    elif kind == "reply_matches":
        ok = re.search(value, reply) is not None
    elif kind == "command":
        proc = start_process(value, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            ok = proc.wait(timeout=120) == 0
        except subprocess.TimeoutExpired:
            kill_group(proc)
            proc.wait()
            ok = False
        finally:
            LIVE.discard(proc)
    else:
        path = (cwd / (value if kind == "file_exists" else value[0])).resolve()
        ok = path.is_relative_to(cwd.resolve()) and path.is_file()
        if ok and kind == "file_contains":
            ok = value[1].lower() in path.read_text(encoding="utf-8", errors="replace").lower()
    return None if ok else f"{kind} {value!r}"


def one_run(runner, task: dict, skill: dict | None, args) -> dict:
    ignore = shutil.ignore_patterns(*IGNORED)
    with tempfile.TemporaryDirectory(prefix="earnskeep-", ignore_cleanup_errors=True) as tmp:
        cwd = Path(tmp).resolve() / "work"
        cwd.mkdir()
        if "files" in task:
            source = Path(task["files"])
            if source.is_dir():
                shutil.copytree(source, cwd, ignore=ignore, dirs_exist_ok=True)
            else:
                shutil.copy2(source, cwd)
            # Settings in the task's files could grant tools or run code, so they never reach Claude.
            for name in ("settings.json", "settings.local.json"):
                (cwd / ".claude" / name).unlink(missing_ok=True)
        installed = None
        if skill:
            installed = cwd / ".claude" / "skills" / skill["name"]
            shutil.copytree(skill["path"], installed, ignore=ignore)
        run = runner(task["prompt"], cwd, args.model, task["tools"], args.timeout, args.budget)
        run["opened"] = bool(skill) and any(o.split(":")[-1] == skill["name"] for o in run["opened"])
        if installed:  # so a check can't pass just by finding the skill's own files
            shutil.rmtree(installed, ignore_errors=True)
        if run["status"] == "error":
            run["passed"] = None
        else:
            why = {"timeout": "timed out", "limit": "ran out of budget or turns"}.get(run["status"])
            why = why or next(filter(None, (failed_check(c, run["reply"], cwd) for c in task["expect"])), None)
            run["passed"] = why is None
            run["why"] = why
    run["reply"] = run["reply"][:4000]
    return run


# ---------- the verdict ----------

def chances(strata: list[tuple[int, int, int, int]]) -> tuple[float, float]:
    """Exact test, compared within each task (passes_with, runs_with, passes_without, runs_without).

    If the skill did nothing, each task's passes would be spread between the two sides at random.
    Returns the chance of a total at least this good, and at least this bad, for the skill.
    """
    dist, seen = {0: 1}, 0
    for a, n, b, m in strata:
        seen += a
        ways = {k: math.comb(n, k) * math.comb(m, a + b - k) for k in range(max(0, a + b - m), min(n, a + b) + 1)}
        merged: dict[int, int] = {}
        for total, w in dist.items():
            for k, v in ways.items():
                merged[total + k] = merged.get(total + k, 0) + w * v
        dist = merged
    everything = sum(dist.values())
    return (sum(w for k, w in dist.items() if k >= seen) / everything,
            sum(w for k, w in dist.items() if k <= seen) / everything)


def best_chance(tasks: int, runs: int) -> float:
    return 1 / math.comb(2 * runs, runs) ** tasks


def judge(runs: list[dict], tasks: list[str], each: int) -> dict:
    """`each` is how many runs per task and side were planned. Missing ones didn't complete."""
    rows = []
    for name in tasks:
        side = {arm: [r["passed"] for r in runs if r["task"] == name and r["arm"] == arm and r["passed"] is not None]
                for arm in ("with", "without")}
        rows.append({"task": name, "with": [sum(side["with"]), len(side["with"])],
                     "without": [sum(side["without"]), len(side["without"])]})
    a, n = (sum(r["with"][i] for r in rows) for i in (0, 1))
    b, m = (sum(r["without"][i] for r in rows) for i in (0, 1))
    planned = 2 * each * len(tasks)
    lost = planned - n - m
    better, worse = chances([(*r["with"], *r["without"]) for r in rows])
    # Runs that didn't complete could have gone either way. A verdict must hold even if they all went against it.
    sure_better = chances([(r["with"][0], each, r["without"][0] + each - r["without"][1], each) for r in rows])[0]
    sure_worse = chances([(r["with"][0] + each - r["with"][1], each, r["without"][0], each) for r in rows])[1]
    out = {"verdict": "can't tell", "rows": rows, "with": [a, n], "without": [b, m], "lost": lost}
    if lost > MAX_ERROR_SHARE * planned:
        out["reason"] = f"{lost} of {planned} runs didn't complete, so the comparison isn't fair."
    elif sure_better <= ALPHA:
        out |= {"verdict": "helps", "chance": sure_better}
    elif sure_worse <= ALPHA:
        out |= {"verdict": "hurts", "chance": sure_worse}
    elif min(better, worse) <= ALPHA:
        out["reason"] = f"{lost} runs didn't complete, and they could have changed the answer."
    elif a == n and b == m:
        out["reason"] = "Every run passed without the skill too. Try harder tasks, or you may not need it."
    elif a == b == 0:
        out["reason"] = "No run passed either way. The skill didn't get these tasks done, or your `expect` rules are off."
    else:
        out["reason"] = f"A gap like this could easily be luck ({percent(min(better, worse))} if the skill did nothing)."
    return out


def percent(p: float) -> str:
    return "under 0.1%" if p < 0.001 else f"{p * 100:.2g}%"


# ---------- output ----------

def paint(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if sys.stdout.isatty() and "NO_COLOR" not in os.environ else text


def average(runs: list[dict], arm: str, key: str) -> float | None:
    values = [r[key] for r in runs if r["arm"] == arm and r["passed"] is not None and r.get(key) is not None]
    return sum(values) / len(values) if values else None


def show(record: dict) -> None:
    res, runs = record["result"], record["runs"]
    width = max(4, *(len(r["task"]) for r in res["rows"])) if res["rows"] else 4
    print(f"\n{record['skill']['name']} · {record['model']} · Claude Code {record['claude_version']}\n")
    print(f"  {'TASK':<{width}}  WITHOUT  WITH")
    for row in [*res["rows"], {"task": "all", "with": res["with"], "without": res["without"]}]:
        print(f"  {row['task']:<{width}}  {'%d/%d' % tuple(row['without']):<7}  {'%d/%d' % tuple(row['with'])}")
    color = {"helps": "1;32", "hurts": "1;31"}.get(res["verdict"], "1;33")
    print("\n  " + paint(res["verdict"].upper(), color))
    if "chance" in res:
        print(f"  If the skill did nothing, you'd see a gap this big {percent(res['chance'])} of the time.")
    else:
        print(f"  {res['reason']}")
    opened = sum(r["opened"] for r in runs if r["arm"] == "with" and r["passed"] is not None)
    print(f"  Claude opened the skill in {opened} of {res['with'][1]} runs.")
    if res["with"][1] and not opened:
        print("  It never opened it, so this says nothing about the skill's advice, only that it didn't trigger.")
    for label, key, fmt in (("Tokens", "tokens", "{:,.0f}"), ("Cost", "cost", "${:.4f}"), ("Time", "seconds", "{:.1f}s")):
        before, after = average(runs, "without", key), average(runs, "with", key)
        if before is not None and after is not None:
            print(f"  {label + ' per run':<15} {fmt.format(before)} without, {fmt.format(after)} with")
    if blank := sum(r["passed"] is not None and r["cost"] is None for r in runs):
        print(f"  {blank} runs gave no token or cost figures (usually timeouts), so those averages leave them out.")
    misses = dict.fromkeys(f"{r['task']} ({r['arm']}): {r['why']}" for r in runs if r["passed"] is False)
    if misses:
        print("\n  Why runs failed")
        for miss in misses:
            print(f"    {miss}")
    errors = dict.fromkeys(r["error"] for r in runs if r["passed"] is None and r["error"])
    for error in errors:
        print(f"\n  Claude error: {error}")


def confirm(count: int, given: int | None) -> None:
    if given is not None:
        if given != count:
            raise Problem(f"--confirm {given} doesn't match this plan, which needs {count} runs. Nothing was run.")
        return
    if not sys.stdin.isatty():
        raise Problem(f"Nothing was run. To go ahead, add --confirm {count}")
    if input(f"Start {count} Claude runs? [y/N] ").strip().lower() not in ("y", "yes"):
        raise Problem("Nothing was run.")


# ---------- commands ----------

def cmd_init(args, runner=None) -> None:
    try:
        with open(args.tasks, "x", encoding="utf-8") as f:
            f.write(STARTER)
    except FileExistsError:
        raise Problem(f"{args.tasks} already exists. I left it alone.")
    print(f"Wrote {args.tasks}. Fill in a few real tasks, then: earnskeep run path/to/skill --model sonnet")


def cmd_run(args, runner=None) -> None:
    skill = load_skill(args.skill)
    tasks, tasks_hash = load_tasks(args.tasks)
    for t in tasks:
        if "files" in t and (Path(t["files"]) / ".claude" / "skills" / skill["name"]).exists():
            raise Problem(f"Task {t['name']!r}: its files already contain this skill, so there is no fair 'without' side.")
    if Path(args.tasks).resolve().is_relative_to(skill["path"]):
        raise Problem(f"Keep {args.tasks} outside the skill's folder, or Claude would see the answers.")
    count = len(tasks) * args.runs * 2
    print(f"{skill['name']}: {len(tasks)} task{'s' * (len(tasks) != 1)} x {args.runs} runs x 2 (with, without) "
          f"= {count} Claude runs on {args.model}")
    print(f"Each run stops at ${args.budget:.2f}, so at most ${count * args.budget:.2f} at list price. "
          "It uses your Claude login and limits.")
    if best_chance(len(tasks), args.runs) > ALPHA:
        enough = next(r for r in range(1, 9) if best_chance(len(tasks), r) <= ALPHA)
        print(f"Too small: even a perfect score would end in \"can't tell\". Use --runs {enough} or more.")
    if extra := sorted({x for t in tasks for x in t["tools"]}):
        print(f"Extra tools on, with no further questions asked: {', '.join(extra)}. Only go ahead with a skill you trust.")
    if any("command" in c for t in tasks for c in t["expect"]):
        print("Some checks run commands as you, on files Claude and the skill just wrote. Only go ahead with a skill you trust.")
    if count > args.max_runs:
        raise Problem(f"That is over the {args.max_runs}-run cap. Lower --runs, or raise --max-runs.")
    if args.plan:
        return
    confirm(count, args.confirm)
    runner = runner or Claude()
    version = runner.version()

    # Swap which side goes first each round, so a slow patch doesn't hit one side only.
    jobs = [(t, arm) for i in range(args.runs) for t in tasks
            for arm in (("with", "without") if i % 2 else ("without", "with"))]
    runs: list[dict] = []
    lock, halt = threading.Lock(), threading.Event()
    STOP.clear()

    def work(job) -> None:
        if halt.is_set() or STOP.is_set():
            return
        task, arm = job
        try:
            run = one_run(runner, task, skill if arm == "with" else None, args)
        except Exception as e:  # one broken run must not throw away the finished, paid ones
            run = {"passed": None, "error": f"{type(e).__name__}: {e}"[:400], "reply": "", "opened": False,
                   "status": "error", "model": None, "cost": None, "tokens": None, "seconds": 0.0}
        with lock:
            if STOP.is_set():
                return  # cut off partway, so it says nothing
            runs.append({"task": task["name"], "arm": arm, **run})
            mark = {True: "pass", False: "fail", None: "error"}[run["passed"]]
            print(f"  [{len(runs)}/{count}] {task['name']}, {arm} skill: {mark} ({run['seconds']:.1f}s)", flush=True)
            if len(runs) >= 2 and all(r["passed"] is None for r in runs[-2:]):
                halt.set()  # two errors in a row: stop spending

    # Closing the terminal or killing the tool ends the same way as Ctrl-C: stop every run, save what finished.
    if threading.current_thread() is threading.main_thread():
        for name in ("SIGTERM", "SIGHUP"):
            if hasattr(signal, name):
                signal.signal(getattr(signal, name), signal.default_int_handler)
    with ThreadPoolExecutor(args.jobs) as pool:
        try:
            for f in [pool.submit(work, j) for j in jobs]:
                f.result()
        except BaseException as e:
            STOP.set()
            for proc in list(LIVE):
                kill_group(proc)
            if not isinstance(e, KeyboardInterrupt):
                raise
    if not runs:
        raise Problem("Stopped before any run finished.")
    order = {t["name"]: i for i, t in enumerate(tasks)}
    runs.sort(key=lambda r: (order[r["task"]], r["arm"]))
    home = Path(args.tasks).resolve().parent
    skill = {**skill, "path": os.path.relpath(skill["path"], home)}  # no home folder in a file people may share
    models = sorted({r["model"] for r in runs if r["model"]})
    record = {"earnskeep": VERSION, "date": datetime.now().astimezone().isoformat(),
              "skill": skill, "tasks_file": Path(args.tasks).name, "tasks_hash": tasks_hash,
              "model_asked": args.model, "model": ", ".join(models) or "unknown", "claude_version": version,
              "planned": count, "result": judge(runs, list(order), args.runs), "runs": runs}
    if len(models) > 1:
        record["result"] |= {"verdict": "can't tell", "reason": "The model changed partway through."}
        record["result"].pop("chance", None)
    folder = home / ".earnskeep"
    folder.mkdir(exist_ok=True)
    out = folder / f"{skill['name']}-{datetime.now():%Y%m%d-%H%M%S-%f}.json"
    out.write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
    if STOP.is_set():
        raise Problem(f"Stopped early. The {len(runs)} finished runs are saved in .earnskeep/{out.name}")
    show(record)
    print(f"\n  Every reply is saved in .earnskeep/{out.name}")


def cmd_status(args, runner=None) -> None:
    folder = Path(args.tasks).resolve().parent / ".earnskeep"
    latest: dict[tuple, dict] = {}
    for file in folder.glob("*.json"):
        try:
            rec = json.loads(file.read_text(encoding="utf-8"))
            key = (rec["skill"]["path"], rec["model_asked"], rec["tasks_file"])
            rec["result"]["verdict"], rec["claude_version"], rec["tasks_hash"], rec["model"], rec["skill"]["hash"]
            if key not in latest or datetime.fromisoformat(rec["date"]) >= datetime.fromisoformat(latest[key]["date"]):
                latest[key] = rec
        except (ValueError, KeyError, TypeError):
            print(f"Skipped {file.name}: not a readable result.")
    if not latest:
        raise Problem("No results here yet. Run `earnskeep run` first.")
    runner = runner or Claude()
    version = runner.version()
    now_model: dict[str, str | None] = {}
    if args.check_model:
        asked = sorted({k[1] for k in latest})
        print(f"This asks Claude for one word per model: {len(asked)} small run{'s' * (len(asked) != 1)}.")
        confirm(len(asked), args.confirm)
        for m in asked:
            with tempfile.TemporaryDirectory(prefix="earnskeep-") as tmp:
                now_model[m] = runner("Reply with: ok", Path(tmp), m, [], 60, 0.05)["model"]
    for rec in sorted(latest.values(), key=lambda r: (r["skill"]["name"], r["model_asked"], r["tasks_file"])):
        due = []
        try:
            if load_skill(str(folder.parent / rec["skill"]["path"]))["hash"] != rec["skill"]["hash"]:
                due.append("the skill changed")
        except Problem:
            due.append("the skill is gone from where it was tested")
        try:
            if load_tasks(str(folder.parent / rec["tasks_file"]))[1] != rec["tasks_hash"]:
                due.append("your tasks changed")
        except Problem:
            due.append("your tasks file is missing or broken")
        if version != rec["claude_version"]:
            due.append(f"Claude Code went from {rec['claude_version']} to {version}")
        if args.check_model:
            current = now_model[rec["model_asked"]]
            if current is None:
                due.append("couldn't check the model")
            elif current != rec["model"]:
                due.append(f"{rec['model_asked']} is now {current}, not {rec['model']}")
        state = paint("RE-TEST", "1;33") if due else paint("current", "32")
        print(f"{state}  {rec['skill']['name']}: {rec['result']['verdict']} on {rec['model']}, tested {rec['date'][:10]}"
              + (f" with {rec['tasks_file']}" if rec["tasks_file"] != "earnskeep.toml" else ""))
        for reason in due:
            print(f"         {reason}")
    if not args.check_model:
        print("Names like \"sonnet\" can move to a newer model. --check-model finds out with one tiny run each.")


def positive(kind):
    def parse(text: str):
        value = kind(text)
        if not 0 < value < float("inf"):
            raise ValueError
        return value
    parse.__name__ = "positive number"
    return parse


def main(argv: list[str] | None = None, runner=None) -> int:
    parser = argparse.ArgumentParser(prog="earnskeep", description=__doc__.split(": ", 1)[1])
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--tasks", default="earnskeep.toml", help="your tasks file (default: earnskeep.toml)")
    sub.add_parser("init", parents=[shared], help="write a starter tasks file").set_defaults(go=cmd_init)
    run = sub.add_parser("run", parents=[shared], help="test one skill on your tasks")
    run.add_argument("skill", help="path to the skill's folder")
    run.add_argument("--model", required=True, help="the model you really use, like sonnet or a full model ID")
    run.add_argument("--runs", type=positive(int), default=4, help="runs per task on each side (default: 4)")
    run.add_argument("--plan", action="store_true", help="show the number of runs and stop")
    run.add_argument("--confirm", type=int, metavar="N", help="skip the question; N must equal the number of runs")
    run.add_argument("--max-runs", type=positive(int), default=48, help="refuse bigger plans (default: 48)")
    run.add_argument("--budget", type=positive(float), default=0.5, help="dollar limit for each run (default: 0.50)")
    run.add_argument("--timeout", type=positive(float), default=300, help="seconds before a run counts as failed (default: 300)")
    run.add_argument("--jobs", type=positive(int), default=3, help="runs at the same time (default: 3)")
    run.set_defaults(go=cmd_run)
    status = sub.add_parser("status", parents=[shared], help="show which results are out of date")
    status.add_argument("--check-model", action="store_true", help="also check whether the model name now means a newer model")
    status.add_argument("--confirm", type=int, metavar="N", help="skip the --check-model question")
    status.set_defaults(go=cmd_status)
    args = parser.parse_args(argv)
    try:
        args.go(args, runner)
    except Problem as e:
        print(e, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
