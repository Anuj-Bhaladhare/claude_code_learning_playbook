# 2.1 CLAUDE.md: project memory

> **Phase 2 · Memory and configuration** · Step 1 of 8
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- `CLAUDE.md` is a markdown file of instructions that Claude Code loads at the **start of every session**. It's how you tell Claude things it can't learn from the code.
- It exists at several levels: **organization** (managed policy), **user** (`~/.claude/CLAUDE.md`), **project** (`./CLAUDE.md` or `./.claude/CLAUDE.md`) and **local** (`./CLAUDE.local.md`). All of them load, one after another; none overrides another.
- Keep each file **under 200 lines**. Include exact commands, misleading parts of the code, decisions that aren't in the repo, and anything you've had to correct twice. Leave out what Claude can find by reading the code.
- `CLAUDE.md` is delivered as a **message the model reads**, not as enforced configuration. Rules that must never be broken need hooks or permissions ([0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md)).
- Start with `/init`, then cut. Check what loaded with `/context all`; edit with `/memory`.

## What it is

**In plain English:** `CLAUDE.md` is a briefing note for Claude. Each new session starts with an empty context ([0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md)), and the briefing note is how your project's essential facts survive from one session to the next: the exact test command, the folder nobody may touch, the decision your team made last month.

From the official docs: there are two ways Claude carries knowledge across sessions.

| | **`CLAUDE.md`** | **Auto memory** ([2.3](../03-auto-memory/README.md)) |
| --- | --- | --- |
| Who writes it | **You** | **Claude**, based on your corrections and preferences |
| What it holds | Instructions and rules | Learnings and preferences |
| Shared with the team | Yes, for the project file (via git) | No: local to your machine |

**How it's delivered:** *"CLAUDE.md content is delivered as a user message after the system prompt, not as part of the system prompt itself."* That's why it's a **guideline**: the model reads it and usually follows it, but it's not enforced.

## Why it matters

The docs name four causes of a bad session ([0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md)). The first one is *"missing information it can't get from reading the repo"*, and in particular having to *"rediscover the same fact at the start of every session."*

Without a `CLAUDE.md`, every session starts the same way. Claude runs `npm test`, but your project uses `pnpm vitest`. It edits the frozen billing module. It adds an endpoint to the API you decided to retire. You correct it, the session ends, and next session it does it all again.

A good `CLAUDE.md` turns each of those corrections into a single line, written once. A bad `CLAUDE.md` is long, vague and full of things Claude can see for itself. It costs context on every request and makes Claude follow the important lines *less*. The docs: *"Longer files consume more context and reduce adherence."*

## How it works

### Where CLAUDE.md files live

From the docs, in load order (broadest first):

| Scope | Location | Purpose | Shared with |
| --- | --- | --- | --- |
| **Managed policy** | Linux/WSL: `/etc/claude-code/CLAUDE.md` · macOS: `/Library/Application Support/ClaudeCode/CLAUDE.md` · Windows: `C:\Program Files\ClaudeCode\CLAUDE.md` | Organization-wide instructions managed by IT/DevOps | Everyone in the organization |
| **User** | `~/.claude/CLAUDE.md` | Personal preferences for all projects | Only you (all projects) |
| **Project** | `./CLAUDE.md` or `./.claude/CLAUDE.md` | Team-shared instructions for the project | Your team, via git |
| **Local** | `./CLAUDE.local.md` | Personal, project-specific preferences; add it to `.gitignore` | Only you (this project) |

Step [2.2](../02-imports-rules-and-local-files/README.md) covers `CLAUDE.local.md`, imports and rules files in detail.

### How the files load

- **They add up; none overrides another.** *"All discovered files are concatenated into context rather than overriding each other."* If two instructions contradict each other, *"Claude may pick one arbitrarily"*, so keep them consistent.
- **Order: broad to specific.** User instructions come before project instructions. Across folders, content runs *"from the highest directory down to your working directory, so instructions closer to where you launched Claude are read last."*
- **At launch,** Claude Code loads `CLAUDE.md` and `CLAUDE.local.md` from your working directory **and the directories above it**.
- **Subfolders load on demand.** A `CLAUDE.md` in a subfolder loads the first time Claude reads, writes or edits a file in that subfolder.

The docs' example, if you start Claude in `shop/api/`:

```mermaid
flowchart LR
    A["shop/CLAUDE.md<br/>(at launch)"] --> B["shop/api/CLAUDE.md<br/>(at launch)"] --> C["shop/api/CLAUDE.local.md<br/>(at launch)"]
    C -.-> D["shop/api/tests/CLAUDE.md<br/>(later, when Claude touches tests/)"]
```

**After `/compact`:** *"Project-root CLAUDE.md survives compaction: after `/compact`, Claude re-reads it from disk and re-injects it into the session."* Instructions you only typed in the conversation don't. This is why lasting rules belong in `CLAUDE.md`.

### What to put in it

The docs: *"Keep it to facts Claude should hold in every session: build commands, conventions, project layout, 'always do X' rules."* The Best practices page sharpens this: *"Only write down what Claude can't find by reading the repo, or what it would otherwise spend time rediscovering every session."* It names four kinds of content:

