# 6.2 Skills

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **skill** is a folder with a `SKILL.md` file: YAML **frontmatter** (settings) plus markdown instructions. Put project skills in `.claude/skills/<name>/SKILL.md` and personal ones in `~/.claude/skills/<name>/SKILL.md`. The folder name becomes `/name`.
- By default **both you and Claude** can run a skill. Claude sees only the **description** until the skill is used. `disable-model-invocation: true` makes it **user-only** (use it for anything with side effects). `user-invocable: false` makes it **Claude-only** (background knowledge).
- Skills take **arguments** (`$ARGUMENTS`, `$0`, `$1`, or named `$since`), can bundle **supporting files**, can inject live data with `` !`command` ``, and can run in an isolated subagent with **`context: fork`**.
- Claude Code ships **bundled skills** such as `/code-review`, `/doctor`, `/batch`, `/debug`, `/loop` and `/verify`.
- Keep `SKILL.md` **under 500 lines**. Once loaded, its content stays in context for the rest of the session, so every line costs tokens on every later turn.

## What it is

In plain words: a skill is a saved set of instructions that Claude loads only when it needs them. It's either **knowledge** ("here are our API conventions") or a **workflow** ("here's how we write release notes"). You've already used skills: `/code-review` and `/verify` are bundled skills.

The docs: *"Create a `SKILL.md` file with instructions, and Claude adds it to its toolkit. Claude uses skills when relevant, or you can invoke one directly with `/skill-name`."*

Terms used in this step:

- **Frontmatter:** the YAML block between two `---` lines at the very top of `SKILL.md`. It holds the skill's settings.
- **Model-invoked:** Claude decides to load the skill itself, by matching your request against the skill's description.
- **User-invoked:** you run it by typing `/name`.
- **Supporting file:** any other file in the skill's folder, such as a long reference or a script.

> Older guides talk about **custom commands** in `.claude/commands/*.md`. They still work, but the docs say: *"Prefer a skill for new work, since skills also support supporting files."*

## Why it matters

Without skills, team knowledge lives in two bad places. Either it's in `CLAUDE.md`, costing tokens on every request even when nobody is touching the API, or it's in someone's head and gets pasted into chat over and over, a little differently each time.

A team had a 12-step release checklist. Each developer typed it into Claude from memory. One forgot "bump the version in `package.json`", and a release went out with the old version number. With a `/release` skill, the checklist is written once, reviewed in git, and runs the same way for everyone.

## How it works

### Where skills live

| Location | Path | Applies to |
| --- | --- | --- |
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | All your projects on this machine |
| Project | `.claude/skills/<skill-name>/SKILL.md` | This repository (commit it so the team gets it) |
| Nested | `<subdir>/.claude/skills/<skill-name>/SKILL.md` | Loads once Claude works on files in that folder |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | Wherever the plugin is enabled, as `/plugin-name:skill-name` |
| Enterprise | Managed settings directory | Everyone in the organization |

If two skills share a name: *"Enterprise over personal, and personal over project."* Your own skill also replaces a bundled skill with the same name, unless Claude Code reserves that name. Plugin skills never clash because they're prefixed.

Claude Code **watches skill folders**, so a new or edited skill is picked up in the current session. If one doesn't appear, run `/reload-skills`.

### SKILL.md anatomy

```markdown
---
name: my-skill
description: What this skill does
disable-model-invocation: true
allowed-tools: Read Grep
---

Your skill instructions here...
```

The frontmatter is read **only if the opening `---` is the file's first line**. All fields are optional, but the docs recommend `description`, *"so Claude knows when to use the skill"*. The fields you'll use most:

| Field | What it does |
| --- | --- |
| `name` | The `/` command name. Defaults to the folder name. |
| `description` | What the skill does and when to use it. Claude matches requests against this. Combined with `when_to_use`, it's cut at 1,536 characters. Put the key use case first. |
| `when_to_use` | Extra trigger phrases or example requests, appended to `description`. |
| `argument-hint` | Autocomplete hint, such as `[issue-number]`. |
| `arguments` | Names for positional arguments, so you can write `$issue` instead of `$0`. |
| `disable-model-invocation` | `true` = only you can run it. Default `false`. |
| `user-invocable` | `false` = hidden from the `/` menu; only Claude can load it. Default `true`. |
| `allowed-tools` | Tools Claude may use **without asking** while the skill is active. |
| `disallowed-tools` | Tools removed while the skill is active. |
| `model`, `effort` | Model or effort level for the turn that runs the skill. |
| `context`, `agent` | `context: fork` runs the skill in a subagent of type `agent`. |
| `paths` | Glob patterns that limit when the skill activates. |
| `hooks` | Hooks that apply while the skill is active ([6.3](../03-hooks/README.md)). |

