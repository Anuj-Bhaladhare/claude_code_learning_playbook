# 2.7 Permission rules

> **Phase 2 · Memory and configuration** · Step 7 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Permission rules live under `permissions` in settings and come in three lists: **`allow`** (no prompt), **`ask`** (always prompt) and **`deny`** (never).
- They're evaluated **deny → ask → allow**, and the first match wins. A broad deny beats a narrower allow, and *"if a tool is denied at any level, no other level can allow it."*
- Syntax: `Tool` or `Tool(specifier)`, e.g. `Bash(npm run *)`, `Read(./.env)`, `WebFetch(domain:example.com)`, `mcp__github__*`.
- Rules are **enforced by Claude Code, not by the model**. But a Bash rule matches the *command text*, so it's not a security boundary around a program. A `Read` deny covers Claude's file tools and recognized commands like `cat`, but not every way a file can be read. The sandbox closes the gap.
- Manage rules with `/permissions`. "Yes, and don't ask again" on a prompt saves an allow rule to `.claude/settings.local.json`.

## What it is

**In plain English:** permission rules are a list of specific decisions you make ahead of time. "Always let Claude run the tests." "Always ask before it pushes." "Never let it read the secrets folder." The harness checks each tool call against your lists before it runs.

From the official docs:

| List | Meaning |
| --- | --- |
| `allow` | "Allow rules let Claude Code use the specified tool without manual approval." |
| `ask` | "Ask rules prompt for confirmation when Claude tries to use the specified tool." |
| `deny` | "Deny rules prevent Claude Code from using the specified tool." |

> "Permission rules are enforced by Claude Code, not by the model."

This is the deterministic side from [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md), and the fix for cause 3 ("an unenforced rule") from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md). Rules sit alongside the permission mode ([2.6](../06-permission-modes/README.md)): rules decide the cases they match, and the mode decides the rest.

## Why it matters

Rules fix three problems at once:

- **Prompt fatigue.** Allowing your test, lint and typecheck commands removes dozens of prompts a day, so you can pay attention to the prompts that remain.
- **Guarantees.** Denying reads of secrets, or always asking before `git push`, holds in every mode. These are the never-list items you wrote down in Phase 0.
- **Team consistency.** Rules in `.claude/settings.json` give every teammate the same safe defaults.

But rules are easy to write too broadly (`Bash(git *)` allows `git push --force`) or to trust too much (believing `Read(./.env)` makes `.env` unreadable by any means). This step teaches both the syntax and the limits.

## How it works

### Evaluation order

> "Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome, and rule specificity doesn't change the order."

```mermaid
flowchart LR
    T[Tool call] --> D{Matches a<br/>deny rule?}
    D -->|Yes| X[Blocked]
    D -->|No| A{Matches an<br/>ask rule?}
    A -->|Yes| P[Prompt you]
    A -->|No| L{Matches an<br/>allow rule?}
    L -->|Yes| R[Runs]
    L -->|No| M[Permission mode decides]
```

- *"A broad deny rule like `Bash(aws *)` blocks every matching call, including calls that also match a narrower allow rule like `Bash(aws s3 ls)`. An allow rule can't carve an exception out of a deny rule."*
- Rules from all settings levels and command-line flags are **combined**.
- Deny rules apply in every permission mode, including `bypassPermissions` ([2.6](../06-permission-modes/README.md)).
- A bare tool name in `deny` (e.g. `"Bash"`) removes the tool from Claude's context entirely.

### Rule syntax

The format is `Tool` (every use) or `Tool(specifier)` (some uses). `Bash(*)` is the same as `Bash`.

**Bash rules** match the command text. A `*` matches any text, including spaces:

| You write | Matches | Doesn't match |
| --- | --- | --- |
| `Bash(npm run build)` | `npm run build` | `npm run build --watch` |
| `Bash(npm run *)` | `npm run build`, `npm run test --watch`, `npm run` | `npm install` |
| `Bash(ls *)` | `ls -la`, `ls` | `lsof` |
| `Bash(ls*)` | `ls -la`, `lsof` | |
| `Bash(* --version)` | `node --version` | `node -v` |

