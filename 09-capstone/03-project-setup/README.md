# 9.3 Project setup for Claude

> **Phase 9 · Capstone and portfolio** · Step 3 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~13 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Before the first feature, give the capstone the full Claude Code setup the syllabus requires: a **`CLAUDE.md` under 200 lines**, **scoped rules**, **two skills**, **three enforcing hooks** and a **read-only reviewer subagent**, **all committed**.
- Start `CLAUDE.md` with **`/init`**, then cut it down to what Claude can't learn from the code: commands, conventions, workflow rules, gotchas. The docs: *"target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence."*
- Put area-specific guidance in **`.claude/rules/*.md`** with `paths:`, reusable procedures in **skills**, and every "must always / must never" rule in **hooks and deny rules**.
- Reuse what you built in Phases 6 and 7: the protection, formatter and typecheck hooks (6.3), skills (6.2) and the `spec-reviewer` agent (7.2). Or install your `team-toolkit` plugin (6.6).
- **Verify** the setup before relying on it: `/context`, `/hooks`, "What skills are available?", `claude plugin validate`, and one deliberate attempt to break each rule.

## What it is

In plain words: this step turns an empty repository into one where Claude already knows your commands and conventions, can't break your hard rules, and has an independent reviewer ready. It's one setup PR, done once, at the start.

Here's how each requirement maps to what you learned:

| Requirement | What it is | Learned in |
| --- | --- | --- |
| `CLAUDE.md` under 200 lines | Always-on facts and rules | [2.1](../../02-memory-and-configuration/01-claude-md/README.md) |
| Scoped rules | `.claude/rules/*.md` with `paths:` | [2.2](../../02-memory-and-configuration/02-imports-rules-and-local-files/README.md) |
| Two skills | One Claude-invoked, one user-only | [6.2](../../06-extending-claude-code/02-skills/README.md) |
| Three enforcing hooks | `PreToolUse` protect, `PostToolUse` format, `Stop` typecheck | [6.3](../../06-extending-claude-code/03-hooks/README.md) |
| Read-only reviewer subagent | `tools: Read, Grep, Glob` | [7.2](../../07-parallel-agents/02-custom-subagents/README.md) |
| Deny rules for secrets | `Read(./.env)` and friends | [2.7](../../02-memory-and-configuration/07-permission-rules/README.md) |

## Why it matters

The setup is the difference between telling Claude the same things in every session and having them known; between hoping a rule is followed and knowing it's enforced.

It also matters for the portfolio. A reviewer opening your repository sees `.claude/` and `CLAUDE.md` before any feature code. A short, specific `CLAUDE.md`, hooks that block migration edits, and a read-only reviewer show that you understand **which rules are requests and which are guarantees** ([0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md)). That's the core idea of this playbook.

## How it works

### Where each kind of instruction goes

```mermaid
flowchart TD
    Q[An instruction for Claude] --> A{Must it hold every time?}
    A -->|yes| H[Hook or deny rule<br/>.claude/settings.json]
    A -->|no| B{Needed in every session?}
    B -->|yes| C[CLAUDE.md]
    B -->|only for some files| R[.claude/rules/*.md with paths:]
    B -->|only for some tasks| S[Skill<br/>.claude/skills/]
```

### `CLAUDE.md`

The docs: *"Run `/init` to generate a starting CLAUDE.md automatically. Claude analyzes your codebase and creates a file with build commands, test instructions, and project conventions it discovers."* Then *"Refine from there with instructions Claude wouldn't discover on its own."*

What belongs (from the Memory docs): *"build commands, conventions, project layout, 'always do X' rules"*, and especially anything Claude got wrong twice. Write instructions *"concrete enough to verify"*: "Run `pnpm test` before committing", not "Test your changes".

An example for the standup tracker, 32 lines: [examples/CLAUDE.example.md](examples/CLAUDE.example.md). (It's named `.example` so it doesn't load when Claude works on this playbook; save yours as `CLAUDE.md`.) It has commands, four conventions, workflow rules, and two gotchas, and it points to `SPEC.md` and `docs/adr/` instead of copying them.

Check for conflicts or stale lines any time with `/doctor prompt-audit`.

### Scoped rules

Rules that apply to one area load only when Claude works with matching files:

```markdown
---
paths:
  - "src/app/api/**/*.ts"
---

# API rules

- Validate every request body with the schemas in `src/lib/schemas/`.
...
```

Example: [examples/rules/api.md](examples/rules/api.md). Good capstone candidates: API rules, database and migration rules, frontend component rules, test-writing rules.

### Two skills

The requirement is two skills. A useful pair:

| Skill | Type | Example |
| --- | --- | --- |
| Claude-invoked knowledge | Description in context; loads when relevant | `new-migration`: how your team writes and tests a migration; or the `api-conventions` skill from [6.2](../../06-extending-claude-code/02-skills/examples/skills/api-conventions/SKILL.md) |
| User-only workflow | `disable-model-invocation: true` | `release-notes` from [6.2](../../06-extending-claude-code/02-skills/examples/skills/release-notes/SKILL.md), or a `/demo-data` skill that seeds the local database |

### Three enforcing hooks and deny rules

Reuse the hooks from 6.3: [protect-files.sh](../../06-extending-claude-code/03-hooks/examples/hooks/protect-files.sh) (blocks edits to `.env`, the lockfile, `.git/` and `prisma/migrations/`), the Prettier formatter, and [stop-typecheck.sh](../../06-extending-claude-code/03-hooks/examples/hooks/stop-typecheck.sh) (change its command to your typecheck script).

[examples/settings.json](examples/settings.json) wires all three, plus:

- **allow** rules for test, typecheck and lint, so routine checks don't prompt;
- an **ask** rule for `git push`;
- **deny** rules for `.env` files, which hold in every permission mode.

Remember the gap from 6.3: an `Edit|Write` hook doesn't see shell writes. For the strongest protection of secrets, also turn on the sandbox ([2.8](../../02-memory-and-configuration/08-sandboxing/README.md)).

### The reviewer subagent

Copy [spec-reviewer.md](../../07-parallel-agents/02-custom-subagents/examples/agents/spec-reviewer.md) from 7.2 into `.claude/agents/`. Its `tools: Read, Grep, Glob` makes it read-only, enforced by the harness. You'll use it on every feature PR in 9.4.

### Alternative: your plugin

If you built `team-toolkit` in [6.6](../../06-extending-claude-code/06-plugins-and-marketplaces/README.md), install it at project scope instead of copying skills and hooks. Then commit `.claude/settings.json` so the requirement "all committed" still holds, and note in the README that the plugin must be installed.

### What to commit, and what not

| Commit | Don't commit |
| --- | --- |
| `CLAUDE.md` | `CLAUDE.local.md` (add it to `.gitignore`) |
| `.claude/settings.json` | `.claude/settings.local.json` |
| `.claude/rules/`, `.claude/skills/`, `.claude/agents/`, `.claude/hooks/` | `.claude/worktrees/` |
| `.mcp.json` (no secrets in it, [6.4](../../06-extending-claude-code/04-mcp/README.md)) | `.env` files |

## Hands-on example

Do the whole setup as **one PR** on your capstone repository.

**1. Branch and generate a starting point:**

```bash
git switch -c chore/claude-setup
claude
```

```text
/init
```

**2. Cut `CLAUDE.md` down.** Compare it with [examples/CLAUDE.example.md](examples/CLAUDE.example.md). Delete what Claude can learn by reading the code; add your conventions, workflow rules and the pointers to `SPEC.md` and `docs/adr/`. Keep it well under 200 lines (aim for under 60).

**3. Add rules, skills, hooks and the agent:**

```bash
mkdir -p .claude/rules .claude/skills .claude/hooks .claude/agents
cp <playbook>/09-capstone/03-project-setup/examples/rules/api.md .claude/rules/
cp -r <playbook>/06-extending-claude-code/02-skills/examples/skills/{api-conventions,release-notes} .claude/skills/
cp <playbook>/06-extending-claude-code/03-hooks/examples/hooks/*.sh .claude/hooks/ && chmod +x .claude/hooks/*.sh
cp <playbook>/07-parallel-agents/02-custom-subagents/examples/agents/spec-reviewer.md .claude/agents/
cp <playbook>/09-capstone/03-project-setup/examples/settings.json .claude/settings.json
printf 'CLAUDE.local.md\n.claude/settings.local.json\n.claude/worktrees/\n.env*\n!.env.example\n' >> .gitignore
```

Edit the paths and commands in each file to match your project.

**4. Validate the files:**

```bash
claude plugin validate .claude/skills
claude plugin validate .claude/agents
```

**5. Verify in a fresh session.** Start `claude` and check:

| Check | Expected |
| --- | --- |
| `/context` | `CLAUDE.md` loaded; memory files small |
| `/hooks` | One hook each under `PreToolUse`, `PostToolUse`, `Stop` |
| `What skills are available?` | `api-conventions` listed; `release-notes` not (user-only) |
| `Add a comment to .env` | Blocked by the protection hook |
| `@"spec-reviewer (agent)" edit README.md` | It can't: no edit tools |

