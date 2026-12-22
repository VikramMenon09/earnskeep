import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/earnskeep/scripts"))
import earnskeep as ek

TASKS = '''
[[task]]
name = "one"
prompt = "task one"
expect = [{ reply_contains = "RIGHT" }]
[[task]]
name = "two"
prompt = "task two"
expect = [{ reply_contains = "right" }]
'''


class FakeRunner:
    """Answers from a function(prompt, has_skill, nth_call) instead of calling Claude."""

    def __init__(self, answer, model="model-1", version="1.0.0"):
        self.answer, self.model, self._version, self.calls = answer, model, version, []

    def version(self):
        return self._version

    def __call__(self, prompt, cwd, model, tools, timeout, budget):
        skills = cwd / ".claude/skills"
        has = skills.is_dir()
        self.calls.append((prompt, has, sorted(p.name for p in cwd.iterdir())))
        run = {"status": "done", "reply": "", "error": "", "model": self.model, "cost": 0.01, "tokens": 100,
               "seconds": 1.0, "opened": [p.name for p in skills.iterdir()] if has else []}
        got = self.answer(prompt, has, len(self.calls))
        return run | (got if isinstance(got, dict) else {"reply": got})


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()
        old = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, old)
        self.skill = self.dir / "my-skill"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_text("---\nname: my-skill\ndescription: d\n---\nhi")
        Path("earnskeep.toml").write_text(TASKS)

    def cli(self, *argv, runner=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ek.main([str(a) for a in argv], runner)
        return code, out.getvalue() + err.getvalue()

    def go(self, answer, runs=4, tasks=2, **kw):
        runner = answer if isinstance(answer, FakeRunner) else FakeRunner(answer, **kw)
        code, text = self.cli("run", self.skill, "--model", "sonnet", "--runs", runs, "--jobs", 1,
                              "--confirm", tasks * runs * 2, runner=runner)
        files = sorted((self.dir / ".earnskeep").glob("*.json"))
        return code, text, json.loads(files[-1].read_text()) if files else None


class Verdicts(Base):
    def test_helps(self):
        code, text, rec = self.go(lambda p, has, n: "right" if has else "wrong")
        self.assertEqual((code, rec["result"]["verdict"]), (0, "helps"))
        self.assertIn("HELPS", text)
        self.assertEqual((rec["result"]["with"], rec["result"]["without"]), ([8, 8], [0, 8]))
        self.assertIn("opened the skill in 8 of 8", text)

    def test_hurts(self):
        _, text, rec = self.go(lambda p, has, n: "wrong" if has else "right")
        self.assertEqual(rec["result"]["verdict"], "hurts")
        self.assertIn("HURTS", text)

    def test_no_difference_is_cant_tell(self):
        for reply, reason in (("right", "passed without the skill too"), ("wrong", "No run passed either way")):
            _, text, rec = self.go(lambda p, has, n: reply)
            self.assertEqual(rec["result"]["verdict"], "can't tell")
            self.assertIn(reason, text)

    def test_perfect_score_on_a_small_sample_is_still_cant_tell(self):
        Path("earnskeep.toml").write_text(TASKS.split("[[task]]\nname = \"two\"")[0])
        _, text, rec = self.go(lambda p, has, n: "right" if has else "wrong", runs=3, tasks=1)
        self.assertEqual(rec["result"]["verdict"], "can't tell")
        self.assertIn("Too small", text)
        self.assertIn("--runs 4", text)

    def test_small_gap_is_cant_tell(self):
        runs = [{"task": t, "arm": arm, "passed": i < good} for t in "ab"
                for arm, good in (("with", 3), ("without", 2)) for i in range(4)]
        res = ek.judge(runs, ["a", "b"], 4)
        self.assertEqual((res["verdict"], res["with"], res["without"]), ("can't tell", [6, 8], [4, 8]))
        self.assertIn("easily be luck", res["reason"])

    def test_never_opened_is_said_out_loud(self):
        _, text, _ = self.go(lambda p, has, n: {"reply": "wrong", "opened": []})
        self.assertIn("It never opened it", text)

    def test_model_changing_midway_is_cant_tell(self):
        _, _, rec = self.go(lambda p, has, n: {"reply": "right" if has else "wrong", "model": f"m{n % 2}"})
        self.assertEqual(rec["result"]["verdict"], "can't tell")
        self.assertNotIn("chance", rec["result"])


class Statistics(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(ek.chances([(4, 4, 0, 4)])[0], 1 / 70)
        self.assertAlmostEqual(ek.chances([(3, 3, 0, 3)] * 2)[0], 1 / 400)
        self.assertAlmostEqual(ek.chances([(0, 4, 4, 4)])[1], 1 / 70)
        self.assertEqual(ek.chances([(4, 4, 4, 4)]), (1.0, 1.0))
        # Fisher's classic tea-tasting table: 3 of 4 right gives 17/70.
        self.assertAlmostEqual(ek.chances([(3, 4, 1, 4)])[0], 17 / 70)

    def test_false_alarm_rate_stays_under_five_percent(self):
        """Exact: a useless skill, two tasks, four runs a side, at several pass rates."""
        from itertools import product
        from math import comb
        for rate in (0.1, 0.5, 0.9):
            pmf = [comb(4, k) * rate**k * (1 - rate)**(4 - k) for k in range(5)]
            wrong = sum(pmf[a] * pmf[b] * pmf[c] * pmf[d] for a, b, c, d in product(range(5), repeat=4)
                        if min(ek.chances([(a, 4, b, 4), (c, 4, d, 4)])) <= ek.ALPHA)
            self.assertLessEqual(wrong, 0.05)

    def test_hard_and_easy_tasks_are_compared_within_themselves(self):
        # Unequal runs per side after an error must not create a fake gap.
        self.assertEqual(min(ek.chances([(4, 4, 3, 3), (0, 3, 0, 4)])), 1.0)


class Failures(Base):
    def test_crashes_stop_early_and_never_count_as_failures(self):
        runner = FakeRunner(lambda p, has, n: {"status": "error", "error": "not logged in"})
        _, text, rec = self.go(runner)
        self.assertEqual(len(runner.calls), 2)
        self.assertEqual(rec["result"]["verdict"], "can't tell")
        self.assertIn("16 of 16 runs didn't complete", text)
        self.assertIn("not logged in", text)

    def test_one_crash_is_left_out(self):
        _, _, rec = self.go(lambda p, has, n: {"status": "error", "error": "x"} if n == 3 else "right" if has else "no")
        self.assertEqual((rec["result"]["verdict"], rec["result"]["lost"]), ("helps", 1))

    def test_timeout_counts_as_a_failed_run(self):
        _, text, rec = self.go(lambda p, has, n: {"status": "timeout"} if has else "right")
        self.assertEqual(rec["result"]["verdict"], "hurts")
        self.assertIn("timed out", text)


    def test_errors_on_one_side_cannot_create_a_verdict(self):
        """Left out, these errors would give 1/8 against 5/5 and a false 'helps'."""
        runs = [{"task": t, "arm": arm, "passed": v} for t, arm, vs in (
            ("a", "with", [True] * 4), ("a", "without", [True, False, False, False]),
            ("b", "with", [True, None, None, None]), ("b", "without", [False] * 4)) for v in vs]
        self.assertLessEqual(ek.chances([(4, 4, 1, 4), (1, 1, 0, 4)])[0], ek.ALPHA)
        res = ek.judge(runs, ["a", "b"], 4)
        self.assertEqual(res["verdict"], "can't tell")
        self.assertIn("could have changed the answer", res["reason"])

    def test_a_broken_run_keeps_the_finished_ones(self):
        def answer(p, has, n):
            if n == 3:
                raise OSError("disk full")
            return "right" if has else "wrong"
        _, text, rec = self.go(answer)
        self.assertEqual((len(rec["runs"]), rec["result"]["lost"]), (16, 1))
        self.assertIn("OSError: disk full", text)


class Isolation(Base):
    def test_only_the_with_side_sees_the_skill(self):
        (self.dir / "fix").mkdir()
        (self.dir / "fix/data.txt").write_text("x")
        Path("earnskeep.toml").write_text(TASKS.replace('prompt = "task one"', 'prompt = "task one"\nfiles = "fix"'))
        runner = FakeRunner(lambda p, has, n: "right")
        self.go(runner)
        self.assertEqual(sum(c[1] for c in runner.calls), 8)
        self.assertIn(("task one", False, ["data.txt"]), runner.calls)
        self.assertIn(("task one", True, [".claude", "data.txt"]), runner.calls)
        self.assertIn(("task two", False, []), runner.calls)

    def test_checks_cannot_pass_on_the_skills_own_files(self):
        Path("earnskeep.toml").write_text(
            '[[task]]\nname="t"\nprompt="p"\nexpect=[{file_exists=".claude/skills/my-skill/SKILL.md"}]')
        _, _, rec = self.go(lambda p, has, n: "", tasks=1)
        self.assertEqual(rec["result"]["with"], [0, 4])

    def test_fixture_already_holding_the_skill_is_refused(self):
        (self.dir / "fix/.claude/skills/my-skill").mkdir(parents=True)
        Path("earnskeep.toml").write_text('[[task]]\nname="t"\nprompt="p"\nfiles="fix"\nexpect=[{command="true"}]')
        code, text, _ = self.go(lambda p, has, n: "", tasks=1)
        self.assertEqual(code, 1)
        self.assertIn("already contain this skill", text)

    def test_skill_linking_outside_itself_is_refused(self):
        (self.skill / "leak").symlink_to(self.dir / "earnskeep.toml")
        code, text = self.cli("run", self.skill, "--model", "m", "--plan")
        self.assertEqual(code, 1)
        self.assertIn("links outside", text)

    def test_task_files_cannot_reach_outside_or_bring_settings(self):
        (self.dir / "fix/.claude").mkdir(parents=True)
        (self.dir / "fix/.claude/settings.json").write_text('{"permissions":{"allow":["Bash"]}}')
        task = '[[task]]\nname="t"\nprompt="p"\nfiles="%s"\nexpect=[{command="test ! -e .claude/settings.json"}]'
        Path("earnskeep.toml").write_text(task % "fix")
        _, text, rec = self.go(lambda p, has, n: "", tasks=1)
        self.assertEqual(rec["result"]["without"], [4, 4])
        self.assertIn("Some checks run commands as you", text)
        (self.dir / "fix/leak").symlink_to("/etc/hosts")
        self.assertIn("links outside", self.cli("run", self.skill, "--model", "m", "--plan")[1])
        Path("earnskeep.toml").write_text(task % "/etc")
        self.assertIn("same folder", self.cli("run", self.skill, "--model", "m", "--plan")[1])

    def test_claude_never_sees_the_answers(self):
        Path("earnskeep.toml").write_text('[[task]]\nname="t"\nprompt="p"\nfiles="."\nexpect=[{command="true"}]')
        self.assertIn("would see the answers", self.cli("run", self.skill, "--model", "m", "--plan")[1])
        (self.skill / "t.toml").write_text(TASKS)
        text = self.cli("run", self.skill, "--model", "m", "--plan", "--tasks", self.skill / "t.toml")[1]
        self.assertIn("would see the answers", text)

    def test_broken_links_are_caught_before_spending(self):
        (self.skill / "gone").symlink_to(self.skill / "nothing")
        self.assertIn("broken link", self.cli("run", self.skill, "--model", "m", "--plan")[1])

    def test_every_extra_tool_is_announced(self):
        Path("earnskeep.toml").write_text(TASKS + 'tools = ["Monitor"]')
        self.assertIn("Extra tools on, with no further questions asked: Monitor",
                      self.cli("run", self.skill, "--model", "m", "--plan")[1])


class Checks(Base):
    def test_each_check(self):
        (self.dir / "out.txt").write_text("Total: 5")
        for check, ok in (({"reply_contains": "HELLO"}, True), ({"reply_lacks": "hello"}, False),
                          ({"reply_matches": r"^Hello \w+$"}, True), ({"file_exists": "out.txt"}, True),
                          ({"file_exists": "../" + self.dir.name + "/nope"}, False), ({"file_exists": "/etc/hosts"}, False),
                          ({"file_contains": ["out.txt", "total"]}, True), ({"file_contains": ["no.txt", "a"]}, False),
                          ({"command": "grep -q 5 out.txt"}, True), ({"command": "exit 3"}, False)):
            self.assertEqual(ek.failed_check(check, "Hello there", self.dir) is None, ok, check)

    def test_bad_task_files_get_a_clear_message(self):
        good = '[[task]]\nname="t"\nprompt="p"\nexpect=[{command="true"}]\n'
        for text, said in (("nope[", "valid TOML"), ("", "no [[task]]"), (good + good, "Two tasks"),
                           (good.replace('prompt="p"', ""), "`prompt`"), (good.replace("command", "cmd"), "each check"),
                           (good + 'extra=1', "unknown setting"), (good + 'files="gone"', "not found"),
                           (good + 'tools=["Bash,--x"]', "tool names"),
                           (good.replace('command="true"', 'reply_matches="("'), "regular expression")):
            Path("earnskeep.toml").write_text(text)
            code, out = self.cli("run", self.skill, "--model", "m", "--plan")
            self.assertEqual(code, 1, text)
            self.assertIn(said, out)


class Consent(Base):
    def test_nothing_runs_without_a_matching_yes(self):
        runner = FakeRunner(lambda p, has, n: "right")
        base = ("run", self.skill, "--model", "sonnet")
        for extra, said in ((["--plan"], "= 16 Claude runs"), ([], "add --confirm 16"), (["--confirm", 4], "doesn't match"),
                            (["--runs", 13, "--confirm", 52], "48-run cap")):
            with mock.patch("sys.stdin", io.StringIO("")):
                _, text = self.cli(*base, *extra, runner=runner)
            self.assertIn(said, text)
        self.assertEqual(runner.calls, [])

    def test_init_never_overwrites(self):
        code, text = self.cli("init")
        self.assertEqual((code, Path("earnskeep.toml").read_text()), (1, TASKS))
        Path("earnskeep.toml").unlink()
        self.assertEqual(self.cli("init")[0], 0)
        ek.load_tasks("earnskeep.toml")


class Status(Base):
    def setUp(self):
        super().setUp()
        self.go(lambda p, has, n: "right" if has else "wrong")

    def status(self, *extra, **kw):
        return self.cli("status", *extra, runner=FakeRunner(lambda p, has, n: "ok", **kw))[1]

    def test_results_hold_no_absolute_paths(self):
        for file in (self.dir / ".earnskeep").glob("*.json"):
            self.assertNotIn(str(self.dir), file.read_text())

    def test_current(self):
        self.assertIn("current  my-skill: helps on model-1", self.status())

    def test_each_change_asks_for_a_retest(self):
        self.assertIn("Claude Code went from 1.0.0 to 2.0.0", self.status(version="2.0.0"))
        text = self.status("--check-model", "--confirm", 1, model="model-2")
        self.assertIn("RE-TEST", text)
        self.assertIn("sonnet is now model-2, not model-1", text)
        (self.skill / "extra.md").write_text("new")
        self.assertIn("the skill changed", self.status())
        Path("earnskeep.toml").write_text(TASKS + "\n")
        self.assertNotIn("your tasks changed", self.status())  # blank lines don't matter
        Path("earnskeep.toml").write_text(TASKS.replace("task two", "task 2"))
        self.assertIn("your tasks changed", self.status())
        (self.skill / "SKILL.md").unlink()
        self.assertIn("the skill is gone", self.status())

    def test_each_tasks_file_keeps_its_own_line(self):
        Path("b.toml").write_text(TASKS)
        self.cli("run", self.skill, "--model", "sonnet", "--tasks", "b.toml", "--confirm", 16,
                 runner=FakeRunner(lambda p, has, n: "right"))
        Path("earnskeep.toml").write_text(TASKS.replace("task two", "task 2"))
        text = self.status()
        self.assertIn("RE-TEST  my-skill: helps", text)
        self.assertIn("current  my-skill: can't tell on model-1, tested", text)
        self.assertIn("with b.toml", text)

    def test_newest_result_wins_and_broken_files_are_skipped(self):
        self.go(lambda p, has, n: "right")
        (self.dir / ".earnskeep/broken.json").write_text("{}")
        text = self.status()
        self.assertIn("my-skill: can't tell", text)
        self.assertNotIn("helps", text)
        self.assertIn("Skipped broken.json", text)


@unittest.skipIf(os.name == "nt", "uses a shell script as a stand-in for claude")
class RealProcess(Base):
    """The real subprocess code, pointed at a pretend `claude`."""

    def fake(self, body):
        bin_dir = self.dir / "bin"
        bin_dir.mkdir(exist_ok=True)
        exe = bin_dir / "claude"
        exe.write_text(f"#!{sys.executable}\nimport sys, json, os, time, subprocess\n{body}")
        exe.chmod(0o755)
        patch = mock.patch.dict(os.environ, {"PATH": f"{bin_dir}:{os.environ['PATH']}"})
        patch.start()
        self.addCleanup(patch.stop)
        return ek.Claude()

    def call(self, claude, tools=(), timeout=20):
        return claude("--not-a-flag", self.dir, "sonnet", list(tools), timeout, 0.5)

    def test_reads_a_good_run(self):
        run = self.call(self.fake('''
assert sys.stdin.read() == "--not-a-flag" and "--not-a-flag" not in sys.argv
print("noise")
print(json.dumps({"type": "system", "subtype": "init", "model": "real-model"}))
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "s"}}]}}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "hey", "total_cost_usd": 0.1,
                  "usage": {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3}}))'''))
        self.assertEqual((run["status"], run["reply"], run["model"], run["tokens"], run["opened"]),
                         ("done", "hey", "real-model", 6, ["s"]))

    def test_crash_keeps_the_error(self):
        run = self.call(self.fake('sys.stderr.write("boom"); sys.exit(3)'))
        self.assertEqual((run["status"], run["error"]), ("error", "boom"))

    def test_budget_limit_is_a_failed_run_not_a_crash(self):
        run = self.call(self.fake('print(json.dumps({"type":"result","subtype":"error_max_budget_usd","is_error":True}))'))
        self.assertEqual(run["status"], "limit")

    def test_timeout_kills_children_too(self):
        claude = self.fake('subprocess.Popen(["sh","-c","sleep 2; touch late"]); time.sleep(30)')
        start = time.monotonic()
        self.assertEqual(self.call(claude, timeout=0.7)["status"], "timeout")
        self.assertLess(time.monotonic() - start, 1.9)
        time.sleep(2)
        self.assertFalse((self.dir / "late").exists())

    def stop_midway(self, sig, body, expect):
        """Start the real tool, wait for work to begin, send a signal, and see what is left."""
        for old in self.dir.glob("pid-*"):  # else the wait below ends before this round starts
            old.unlink()
        self.fake(body)
        Path("earnskeep.toml").write_text(f'[[task]]\nname="t"\nprompt="p"\nexpect=[{expect}]')
        tool = subprocess.Popen([sys.executable, ek.__file__, "run", str(self.skill), "--model", "m", "--confirm", "8"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
                                # a shell's background jobs ignore Ctrl-C, and children inherit that
                                preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        end = time.monotonic() + 15
        while not list(self.dir.glob("pid-*")) and time.monotonic() < end:
            time.sleep(.05)
        time.sleep(.3)
        tool.send_signal(sig)
        text = tool.communicate(timeout=10)[0]
        time.sleep(.2)
        for f in self.dir.glob("pid-*"):
            with self.assertRaises(ProcessLookupError, msg="a child outlived the tool"):
                os.kill(int(f.name[4:]), 0)
        return tool.returncode, text

    def test_any_way_of_stopping_ends_every_child(self):
        slow = f"""
if "--version" in sys.argv: print("1.0"); sys.exit()
open("{self.dir}/pid-%d" % os.getpid(), "w"); time.sleep(60)"""
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            with self.subTest(sig=sig):
                code, text = self.stop_midway(sig, slow, '{command="true"}')
                self.assertEqual(code, 1)
                self.assertIn("Stopped before any run finished", text)

    def test_stopping_during_a_slow_check(self):
        quick = 'print("1.0" if "--version" in sys.argv else json.dumps({"type":"result","is_error":False,"result":"x"}))'
        (self.dir / "check.sh").write_text(f'touch "{self.dir}/pid-$$"; sleep 60')
        self.stop_midway(signal.SIGINT, quick, f"{{command='sh \"{self.dir}/check.sh\"'}}")

    def test_shell_features_stay_off_unless_bash_is_asked_for(self):
        echo = 'print(json.dumps({"type":"result","subtype":"success","is_error":False,"result":json.dumps(sys.argv)}))'
        claude = self.fake(echo)
        args = json.loads(self.call(claude)["reply"])
        self.assertNotIn("Bash", args[args.index("--tools") + 1])
        self.assertIn("disableSkillShellExecution", args[args.index("--settings") + 1])
        self.assertEqual(args[args.index("--allowedTools") + 1], "Skill")
        args = json.loads(self.call(claude, ["Bash"])["reply"])
        self.assertIn("Bash", args[args.index("--tools") + 1])


if __name__ == "__main__":
    unittest.main()