> **Put the `*` after the subcommand.** `Bash(git log *)` allows only `git log`; `Bash(git *)` allows every git command, including `push`.

- **Compound commands:** separators `&&`, `||`, `;`, `|`, `|&`, `&` and newlines split a command into parts. *"Every subcommand must be allowed for a compound command to run without a prompt,"* and deny/ask rules apply to each part, including inside `$( )`.
- **Wrappers** such as `timeout`, `time`, `nice` and `nohup` are stripped before matching. `npx`, `docker exec` and similar are not.

**Read and Edit rules** use gitignore-style paths:

| Pattern | Meaning | Example |
| --- | --- | --- |
| `//path` | Absolute path from the filesystem root | `Read(//Users/alice/secrets/**)` |
| `~/path` | From your home directory | `Read(~/Documents/*.pdf)` |
| `/path` | Relative to the settings file's location (the project root for project settings) | `Edit(/src/**/*.ts)` |
| `path` or `./path` | Relative to the current directory | `Read(*.env)` |

- **Watch out:** `/Users/alice/file` is **not** an absolute path in a rule; it's relative to the settings source. Use `//` for absolute paths.
- **Bare filenames match at any depth:** `Read(.env)` is the same as `Read(**/.env)`.
- **Exceptions with `!`:** inside a deny or ask list, `!` carves an exception from earlier rules in the same file: `Read(*.env)` then `Read(!sample.env)`.
- `Edit` rules cover `Edit`, `Write` and `NotebookEdit`. A `Read` deny also blocks editing that path.

**Other tools:**

| Rule | Matches |
| --- | --- |
| `WebFetch(domain:example.com)` | Fetches to that host only |
| `WebFetch(domain:*.example.com)` | Subdomains at any depth (not `example.com` itself) |
| `mcp__github` or `mcp__github__*` | Every tool from the `github` MCP server |
| `mcp__github__create_issue` | One MCP tool |
| `Agent(Explore)` | The built-in Explore subagent |
| `"mcp__*"` (in deny) | Every MCP tool |

### What a rule does NOT cover

This is the most important part. From the docs:

> "A Bash rule matches the command text Claude writes... It doesn't match the same program invoked in a different form, so a deny or ask rule covers the invocation Claude usually produces and isn't a security boundary around the program."

- `Bash(curl *)` doesn't stop `/usr/bin/curl ...` or `sh -c 'curl ...'`.
- `Bash(git push *)` doesn't stop `git -C . push`.

**And for secrets:** *"Read and Edit deny rules apply to Claude's built-in file tools. In a Bash command Claude Code can analyze, they can also apply to redirection targets and file commands it recognizes, such as `cat`, `head`, `tail`, `sed`, and `tee`."* But *"some commands can still read or change a denied file"*, for example:
- `grep -r pattern .`, run from the folder that holds the file;
- a Python or Node script that opens files itself.

The docs' answer is: *"enable the sandbox and turn off the unsandboxed retry"* ([2.8](../08-sandboxing/README.md)). For things that must hold no matter how they're attempted, combine **deny rules + sandbox + hooks**.

### Managing rules

**`/permissions`** shows every rule and the settings file it comes from, in Allow, Ask and Deny tabs. You can open it while Claude is working; changes apply from Claude's next tool call.

**From a permission prompt:** a Bash prompt shows options like:

```text
Yes
Yes, and don't ask again for: npm test *
Yes, and switch to auto mode
No
```

- *"Yes, and don't ask again"* saves an allow rule to `.claude/settings.local.json` at the repository root. That's your personal file, not the team's.
- Press `Tab` on Yes or No to **add a comment**. On No, it becomes the reason Claude sees, e.g. *"No: use the staging database, not production."*
- Choosing **No** without a comment stops Claude's turn.

