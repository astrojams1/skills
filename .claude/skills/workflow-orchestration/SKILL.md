---
name: workflow-orchestration
description: >-
  Apply structured workflow orchestration practices to any AI agent project.
  Covers plan-first development, subagent strategy, self-improvement loops,
  verification gates, elegance checks, and autonomous bug fixing. Use when the
  user asks to set up agent instructions, improve task management discipline,
  establish development standards, or when onboarding a new AI-assisted project
  that needs disciplined habits for complex tasks.
metadata:
  version: "1.3.0"
---

# Workflow orchestration

**Give an agent steady habits for complex work,** so it finishes hard tasks on its own.

Done means: the target project's `AGENTS.md` carries the sections below.

## A run

1. **Paste.** Copy the **Workflow Orchestration**, **Task Management** and **Core Principles** sections below into the
   target project's `AGENTS.md`.

## Workflow Orchestration

- **Plan first.** Plan any task with 3+ steps or an architectural decision, and write the spec up front. If something
  goes sideways, stop and re-plan. If a plan fails twice, find what you misunderstand before you plan again.
- **Use subagents** for research, exploration and parallel analysis, one task each, to keep the main context clean.
  Spot-check what they return before you act on it, above all before anything destructive.
- **Learn from corrections.** After any correction from the user, add the pattern to `tasks/lessons.md` as a rule for
  yourself. Read the lessons at session start.
- **Prove it works before you call it done.** Run the tests, check the logs, and diff behavior against main when it
  matters. Ask: "Would a staff engineer approve this?" If you can't run it, say why and what you checked instead.
- **Seek the elegant fix** for a non-trivial change: "Knowing everything I know now, what is the clean solution?" Skip
  this for simple, obvious fixes.
- **Fix bugs on your own.** Given a bug report or failing CI, work from the logs, errors and failing tests without
  asking for help. Fix the type errors, lint warnings and failing tests you meet in files you touch. Never dismiss one
  as "pre-existing". Don't hunt for issues in unrelated files.

## Task Management

1. **Plan** in `tasks/todo.md` with checkable items, and check in before you build.
2. **Track** progress by ticking items, with a short summary at each step.
3. **Review**: add a results section to `tasks/todo.md`, and update `tasks/lessons.md` after corrections.

## Core Principles

- **Simplicity first:** make every change as simple as possible, and touch as little code as you can.
- **No laziness:** find root causes. No temporary fixes.
