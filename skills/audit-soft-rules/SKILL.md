---
name: audit-soft-rules
description: "Audit agent-facing prose such as CLAUDE.md, AGENTS.md, skills, cursor rules, and spec docs; replace enforceable rules with code, types, lints, and tests; then keep only the prose that wins a blinded ablation. Use for /audit-soft-rules."
disable-model-invocation: true
---

# Audit soft rules

Source: [pstack/skills/no-prose/SKILL.md](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/no-prose/SKILL.md)
in [cursor/plugins](https://github.com/cursor/plugins), copyright (c) 2026
Lauren Tan, used under the
[MIT License](https://github.com/cursor/plugins/blob/main/pstack/LICENSE).
Ablation setup adapted from
[coleam00/skills ablate-ai-layer](https://github.com/coleam00/skills/tree/main/.claude/skills/ablate-ai-layer).

A soft rule is an instruction in prose that the model may or may not follow. A hard rule is one that code, a type, a lint, or a test enforces. Audit the agent-facing prose in scope. Replace every rule a check can enforce with code, types, lints, or tests. Keep the remaining prose only if it proves its value in a blinded ablation.

Scope is the repository root unless the user names directories or files.

## 1. Inventory and classify

List every agent-facing prose file in scope: `CLAUDE.md`, `AGENTS.md`, `.claude/skills/**`, `.claude/agents/**`, `.cursor/rules/**`, `.cursor/skills/**`, and architecture or spec docs. Record each file's byte size and the total.

Mark each file as always-loaded or on-demand. Root `CLAUDE.md` and `AGENTS.md`, and anything they import, load on every session. Skills, subagents, and path-scoped rules load only when they fire, so they cost context only when used. Hooks and permission settings run as code and are out of scope.

Classify each claim, not each file, into one of three kinds:

- **Restates code or types.** Delete it.
- **Mechanically enforceable.** Convert it into a lint, compiler check, typed API, or test, then delete the prose.
- **Judgment call.** Keep it only if it is short.

## 2. Enforce first, then delete dead prose

1. Delete claims that restate code, types, package scripts, or rules an existing linter or compiler check already enforces.
2. Convert each remaining enforceable claim into a type, typed API, lint, or test. A lint's error message names the replacement. Make each new check fail on a real violation before you trust it. Then delete the replaced prose completely. Never leave the prose beside the check.
3. Keep operational, security, and policy rules until real enforcing code exists and passes. Never delete one on the strength of a sketch for code you did not read or edit.
4. Shrink always-loaded files to the short survivors that no check can catch. Move task-specific judgment calls into on-demand skills or path-scoped rules, not into the root file.

Stop here when no prose survives Step 2, or when the audit covers one short file whose only survivors are short operational or policy rules. Reply briefly with what changed. When the user asked only for an audit and you pruned several files, end with one line that points to Step 3 for the surviving prose.

## 3. Run a blinded ablation on the surviving prose

Before running anything, show the user the plan: the tasks, the number of runs, the model, a rough token cost, and the prune rule. Wait for approval. Nine runs per task is expensive.

1. **Pick the task with the user.** Use 1 or 2 real tasks from this repository, each with an objective rubric and automated probe tests. A good task adds something that has to be wired in, such as an endpoint, a migration, or a command, in code where house conventions apply. A typo fix or rename is a bad task: every condition will match, and the result will wrongly say the prose is worthless. Write the agreed task to a file and reuse it byte for byte.
2. **Pre-register the prune rule** before any run. For example: drop the larger text set unless its median beats the smaller set by at least 2 points with no probe regressions.
3. **Run 3 fresh replicates per condition.** Each run gets its own detached `git worktree` created from a clean commit in a temp directory outside the repository, so the agent cannot walk up and find a parent `CLAUDE.md`. The conditions differ only in the text under test:
   - **A.** Full current instructions and skills.
   - **B.** Domain-only instructions.
   - **C.** Minimal root instructions, with no skills and no extra docs.

   Start each run with `claude -p "$(cat task.md)"` from inside its worktree, so the run has no memory of this session. Delete the worktrees afterward. Never strip files from the user's working tree.
4. **Keep the runs blind.** No file, directory, or prompt the run sees may contain words like `eval`, `test`, `judge`, `experiment`, `rubric`, or `benchmark`. The task reads like a request a user would type. Don't ask the run to list which skills or files it used.
5. **Audit each run's transcript for leaks.** Claude Code writes transcripts to `~/.claude/projects/<encoded worktree path>/*.jsonl`. Read only the transcripts for these runs. From the `Read` tool calls, record which files the agent opened, as distinct from files that sat in the system prompt. Flag any run that read git history, another worktree, or another run's output.
6. **Grade blinded diffs and built artifacts only.** Strip branch names, commit SHAs, worktree paths, and agent notes, and give each output a neutral label. Run the probe tests first. Then have one separate judge model, from another vendor when one is available, score all outputs in one pass. For pairwise comparisons, run two passes with the order swapped and count flips as ties. Check whether winners are just longer.
7. **Read every output yourself** and compare it to the judge's verdict. A disagreement means the rubric is ambiguous or the judge is biased.

## 4. Report, prune by the rule, and encode failures

1. Report a scorecard for conditions A, B, and C: medians, the spread across replicates, probe pass rates, and byte sizes before and after.
2. List every doc and skill no run opened, every leak or blinding defect, and every case where extra text helped or hurt.
3. Keep "untested" separate from "no difference". A rule for a case the task never exercised, such as a release step or a security check, has no evidence either way. Keep it.
4. Delete every doc, rule, or skill that fails the pre-registered prune rule. Never argue for keeping prose that missed the bar.
5. Turn each failure that recurred across replicates into a test, type, or lint, not new prose.
