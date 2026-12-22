---
name: earnskeep
description: Tests whether an installed agent skill really helps, by running the user's own tasks with and without it. Use when the user asks if a skill is worth keeping, wants to compare a skill against no skill, or asks which skill tests are out of date after a model or Claude Code update.
---

# Earnskeep

Runs the user's own tasks in clean folders, with and without one skill, and says `helps`, `hurts` or `can't tell`.

The tool is `scripts/earnskeep.py` in this skill's folder. It needs Python 3.11+ and Claude Code. Run it from the user's project:

```
python3 <this skill's folder>/scripts/earnskeep.py --help
```

## Steps

1. **Get two to four real tasks from the user.** Ask what they use the skill for. Good tasks are ones Claude sometimes gets wrong without it. Don't make tasks up and present them as theirs.
2. **Write `earnskeep.toml`.** `init` writes a commented starter. Check results with plain facts: words the answer must include, a file that must exist, a command that must succeed. Write the checks before seeing any output.
3. **Show the plan:** `run <skill folder> --model <model they use> --plan`. It costs nothing.
4. **Tell the user the number of runs and the most it can cost, then wait for a yes.** The runs use their Claude account.
5. **After they agree:** the same command with `--confirm <number of runs>` in place of `--plan`.
6. **Report the verdict as printed.** Don't turn `can't tell` into a yes or a no. If Claude never opened the skill, say so.

`status` lists results that need a re-test because the skill, the tasks or Claude Code changed. `status --check-model` also checks the model, using one small run per model name, so ask first.

## Limits to pass on

- The verdict covers these tasks on this model, nothing wider.
- This is not a safety check. Test only skills the user already trusts, above all with `tools = ["Bash"]`, which lets runs execute commands as the user.