Claude Code ignores fields it doesn't recognize, without an error. If the YAML doesn't parse, the skill still loads with **no** fields set, so `/name` works but Claude can't match on its description. To find parse errors, run `claude plugin validate .claude/skills`.

### Who can run it, and what it costs

| Frontmatter | You can run it | Claude can run it | What's in context |
| --- | --- | --- | --- |
| (default) | Yes | Yes | Description always; full skill when used |
| `disable-model-invocation: true` | Yes | Not on its own | Nothing until you run it |
| `user-invocable: false` | No | Yes | Description always; full skill when used |

Use `disable-model-invocation: true` for *"workflows with side effects or that you want to control timing, like `/commit`, `/deploy`, or `/send-slack-message`"*. Use `user-invocable: false` for background knowledge, such as how a legacy system works.

A user-only skill can still run if you **name it in a sentence**. In `go ahead and /deploy to staging`, the name *"counts as permission for that message"*. If Claude tries to run it when your message doesn't contain `/deploy` as a separate word, Claude Code blocks the call.

**The listing budget.** Claude Code puts every model-invocable skill's name and description into context so Claude knows what exists. That listing gets about **1% of the context window**. With many skills, the descriptions of the skills you use least are dropped first. Vague or overlapping descriptions make Claude pick the wrong skill.

**After a skill loads**, its content *"enters the conversation as a single message and stays there across later turns"*. Claude Code doesn't re-read the file. After auto-compaction, each skill keeps its first 5,000 tokens, with 25,000 tokens shared across all skills. Put the most important instructions near the top.

### Arguments

| Placeholder | Expands to |
| --- | --- |
| `$ARGUMENTS` | Everything after the skill name |
| `$ARGUMENTS[0]` or `$0` | The first argument (0-based); `$1` is the second |
| `$name` | A named argument from the `arguments:` list, by position |
| `${CLAUDE_SKILL_DIR}` | The folder holding this `SKILL.md` |
| `${CLAUDE_PROJECT_DIR}` | The project root |
| `${CLAUDE_SESSION_ID}` | The current session ID |

Rules worth knowing:

- Arguments use shell-style quoting: `/my-skill "hello world" second` gives `$0` = `hello world`.
- If no placeholder receives your arguments, Claude Code appends `ARGUMENTS: <your input>` to the end.
- A missing indexed argument (`$2` when you passed one) stays as literal text. A missing *named* argument becomes an empty string.
- For a literal dollar sign, write `\$1.00`.

### Supporting files

```text
my-skill/
├── SKILL.md        (required: overview and navigation)
├── reference.md    (detailed docs: loaded when needed)
├── examples.md     (examples: loaded when needed)
└── scripts/
    └── helper.py   (a script: executed, not loaded)
```

Link each file from `SKILL.md` and say when to read it. Claude reads `reference.md` only when the task calls for it, so a long reference costs nothing until then.

### Injecting live data with `` !`command` ``