### Working directories

By default Claude's file access covers the folder you launched in. To extend it:
- `--add-dir <path>` at startup;
- `/add-dir <path>` during a session;
- `permissions.additionalDirectories` in settings.

The same rules apply in those folders. `permissions.blockReadsOutsideWorkingDirectories: true` makes the file tools refuse paths outside them in every mode.

### A team example

A complete file is in [examples/settings.json](examples/settings.json). The core of it:

```json
{
  "permissions": {
    "allow": [
      "Bash(pnpm test *)",
      "Bash(pnpm typecheck)",
      "Bash(pnpm lint *)",
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(git log *)"
    ],
    "ask": [
      "Bash(git push *)",
      "Bash(pnpm db:migrate *)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Edit(./migrations/applied/**)"
    ]
  }
}
```

Note that project allow rules (and `additionalDirectories`) only apply after you've **trusted** the folder; deny and ask rules apply regardless.

## Hands-on example

Use your practice project and its `.claude/settings.json` from [2.5](../05-settings-and-precedence/README.md).

**1. Look at your rules.**

```text
/permissions
```

**What you should see:** your allow and deny rules, each labelled with its source file.

**2. Create a rule from a prompt.** Switch to Manual mode (`Shift+Tab`), then:

```text
Show me the git log for the last 5 commits.
```

At the prompt, choose **Yes, and don't ask again for…**. Then open `.claude/settings.local.json` and find the new allow rule.

**3. Reject with a reason.** Ask:

```text
Push the current branch.
```

If `git push` is in your `ask` list, you'll be prompted. Move to **No**, press `Tab`, type `not yet: I review before pushing`, and press `Enter`. **What you should see:** Claude acknowledges the reason and doesn't push.

**4. Test the deny, and its edge.** Create a fake secret: `echo "API_KEY=fake" > .env` (make sure `.env` is gitignored). Ask:

```text
Read .env with your Read tool.
```

Blocked. Now ask:

```text
Use cat to print .env.
```

**What you should see:** likely blocked too, because `cat` is a file command Claude Code recognizes. Now ask Claude **why** a `grep -r` from the project folder, or a Python script, could still read it. Its answer should match the limits described above. Remove the file afterwards: `rm .env`.

**5. Order of evaluation.** Add `"Bash(git *)"` to `allow` in `.claude/settings.local.json`, and keep `"Bash(git push *)"` in `ask`. Ask Claude to push. **What you should see:** it still prompts, because ask comes before allow. Remove the broad `Bash(git *)` afterwards; it's too wide to keep.

## Use cases

| Situation | Rule |
| --- | --- |
| Stop prompts for your test command | `allow: ["Bash(pnpm test *)"]` |
| Never let Claude read secrets | `deny: ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"]` + sandbox |
| Always confirm pushes and migrations | `ask: ["Bash(git push *)", "Bash(pnpm db:migrate *)"]` |
| Protect files that must never change | `deny: ["Edit(./migrations/applied/**)"]` (plus a `PreToolUse` hook for stronger enforcement, Phase 6) |
| Allow docs lookups on one site | `allow: ["WebFetch(domain:docs.example.com)"]` |
| Block all MCP tools on a sensitive project | `deny: ["mcp__*"]` |

## Common mistakes

- **`Bash(git *)` instead of `Bash(git log *)`** → you allowed `push`, `reset` and everything else. **Fix:** put the `*` after the subcommand.
- **Trying to carve an exception from a deny with an allow** → deny always wins. **Fix:** narrow the deny, or use `!` exceptions inside the deny list.
- **Using `/Users/me/...` as an absolute path** → it's read as relative to the settings file. **Fix:** `//Users/me/...` or `~/...`.
- **Believing a deny makes a file unreachable** → `grep -r` or a script can still read it. **Fix:** add the sandbox and turn off unsandboxed retries ([2.8](../08-sandboxing/README.md)).
- **Clicking "don't ask again" for broad commands** → your local allow list grows silently. **Fix:** review `/permissions` regularly and remove wide rules.

