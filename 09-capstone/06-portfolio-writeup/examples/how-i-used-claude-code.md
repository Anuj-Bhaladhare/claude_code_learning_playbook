## How I used Claude Code

<!-- Paste this section into your project's README.md. Replace every <...>.
     Keep it under one screen. Link to evidence: PRs, files, commits. -->

I built <product> in <N> days with Claude Code, working the way I'd work with a
capable junior engineer: I owned the spec, the checks and the review; Claude wrote
most of the code.

### What I delegated

- <e.g. implementing features from SPEC.md, test-first: PRs #4–#12>
- <e.g. writing tests for edge cases I listed>
- <e.g. a codebase-wide rename with /batch: PR #9>
- <e.g. weekly dependency updates through a scheduled task: PR #14>

### What I reviewed

- Every PR, before merging: <N> PRs, each with CI and a Claude review on GitHub.
- Every feature against `SPEC.md` with a read-only reviewer subagent (`.claude/agents/spec-reviewer.md`).
- Review findings: I accepted <N> and rejected <N>. Example: <PR #, finding, why>.

### What I enforced

| Rule | How it's enforced | Evidence |
| --- | --- | --- |
| Never edit migrations or `.env` by hand | `PreToolUse` hook + deny rules (`.claude/settings.json`) | <what it blocked, when> |
| Every edited file is formatted | `PostToolUse` hook | — |
| "Done" means it typechecks | `Stop` hook | <a time it kept Claude working> |
| Nothing reaches `main` without CI and my approval | Branch rule, no bypass | <link to the settings or a rejected push> |

### Where I overrode Claude

- <PR #: what Claude proposed → what I chose → why>
- <PR #: ...>

### What I'd do differently

- <one honest lesson, e.g. "I should have written the end-to-end test before PR 6">

### Setup

`CLAUDE.md` (<N> lines), `.claude/rules/`, two skills, three hooks and a reviewer
subagent are committed in this repo. Spec: `SPEC.md`. Decisions: `docs/adr/`.
