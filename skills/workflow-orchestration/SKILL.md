---
name: workflow-orchestration
description: >-
  Give any AI agent project steady working habits: completion criteria,
  when to delegate, lessons kept across sessions, and autonomous bug fixing.
  Use when the user asks to set up agent instructions, improve task
  discipline, establish development standards, or onboard a new
  AI-assisted project.
metadata:
  version: "1.4.0"
---

# Workflow orchestration

**Give an agent steady habits for complex work,** so it finishes hard tasks on its own.

Done means: the target project's `AGENTS.md` carries the sections below.

## A run

1. **Paste.** Copy the **Workflow Orchestration**, **Task Management** and **Core Principles** sections below into the
   target project's `AGENTS.md`.

## Workflow Orchestration

- **Know what done means before you build.** For a task with an architectural decision or several parts, write the
  spec or acceptance criteria first, in `tasks/todo.md` when the work spans sessions, so the next session can pick it
  up. When the evidence contradicts the plan, re-plan rather than push on.
- **Delegate when the work splits.** A subagent pays for itself on independent research paths or separable pieces
  with a clean handoff, and it keeps your main context clean. Do small or tightly coupled work yourself. Check what a
  subagent returns before you act on it, above all before anything destructive.
- **Learn from corrections.** After any correction from the user, add the pattern to `tasks/lessons.md` as a rule for
  yourself. Read the lessons at session start.
- **Prove it works before you call it done.** Run the tests, check the logs, and diff behavior against main when it
  matters. If you can't run it, say why and what you checked instead.
- **Prefer the clean fix** for a non-trivial change over a patch on a patch. A simple, obvious fix needs no redesign.
- **Fix bugs on your own.** Given a bug report or failing CI, work from the logs, errors and failing tests without
  asking for help. Fix the type errors, lint warnings and failing tests you meet in files you touch, including ones
  that were there before. Don't hunt for issues in unrelated files.

## Task Management

For work that spans sessions, keep `tasks/todo.md` as checkable items, tick them as they land, and add a results
section at the end. Update `tasks/lessons.md` after corrections.

## Core Principles

- **Simplicity first:** make every change as simple as possible, and touch as little code as you can.
- **Fix root causes,** not symptoms. A temporary fix comes back as the next bug.