## Senior-engineer tips

- **Allow narrowly, deny broadly.** Allows should name exact commands; denies can cover whole families. That asymmetry fails safe.
- **Use `ask` for irreversible actions.** Pushes, migrations, deploys and deletions of shared resources deserve a human glance even in auto mode.
- **Layer your defences.** Deny rules stop the obvious path, the sandbox stops the shell paths, and hooks enforce logic rules can't express (Phase 6). No single layer is complete.
- **Comment when you say No.** The reason becomes context for Claude's next attempt, which is often the fastest way to steer it.
- **Review rules like code.** Shared rules change what Claude can do on every teammate's machine; they deserve PR review.

## Try it yourself

- [ ] Add `Read(./.env)` to `deny`, ask Claude to read `.env`, and watch it get blocked (the syllabus exercise for this phase). *(done when: blocked with the Read tool and with `cat`)*
- [ ] Allow your exact test, lint and typecheck commands, and confirm Claude runs them without prompts. *(done when: no prompts for those three)*
- [ ] Add `ask` rules for `git push` and one other irreversible command. *(done when: both prompt even in auto mode)*
- [ ] Turn your three Phase 0 never-rules into deny or ask rules where possible, and write down which ones a rule can't fully cover. *(done when: each never-rule has a rule or a note pointing to sandbox or hooks)*

## Check your understanding

1. In what order are allow, ask and deny rules evaluated?
2. Your rules are `allow: ["Bash(aws s3 ls)"]` and `deny: ["Bash(aws *)"]`. Can Claude run `aws s3 ls`?
3. What's the difference between `Bash(git *)` and `Bash(git log *)`?
4. Does `deny: ["Read(./.env)"]` guarantee that no command Claude runs can read `.env`? What closes the gap?
5. Where does "Yes, and don't ask again" save the rule?

<details>
<summary>Answers</summary>

1. Deny, then ask, then allow. The first match decides.
2. No. The deny matches first, and an allow can't carve an exception out of a deny.
3. `Bash(git *)` matches every git command, including `push`; `Bash(git log *)` matches only `git log` commands.
4. No. It covers Claude's file tools and recognized commands like `cat`, but `grep -r` or a script that opens files can still read it. The sandbox (with unsandboxed retries turned off) adds OS-level limits.
5. In `.claude/settings.local.json` at the repository root, your personal project settings.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `permissions.allow` / `ask` / `deny` | Run without asking / always prompt / never run |
| Order | Deny → ask → allow; first match wins |
| `Bash(cmd *)` | Commands starting with `cmd ` |
| `Read(./path)`, `Edit(/src/**)` | Path rules (gitignore syntax) |
| `//abs/path`, `~/path` | Absolute path; home path |
| `!pattern` | Exception inside a deny or ask list |
| `WebFetch(domain:host)` | Fetches to a host |
| `mcp__server__tool` | MCP tool rules |
| `/permissions` | View and manage rules |
| `Tab` on a prompt | Add a comment to Yes or No |
| `--add-dir`, `/add-dir`, `additionalDirectories` | Extend file access |

## Sources

**Official docs:**

- [Configure permissions](https://code.claude.com/docs/en/permissions.md): permission system, rule syntax, Bash, Read and Edit, WebFetch, MCP, Agent, what rules don't match, `/permissions`, prompts and comments, working directories, sandbox interaction, workspace trust, examples
- [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md): deny rules in every mode
- [Example settings files](https://code.claude.com/docs/en/settings-example.md): team rules example

**Video companion (Udemy):** lecture 77 (Understanding Claude Code Permission Modes & Safety Settings).

---

[⬅ Permission modes](../06-permission-modes/README.md) · [⬆ Phase 2](../README.md) · [Bash sandboxing ➡](../08-sandboxing/README.md)