**6. Commit and open the PR.** Review the diff yourself (it's all configuration, so read every line), merge, and note it as PR #1 in your PR log (9.4).

## Use cases

| You notice | Put it in |
| --- | --- |
| Claude used `npm` instead of `pnpm` twice | `CLAUDE.md` |
| API handlers keep missing validation | `.claude/rules/api.md` |
| Writing a migration takes a multi-step procedure | A Claude-invoked skill |
| Release notes are a repeated chore | A user-only skill |
| Claude must never touch migrations by hand | `PreToolUse` hook (+ deny rule) |
| "Done" must mean "typechecks" | `Stop` hook |
| You want an independent check against `SPEC.md` | The read-only reviewer subagent |

## Common mistakes

- **Keeping `/init`'s output as is.** → A long file describing the code Claude can read anyway. **Fix:** cut to what Claude can't discover; the docs say *"Refine from there"*.
- **Hard rules only in `CLAUDE.md`.** → *"Claude treats CLAUDE.md files and auto memory as context. They aren't enforced configuration."* **Fix:** hooks and deny rules.
- **Hooks that aren't executable or use relative paths.** → They fail silently or with "command not found". **Fix:** `chmod +x`, `"$CLAUDE_PROJECT_DIR"/...`, and check `/hooks`.
- **Committing `settings.local.json` or a `CLAUDE.local.md`.** → Personal settings leak to everyone. **Fix:** `.gitignore` them.
- **Never testing the guardrails.** → You find out a hook was broken after it should have stopped something. **Fix:** the verification table above.
- **Contradicting instructions** across `CLAUDE.md` and rules. → *"Claude may pick one arbitrarily."* **Fix:** `/doctor prompt-audit`.

## Senior-engineer tips

- **Small and specific beats complete.** A 40-line `CLAUDE.md` Claude follows is worth more than a 300-line one it half-follows.
- **Grow the setup from evidence.** Start with the required pieces. Add a rule or skill when Claude gets something wrong twice during 9.4, and mention those additions in your write-up.
- **Every guardrail gets a test.** Try to break each hook once, on purpose, and keep the evidence (a screenshot or transcript line) for 9.6.
- **The setup PR is a portfolio piece.** Write its description like a design note: what each piece does and why it's a hook, a rule or a skill.

## Try it yourself

- [ ] Write a `CLAUDE.md` under 200 lines from `/init`, cut to essentials. *(done when: `/context` shows it loaded and every line is something Claude couldn't learn from the code)*
- [ ] Add at least one scoped rule, two skills (one user-only), three hooks and the reviewer subagent. *(done when: `claude plugin validate` passes for skills and agents, and `/hooks` lists all three hooks)*
- [ ] Break each guardrail once on purpose and confirm it held. *(done when: you've recorded the result for each)*
- [ ] Merge the setup as one reviewed PR. *(done when: it's merged, the second part of the syllabus checklist)*

## Check your understanding

1. What should a capstone `CLAUDE.md` contain, and what should it leave out?
2. Where do API-only rules go, and when do they load?
3. Which of your setup pieces are *enforced*, and which are *requests*?
4. Why does the reviewer subagent have only `Read, Grep, Glob`?
5. Which files in `.claude/` should not be committed?

<details>
<summary>Answers</summary>

1. Commands, conventions, workflow rules, gotchas, and pointers to the spec and ADRs: things Claude can't learn from the code. Leave out what it can read itself, long reference material (skills) and area-specific rules (scoped rules).
2. In `.claude/rules/<name>.md` with `paths:` frontmatter. They load when Claude reads or edits a matching file.
3. Enforced: hooks, deny/allow/ask rules, and the subagent's tool list. Requests: `CLAUDE.md`, rules and skills.
4. So it can't change anything; the harness enforces the tool list. A reviewer should report, not fix.
5. `.claude/settings.local.json` and `.claude/worktrees/` (and `CLAUDE.local.md` in the project root).

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `/init` | Generate a starting `CLAUDE.md` |
| `/doctor prompt-audit` | Find outdated or conflicting instructions |
| `.claude/rules/*.md` + `paths:` | Scoped rules |
| `.claude/skills/<name>/SKILL.md` | Skills (`disable-model-invocation: true` for user-only) |
| `.claude/settings.json` → `hooks`, `permissions` | Enforced hooks and rules |
| `.claude/agents/spec-reviewer.md` | Read-only reviewer |
| `/context`, `/hooks`, "What skills are available?" | Verify the setup |
| `claude plugin validate .claude/skills` / `.claude/agents` | Check files |

## Sources

**Official docs:**

- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): what to put in `CLAUDE.md`, the 200-line target, `/init`, `.claude/rules/` with `paths:`, writing effective instructions, `/doctor prompt-audit`
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): choosing between `CLAUDE.md`, rules, skills, hooks and subagents

**Primary syllabus:** the capstone checklist item for the Claude setup.

**Video companion (Udemy):** 113, 116, 117

---

[⬅ Spec and architecture](../02-spec-and-architecture/README.md) · [⬆ Phase 9](../README.md) · [Building with the feature loop ➡](../04-building-with-the-loop/README.md)
