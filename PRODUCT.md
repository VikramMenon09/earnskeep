# Product

<!-- impeccable:product-schema 1 -->

*Written from the approved brief and the working tool. No interview took place, so audience and principles are inferred.*

## Platform

web

## Stack
Static HTML/CSS with a little plain JavaScript. No framework (set by the brief).

## Users
People who use Claude Code with skills other people wrote. They have several installed and can't say which ones do anything for them.

## Product Purpose
Runs a person's own tasks with and without one skill, in clean folders, and answers: helps, hurts or can't tell. Success is keeping the skills that work and dropping the rest.

## Positioning
Built for the person using a skill, not its author. It says "can't tell" when the sample is too small, warns before you spend anything on a test that couldn't settle it, and says when an old result needs a re-test.

## Operating Context
A command line, a small tasks file (`earnskeep.toml`), the user's own Claude Code login. Also installs as an agent skill.

## Capabilities and Constraints
- Claude Code only. Python 3.11+. Tested on macOS; Linux and Windows untested.
- Checks: words in the reply, a pattern, a file, text in a file, a command that must succeed.
- Shows the number of runs and the most they can cost, then waits for a yes.
- The verdict covers those tasks on that model, nothing wider. It is not a safety check.
- MIT license.

## Evidence on Hand
- One real demo, Dec 21 2026, claude-haiku-5-5, Claude Code 2.1.346, 24 runs, results in `examples/demo/.earnskeep/`. Fact skill: 0/6 without, 6/6 with, helps. Filler skill: 0/6 and 0/6, can't tell.
- The demo's shop, Orbit Lamps, is made up.
- No users, testimonials, stars or benchmarks. Don't invent any.

## Product Principles
1. Your tasks, not a benchmark.
2. "Can't tell" is a real answer.
3. No spending without a yes.
4. Show the replies behind every verdict.