A line like `` - PR diff: !`gh pr diff` `` runs the command **before** the skill reaches Claude. The output replaces the placeholder, so Claude gets real data, not an instruction to fetch it. For several commands, use a fenced block that opens with ` ```! `.

Key rules from the docs:

- The `!` must be at the start of a line or after whitespace.
- Each command has a 2-minute timeout.
- **A failed command aborts the whole skill.** With bash, a non-zero exit counts as failure (exit 1 from search and compare commands is allowed). Append `|| true` to a command you expect to fail sometimes.
- Injected commands never prompt for permission. A command that isn't allowed aborts the skill unless `allowed-tools` pre-approves it.
- `PreToolUse` hooks **don't** see injected commands. Use the `PreSkillShellCommand` hook event instead.

### Running in a subagent: `context: fork`

`context: fork` starts a new subagent and gives it the skill content as its prompt. The `agent` field picks the subagent type: `Explore`, `Plan`, `general-purpose` (the default) or a custom one from `.claude/agents/`.

Two consequences:

- The subagent **doesn't see your conversation**. The skill must contain a complete task. The docs warn that a fork skill containing only guidelines *"returns without meaningful output"*.
- The fork runs **in the background** by default. Set `background: false` to wait for the result in the same turn.

Use it when the work reads a lot (a diff, logs, many files) and you only want the conclusion back.

### `allowed-tools`

`allowed-tools: Bash(git add *) Bash(git commit *)` lets Claude run those commands without asking **while the skill is active**. The grant clears after the turn ends. It doesn't block other tools; they go through your normal permissions. In auto mode, the classifier can still block a listed command.

Security note from the docs: a project skill's `allowed-tools` applies even in a `-p` run in a folder you never trusted. *"Review the `allowed-tools` of skills checked into a repository before you run Claude Code there."*

### Bundled skills

Bundled skills are prompt-based: they give Claude instructions, unlike built-in commands that run fixed logic. Ones you've already met or will meet:

| Skill | What it does | Step |
| --- | --- | --- |
| `/code-review` | Reviews your diff for correctness bugs | [5.1](../../05-review-prs-and-security/01-local-code-review/README.md) |
| `/doctor` | Setup checkup; proposes fixes, applies after you confirm | [1.7](../../01-install-interfaces-sessions/07-terminal-setup-and-troubleshooting/README.md) |
| `/verify`, `/run`, `/run-skill-generator` | Build, launch and check the real app | [4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md) |
| `/batch <instruction>` | Large changes across a codebase in parallel | Phase 7 |
| `/loop [interval] [prompt]` | Runs a prompt repeatedly while the session is open | Phase 8 |
| `/debug [description]` | Turns on debug logging and reads the log | — |
| `/fewer-permission-prompts` | Proposes an allowlist from your common read-only calls | — |
| `/claude-api` | Claude API reference for your project's language | — |
| `/skill-doctor` | Reports what each of your skills costs and how often it's used | — |

The full list is on the [Commands](https://code.claude.com/docs/en/commands.md) page (marked **Skill**). To turn bundled skills off, use the `disableBundledSkills` setting.

## Hands-on example

You'll add three skills to your practice project, one of each kind. Copy them from [examples/skills/](examples/skills/):

```bash
mkdir -p .claude/skills
cp -r <playbook>/06-extending-claude-code/02-skills/examples/skills/* .claude/skills/
```

| Skill | Kind | What it shows |
| --- | --- | --- |
| [`api-conventions`](examples/skills/api-conventions/SKILL.md) | Model-invoked knowledge | A good `description` and a supporting file |
| [`release-notes`](examples/skills/release-notes/SKILL.md) | User-only workflow | `disable-model-invocation`, named arguments, `allowed-tools` |
| [`pr-summary`](examples/skills/pr-summary/SKILL.md) | Forked workflow | `` !`command` `` injection, `context: fork`, `agent: Explore` |

Change `src/api/` paths to match your project. Then start `claude` and try each one.

**1. Check that Claude sees them.**

```text
What skills are available?
```

You should see `api-conventions` and `pr-summary` with their descriptions. `release-notes` is user-only, so its description isn't in Claude's context (it still shows in your `/` menu).

**2. Let Claude pick the knowledge skill.**

```text
Add a GET /projects/:id/members endpoint.
```

Claude should load `api-conventions` without being asked, because the request matches its description. In the transcript (`Ctrl+O`) you'll see the skill being loaded. The new endpoint should use the error shape from the skill.

**3. Run the user-only skill with an argument.**

```text
/release-notes v1.2.0
```

`$since` expands to `v1.2.0`. Claude runs `git log --oneline v1.2.0..HEAD` without asking (it's in `allowed-tools`) and writes `RELEASE_NOTES.md`.

**4. Run the forked skill on a branch with an open PR.**

```text
/pr-summary
```

The `gh` commands run first and their output goes into the skill. An `Explore` subagent reads it in the background and returns a summary of 10 lines or fewer. Your main context gets only the summary, not the diff.

## Use cases

| Situation | Skill design | Why |
| --- | --- | --- |
| A long style guide or API reference | Model-invoked, short `SKILL.md` that links to `reference.md` | Costs only a description until needed |
| Deploy, release, send a message | `disable-model-invocation: true` | Side effects should run only when you say so |
| How an old subsystem works | `user-invocable: false` | Background knowledge, not a command |
| Summarize a PR, logs or a large diff | `context: fork` with `` !`command` `` injection | The bulky input stays out of your context |
| A commit or release flow with known commands | `allowed-tools` for exactly those commands | No permission prompts, no broader access |
| A monorepo package with its own conventions | A nested skill in that package's `.claude/skills/` | Loads only when Claude works there |

## Common mistakes

- **A vague description** such as "helps with the API". → Claude doesn't load it, or loads it for unrelated work. **Fix:** say what it does *and when*, with words users actually type: "Use when adding or changing an endpoint...".
- **A side-effect skill without `disable-model-invocation`.** → Claude decides to run `/deploy` on its own. **Fix:** add `disable-model-invocation: true` to anything that changes something outside the repo.
- **Frontmatter not on line 1** (a blank line or a title above it). → All fields are ignored; the description becomes the first line of text. **Fix:** start the file with `---`.
- **A `context: fork` skill that holds only guidelines.** → The subagent gets no task and returns nothing useful. **Fix:** fork only skills with explicit steps.
- **An injected command that sometimes fails**, such as `` !`git describe --tags` `` in a repo with no tags. → The whole skill aborts. **Fix:** add `|| true`, or have Claude run the command as a step instead.
- **A 900-line `SKILL.md`.** → After it loads, every line costs tokens on every later turn. **Fix:** stay under 500 lines; move detail to supporting files.

## Senior-engineer tips

- **Write the description last, and test it.** Ask three different phrasings of a request and check that the skill loads for each. If it doesn't, add trigger phrases in `when_to_use`.
- **One skill, one job.** Two overlapping skills ("api-style" and "rest-conventions") make Claude guess. Merge them.
- **Review skills like code.** A project skill with `allowed-tools: Bash(*)` is a permission grant hidden in a markdown file. Review `allowed-tools` in PRs.
- **A skill is a request.** The docs' troubleshooting advice for "Claude stops following a skill" starts with *"move the rule into a hook"* for rules that must always hold. Skills teach; hooks enforce.
- **Measure cost.** `/skill-doctor` shows what each skill costs and how often it's used. Delete skills nobody runs.
- **When not to write a skill:** a one-time task, or anything Claude already does well. A skill earns its place when you've pasted the same instructions for the third time.

## Try it yourself

- [ ] Write one **model-invoked** project skill from your 6.1 audit's group (b) (for example, how to write a database migration). *(done when: Claude loads it on its own for a matching request, and doesn't load it for an unrelated one)*
- [ ] Write one **user-only** skill with `disable-model-invocation: true` and at least one argument. *(done when: `/your-skill some-arg` works, and the skill doesn't appear when you ask "What skills are available?")*
- [ ] Convert one bulky task into a `context: fork` skill with `` !`command` `` injection. *(done when: running it leaves only a short summary in your conversation; check with `/context` before and after)*
- [ ] Commit `.claude/skills/` and open a PR. *(done when: a teammate, or you in a fresh clone, can run the skills)*

## Check your understanding

1. What's in Claude's context, at session start, for a skill with `disable-model-invocation: true`?
2. Your skill uses `$2`, but you ran it with one argument. What does Claude see?
3. Why might a `context: fork` skill return nothing useful?
4. A project skill and a personal skill are both named `deploy`. Which one does `/deploy` run?
5. Can a `PreToolUse` hook block a command that a skill injects with `` !`command` ``?

<details>
<summary>Answers</summary>

1. Nothing. Neither its description nor its content loads until you run it.
2. The literal text `$2`. Missing indexed arguments stay unchanged (missing *named* arguments become empty).
3. The subagent doesn't see your conversation. If the skill holds only guidelines and no task, the subagent has nothing to do.
4. The personal one. Order: enterprise, then personal, then project.
5. No. `PreToolUse` hooks don't fire for injected commands. Use a `PreSkillShellCommand` hook.

</details>

## Quick reference

| Item | Meaning |
| --- | --- |
| `.claude/skills/<name>/SKILL.md` | Project skill → `/name` |
| `~/.claude/skills/<name>/SKILL.md` | Personal skill (wins over project) |
| `description`, `when_to_use` | How Claude decides to use it (1,536-character cap) |
| `disable-model-invocation: true` | User-only; nothing in context until run |
| `user-invocable: false` | Claude-only; hidden from `/` menu |
| `argument-hint`, `arguments` | Autocomplete hint; named arguments |
| `$ARGUMENTS`, `$0`, `$name` | Argument placeholders |
| `${CLAUDE_SKILL_DIR}` | The skill's own folder |
| `` !`command` `` / ` ```! ` | Inject command output before Claude reads the skill |
| `context: fork` + `agent:` | Run in a subagent (background by default; `background: false` to wait) |
| `allowed-tools` | Pre-approve tools while the skill is active |
| `paths` | Activate only for matching files |
| `/reload-skills` | Pick up a skill that didn't appear |
| `claude plugin validate .claude/skills` | Find frontmatter errors |
| `/skill-doctor` | Cost and usage per skill |
| `disableBundledSkills`, `skillOverrides` | Settings to turn skills off or hide descriptions |

## Sources

**Official docs:**

- [Extend Claude with skills](https://code.claude.com/docs/en/skills.md): locations and precedence, frontmatter reference, invocation control, arguments, supporting files, dynamic context injection, `context: fork`, `allowed-tools`, bundled skills, listing budget, troubleshooting
- [Commands](https://code.claude.com/docs/en/commands.md): bundled skills marked **Skill**
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): how skills load and what they cost

**Video companion (Udemy):** 85–88

---

[⬅ Choosing the right extension](../01-choosing-an-extension/README.md) · [⬆ Phase 6](../README.md) · [Hooks ➡](../03-hooks/README.md)