| Include | Example |
| --- | --- |
| **Exact test, typecheck and lint commands** | `Run one test file: pnpm vitest run path/to/file.test.ts` |
| **Places where the code is misleading** | `User.isAdmin is misleading: real permissions come from src/auth/roles.ts` |
| **Decisions that aren't in the repo** | `We're dropping the v1 API. Don't add endpoints under src/api/v1/.` |
| **Anything you've corrected twice** | `Use the error helpers in src/lib/errors.ts, never throw raw strings` |

**The test for each line** (from Best practices): *"1. Could it find this by reading the code? 2. Would it actually go and look? If both are yes, leave it out."*

| Leave out | Why |
| --- | --- |
| A description of your architecture and file layout | Best practices lists this under "What you can stop doing": *"Claude reads the repo itself."* Mention layout only where it's surprising. |
| Multi-step procedures (deploy, release) | Belong in a **skill** (Phase 6) |
| Rules for one part of the codebase | Belong in a **path-scoped rule** ([2.2](../02-imports-rules-and-local-files/README.md)) |
| Must-never rules | Need **enforcement**: hooks or deny rules ([0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md)) |
| IMPORTANT, ALL CAPS, repeated emphasis | *"adding IMPORTANT probably won't fix it"*; if a line gets lost, *"the file needs to be shorter"* |

### Write instructions Claude can check

The docs ask for **specific, verifiable** instructions:

| Vague | Specific |
| --- | --- |
| "Format code properly" | "Use 2-space indentation" |
| "Test your changes" | "Run `npm test` before committing" |
| "Keep files organized" | "API handlers live in `src/api/handlers/`" |

Two more details from the docs:
- **HTML comments are stripped.** `<!-- maintainer notes -->` blocks are removed before the content reaches Claude, so you can leave notes for humans at no context cost.
- **Size limits.** Aim for under 200 lines. A warning appears when a file gets very large (with a 200K context window, at 40,000 characters), and files over 4 MiB are skipped.

### Create it with `/init`, then cut

> "Run `/init` to generate a starting CLAUDE.md automatically. Claude analyzes your codebase and creates a file with build commands, test instructions, and project conventions it discovers. If a CLAUDE.md already exists, `/init` suggests improvements rather than overwriting it."

`/init` is a starting point, not a finished file. It writes down what it *can* see, which is exactly what Claude would find anyway. Your job is to delete most of it and add what only you know.

### Check, edit and audit

