# Phase 6 — Extending Claude Code: skills, hooks, MCP, plugins

> **Status:** ✅ Written · **Time:** Weeks 7–8 · **Video companion (Udemy):** 85–99, 107–108

## Goal

Give your project its own skills, enforced hooks and an MCP connection, packaged as a plugin a teammate could install. By the end of week 8, Claude knows your team's procedures without being told, your "must never" rules are enforced rather than requested, and the whole setup installs into a new repo with one command.

## Why this phase matters

Phases 0–5 taught you to work *with* Claude Code as it comes. This phase is where you shape it to your project, and it starts the **advanced** section of the playbook.

It also closes a loop that opened in [0.4](../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md): instructions are requests; only mechanisms are guarantees. Here you build those mechanisms. The skill is choosing the *right* extension. Too few, and you repeat yourself every session. Too many, and Claude gets slower, noisier and more expensive.

## Before you start

- Finish [Phase 5](../05-review-prs-and-security/README.md).
- Have your three "must never" rules from step 0.3, and the enforcement plan from 0.4.
- Install `jq` (the hook examples parse JSON with it): `sudo apt-get install jq` on Debian and Ubuntu.
- Know your project's format, lint and typecheck commands (for example `pnpm tsc --noEmit`).

## Big picture

```mermaid
flowchart LR
    C["6.1 Choose<br/>request or guarantee?"] --> S["6.2 Skills<br/>knowledge + workflows"]
    C --> H["6.3 Hooks<br/>enforcement"]
    C --> M["6.4 MCP<br/>access to systems"]
    C --> L["6.5 Code intelligence<br/>symbols + diagnostics"]
    S --> P["6.6 Plugin<br/>package + share"]
    H --> P
    M --> P
    L --> P
```

Step 6.1 is the decision guide. Steps 6.2–6.5 each build one kind of extension. Step 6.6 packages them, tests them and shares them.

## Key ideas

- **Add each feature when its trigger appears.** Wrong twice → `CLAUDE.md`. Same prompt again → skill. Copying data from another tool → MCP. Many reads to find a symbol → code intelligence. Must happen every time → hook. Second repo → plugin.
- **Know what each costs.** `CLAUDE.md` costs tokens on every request. Skills cost a description (nothing if user-only). MCP tools cost their names. Hooks cost nothing unless they print.
- **Skills teach; hooks enforce.** A `SKILL.md` is instructions Claude may follow. A `PreToolUse` hook that exits 2 blocks the action in every permission mode. Pair them: the hook makes sure, the skill says how.
- **CLI first, MCP second.** If a signed-in CLI exists, Claude can use it with no setup. MCP is for systems without one, and every server should be one you trust.
- **Plugins run code as you.** Their hooks and servers run outside the sandbox. Review before installing, and test your own with `claude plugin eval --no-publish`.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Choosing the right extension](01-choosing-an-extension/README.md) | ✅ Written |
| 2 | [Skills](02-skills/README.md) | ✅ Written |
| 3 | [Hooks](03-hooks/README.md) | ✅ Written |
| 4 | [MCP servers](04-mcp/README.md) | ✅ Written |
| 5 | [Code intelligence plugins](05-code-intelligence-plugins/README.md) | ✅ Written |
| 6 | [Plugins and marketplaces](06-plugins-and-marketplaces/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Write two project skills, one invoked by Claude and one user-only (`disable-model-invocation: true`).
- [ ] Turn your three Phase 0 rules into enforcement: a `PostToolUse` formatter hook, a `PreToolUse` hook that blocks protected paths, and a `Stop` hook that runs the typecheck.
- [ ] Connect one MCP server you'll really use and install a code intelligence plugin.
- [ ] Package your skills and hooks as a plugin, test it with `claude plugin eval`, and install it on a fresh clone.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/context`, `/context all` | See what each extension costs | 6.1 |
| `.claude/skills/<name>/SKILL.md` | A project skill → `/name` | 6.2 |
| `disable-model-invocation: true` | User-only skill, zero context until run | 6.2 |
| `$ARGUMENTS`, `` !`command` ``, `context: fork` | Arguments, live data, run in a subagent | 6.2 |
| `"hooks"` in `.claude/settings.json`, `/hooks` | Configure and browse hooks | 6.3 |
| `PreToolUse` + `exit 2` | Block an action (holds in every mode) | 6.3 |
| `Stop` + `exit 2`, `stop_hook_active` | Keep Claude working until a check passes | 6.3 |
| `claude mcp add --transport http <name> <url>` | Add a hosted MCP server | 6.4 |
| `claude mcp add <name> -- <command>` | Add a local MCP server | 6.4 |
| `.mcp.json`, `${VAR}` | Team MCP servers, secrets from env | 6.4 |
| `/plugin install typescript-lsp@claude-plugins-official` | Code intelligence for TypeScript | 6.5 |
| `.claude-plugin/plugin.json`, `claude --plugin-dir` | Build and run a plugin | 6.6 |
| `claude plugin validate --strict`, `claude plugin eval . --no-publish` | Check files; test behavior | 6.6 |
| `/plugin marketplace add`, `claude plugin install <p>@<m> --scope project` | Share with the team | 6.6 |

---

[⬅ Phase 5](../05-review-prs-and-security/README.md) · [⬆ Playbook home](../README.md) · [Start: Choosing the right extension ➡](01-choosing-an-extension/README.md)
