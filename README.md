# Earnskeep

Test whether a Claude Code skill helps. Earnskeep runs your own tasks with the skill and without it, counts how often each side passes, and reports **helps**, **hurts** or **can't tell**.

It is for people who *use* skills. You bring the jobs you already do, and it shows which skills make a difference to them.

[Website and 41-second video](https://vikrammenon09.github.io/earnskeep/)

```
orbit-refunds · claude-haiku-5-5 · Claude Code 2.1.346

  TASK              WITHOUT  WITH
  refund window     0/3      3/3
  broken lamp code  0/3      3/3
  all               0/6      6/6

  HELPS
  If the skill did nothing, you'd see a gap this big 0.25% of the time.
  Claude opened the skill in 6 of 6 runs.
```

That is a real run from [`examples/demo`](examples/demo). It's a small sample: three runs per task on each side.

## Setup

### Requirements

- Claude Code, signed in. Test runs use your own login and limits.
- Python 3.11 or newer. There are no other Python dependencies.
- macOS. Linux should work but hasn't been tested. Windows hasn't been tested either.
- Node.js for the `npx` install, or [uv](https://docs.astral.sh/uv/) for the command install.

### Install

**As a skill.** Run this in your project, then ask Claude, "Is this skill worth keeping?"

```bash
npx skills add VikramMenon09/earnskeep
```

**As a command.** This adds `earnskeep` to your terminal. The first test below uses it.

```bash
uv tool install git+https://github.com/VikramMenon09/earnskeep
```

### First test

1. Run `earnskeep init` in your project. It writes a starter `earnskeep.toml`.
2. Describe two to four jobs you really do, and what counts as done:

   ```toml
   [[task]]
   name = "broken lamp code"
   prompt = """An Orbit Lamps order arrived broken. \
   Which refund code do I enter? \
   Reply in one sentence."""
   expect = [{ reply_contains = "ORB-7K" }]
   ```

3. Run it:

   ```bash
   earnskeep run path/to/skill --model sonnet
   ```

It shows how many Claude runs it needs and the most they can cost, then waits for a yes. The default is four runs per task on each side and a limit of $0.50 per run. Add `--plan` to see the numbers and stop there.

### Uninstall

```bash
npx skills remove earnskeep
```

```bash
uv tool uninstall earnskeep
```

Your project keeps `earnskeep.toml` and the `.earnskeep` results folder. The `npx` route also leaves `skills-lock.json`, which other skills may use. Delete what you don't need.

## Checks

A run passes only if every check passes.

| Check | Passes when |
|---|---|
| `{ reply_contains = "47" }` | the reply includes the text (upper or lower case) |
| `{ reply_lacks = "sorry" }` | the reply doesn't include it |
| `{ reply_matches = "\\bv\\d+" }` | the reply matches a regular expression |
| `{ file_exists = "report.md" }` | Claude made the file |
| `{ file_contains = ["report.md", "Total"] }` | the file includes the text |
| `{ command = "npm test" }` | the command exits with 0 |

A task can also have `files = "fixtures/my-project"`, which is copied into each clean workspace, and `tools = ["Bash"]` for extra Claude Code tools. Without that, Claude can read, search and edit files in the workspace and use skills.

## When to test again

```bash
earnskeep status
```

This lists results that are out of date because the skill, your tasks or Claude Code changed. A name like `sonnet` can also move to a newer model. `earnskeep status --check-model` finds out with one tiny run per model name, and asks first.

## How it decides

- Every run gets a new, empty workspace. Your own skills, settings, `CLAUDE.md` and MCP servers are left out on both sides, so the skill is the only difference you add. Your organization's managed settings still apply.
- Runs alternate between with and without, so a slow patch doesn't hit one side only.
- The two sides are compared within each task using an exact test (a stratified form of Fisher's). A verdict needs a gap that luck would produce at most 2.5% of the time in that direction. Anything weaker is "can't tell".
- It warns you beforehand if even a perfect score couldn't reach a verdict. One task run three times each way is too small. Four times is enough.
- A timeout counts as a failed run. A crash or login error counts for neither side, and a verdict has to hold even if every lost run had gone the other way.
- Two errors in a row stop the test, so a broken setup doesn't use up your limits.

Replies are saved in `.earnskeep/` next to your tasks file, up to 4,000 characters each. Read a few before you trust a verdict. That folder holds your prompts' answers, so think before you commit it.

## The demo

24 real runs on `claude-haiku-5-5`, December 21, 2026. Orbit Lamps is a made-up shop, so Claude couldn't already know its rules.

| Skill | Without | With | Verdict |
|---|---|---|---|
| `orbit-refunds`: the shop's refund rules | 0/6 | 6/6 | helps |
| `quality-mindset`: "be accurate, aim for excellence" | 0/6 | 0/6 | can't tell |

This shows the tool working on an easy case. It says nothing about skills in general.

## Limits

- **It is not a safety check.** Only test skills you already trust. Without `tools = ["Bash"]`, Claude can't run commands and the skill's own hooks and shell lines are turned off, but this is not a sealed sandbox. `command` checks run as you, on files Claude just wrote.
- A verdict covers those tasks on that model. It doesn't carry over to other work.
- Claude Code only. Codex isn't supported yet.
- Cost figures are Claude Code's own list-price estimates.
- Tested on macOS only.

## Other tools

These also compare with and without a skill (checked in December 2026):

- [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals) is built into Claude Code, for people *writing* plugins and skills. It has AI graders, checks on which tools were used, mock servers and an HTML report. If you're the author, start there.
- [agent-skill-eval](https://pypi.org/project/agent-skill-eval/) covers Claude Code, Codex and OpenCode, and can isolate runs in Docker.
- [skill-ab-eval](https://github.com/cskwork/skill-ab-eval) compares several command-line agents, graded by an AI judge.
- [NVIDIA SkillEvaluator](https://docs.nvidia.com/skills/skillevaluator/) adds quality and security checks.

Earnskeep is smaller. It focuses on one question for the person using a skill, refuses to guess from small samples, and tells you when an answer is out of date.

## Development

```bash
python3 -m unittest discover -s tests
```

The tests use a pretend Claude, so they cost nothing.

## License

MIT. Earnskeep is an independent project, not made by Anthropic.