| Tool | What it does |
| --- | --- |
| `/context all` | Shows a **Memory files** list of what loaded. Check it in a new session. |
| `/memory` | Lists your `CLAUDE.md` files across scopes (even ones that don't exist yet) and opens one in your editor |
| `/doctor` | Its checkup proposes trims for an oversized checked-in `CLAUDE.md` |
| `/doctor prompt-audit` | Audits your instruction files (`CLAUDE.md`, rules, skills and more) for problems; requires v2.1.283+, and nothing changes without your approval |

**When Claude isn't following your `CLAUDE.md`,** the docs' troubleshooting steps are: confirm it loaded (`/context all`), make the instruction more specific, look for conflicting instructions in other files, and, for steps that must always run, use a hook instead.

## Hands-on example

A full example for the practice SaaS app is in [examples/CLAUDE.example.md](examples/CLAUDE.example.md). It's named `.example.md` on purpose, so Claude doesn't load it as a real `CLAUDE.md` while you work on this playbook.

**1. Generate a starter file.** In your practice project (commit first, so you can compare):

```bash
cd ~/code/your-practice-project
git status        # should be clean
claude
```

```text
/init
```

**What you should see:** Claude reads your project and writes a `CLAUDE.md` with build commands, test instructions and conventions it found.

**2. Cut it down.** Open it with `/memory` (pick the project file). For **every line**, apply the two-question test: could Claude find this by reading the code, and would it go and look? Delete the lines where both answers are yes. Expect to delete most of the architecture description.

**3. Add what only you know.** Add at least one line of each kind:

```markdown
## Commands
- One test file: <your exact command>

## Things the code won't tell you
- <a misleading name or a frozen folder>
- <a decision your team made that isn't in the code>
```

Keep it **under 40 lines** for this exercise: `wc -l CLAUDE.md`.

**4. Confirm it loads.** Exit, start a **new** session, and run:

```text
/context all
```

**What you should see:** your `CLAUDE.md` under **Memory files**.

**5. Test one line.** Ask something your `CLAUDE.md` answers:

```text
How do I run just one test file in this project?
```

Claude should answer with your exact command right away, without searching. Commit the file: `git add CLAUDE.md && git commit -m "Add CLAUDE.md"`.

## Use cases

| Situation | What goes in `CLAUDE.md` |
| --- | --- |
| Claude keeps running the wrong test command | The exact command, including how to run a single file |
| A module must not be changed | A line saying so and who owns it; enforce it with a hook if it's critical |
| A confusing name in the code | One line explaining what it really means |
| A team decision from a meeting | One line with the decision (and when) |
| Integration tests need setup | The env variable or command: `Integration tests need DATABASE_URL set, see .env.example` |
| You prefer a coding style in all projects | `~/.claude/CLAUDE.md` (user level), not the project file |

## Common mistakes

- **Keeping everything `/init` wrote** → a long file of facts Claude could see anyway, which costs context every request and lowers adherence. **Fix:** apply the two-question test and delete.
- **Describing the architecture in detail** → Best practices says Claude reads the repo itself. **Fix:** only note what's surprising or misleading.
- **Vague rules** ("write clean code") → nothing for Claude to act on or check. **Fix:** specific, verifiable lines.
- **Relying on `CLAUDE.md` for must-never rules** → it's a message the model weighs, not enforcement. **Fix:** hooks and deny rules for anything that must hold every time.
- **Contradictions between files** → *"Claude may pick one arbitrarily."* **Fix:** review your user, project and local files together now and then; `/doctor prompt-audit` helps.

## Senior-engineer tips

- **Treat `CLAUDE.md` like code.** Review changes to it in PRs, keep it short, and delete stale lines. A wrong line is worse than a missing one.
- **Use the "corrected twice" rule.** The docs: *"A repeated mistake or a recurring review comment is a CLAUDE.md edit, not a one-off correction in chat."* Make it a habit.
- **Measure, don't guess.** If a line keeps being missed, first check it loaded (`/context all`), then make it more specific, then shorten the file. Only then consider enforcement.
- **Write for a sharp new teammate.** Don't explain what they'd see in five minutes of reading; do warn them about the traps that took you weeks to learn.
- **Keep personal taste out of the team file.** Your preferences belong in `~/.claude/CLAUDE.md` or `CLAUDE.local.md`; the project file is a team agreement.

## Try it yourself

- [ ] Write a `CLAUDE.md` for your practice project, under 40 lines, and confirm it loaded with `/context all` (the syllabus exercise for this phase). *(done when: it appears under Memory files in a new session)*
- [ ] For each line, write down which of the four kinds it is (command, misleading code, decision, corrected twice). *(done when: every line has a kind, or you've deleted it)*
- [ ] Create `~/.claude/CLAUDE.md` with two personal preferences that apply to every project. *(done when: `/memory` shows it)*
- [ ] After a week of use, add one line for something you corrected twice, and delete one line that never mattered. *(done when: both changes are committed)*

## Check your understanding

1. What's the difference between `CLAUDE.md` and auto memory?
2. Your user `CLAUDE.md` says "use tabs" and the project `CLAUDE.md` says "use 2 spaces". Which one wins?
3. When does a `CLAUDE.md` in a subfolder get loaded?
4. Does your project `CLAUDE.md` survive `/compact`? Does an instruction you typed in the chat?
5. Apply the two-question test: should "The project uses React and TypeScript" go in `CLAUDE.md`?

<details>
<summary>Answers</summary>

1. You write `CLAUDE.md` (instructions and rules, shareable via git); Claude writes auto memory (learnings from your corrections and preferences, local to your machine).
2. Neither overrides the other: both are loaded into context, and with a conflict Claude may pick either one. Remove the conflict, e.g. keep personal style out of one of the files.
3. On demand, the first time Claude reads, writes or edits a file in that subfolder.
4. Yes: after `/compact`, Claude re-reads the project-root `CLAUDE.md` from disk. An instruction typed only in the conversation can be lost.
5. No. Claude can find it by reading the code (e.g. `package.json`), and it would look. Leave it out.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `./CLAUDE.md` or `./.claude/CLAUDE.md` | Project instructions (commit it) |
| `~/.claude/CLAUDE.md` | Your instructions for all projects |
| `./CLAUDE.local.md` | Your private instructions for this project (gitignore it) |
| `/etc/claude-code/CLAUDE.md` (Linux) | Organization-managed instructions |
| `/init` | Generate a starter `CLAUDE.md`, or suggest improvements to an existing one |
| `/memory` | List and open `CLAUDE.md` files and auto memory |
| `/context all` | See which memory files loaded |
| `/doctor prompt-audit` | Audit instruction files (v2.1.283+) |
| `<!-- ... -->` | Human-only comment, stripped before Claude sees it |
| Under 200 lines | Target size per file |

## Sources

**Official docs:**

- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): `CLAUDE.md` vs auto memory, locations, loading, compaction, effective instructions, `/init`, troubleshooting
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Keep CLAUDE.md short", what Claude can't see, "What you can stop doing"
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): `CLAUDE.md` vs skills vs rules
- [Commands](https://code.claude.com/docs/en/commands.md): `/init`, `/memory`, `/doctor`

**Video companion (Udemy):** lectures 80 (The Anatomy of claude.md) and 82 (Context Management and claude.md Best Practices).

---

[⬅ Phase 2 overview](../README.md) · [⬆ Phase 2](../README.md) · [Imports, scoped rules and local files ➡](../02-imports-rules-and-local-files/README.md)
