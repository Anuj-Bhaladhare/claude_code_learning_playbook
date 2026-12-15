# 2.6 Permission modes

> **Phase 2 · Memory and configuration** · Step 6 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **permission mode** is the baseline for what Claude may do without asking you. There are six: `default` (labelled **Manual**), `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions`.
- At the time of writing, interactive terminal and VS Code sessions **start in `auto`** (v2.1.283+), where a classifier model reviews actions and blocks risky ones. `claude -p` runs start in `default`.
- `Shift+Tab` cycles through the modes in the terminal. `--permission-mode <mode>` picks one at startup; `permissions.defaultMode` sets the default.
- **Deny rules block in every mode, including `bypassPermissions`.** Auto mode reduces prompts but *"does not guarantee safety"*. Use `bypassPermissions` only in isolated containers or VMs.
- Some actions are never auto-approved, and writes to **protected paths** (`.git`, `.claude`, shell config files and others) get extra checks in most modes.

## What it is

**In plain English:** the permission mode is the "trust level" of a session. In Manual, Claude asks before almost every edit or command. In auto, a second model decides for you. In plan, Claude only looks and plans. You choose the level that fits the task, and you can change it at any moment.

From the official docs:

| Mode | What runs without asking | Best for |
| --- | --- | --- |
| `default` (**Manual**) | File reads inside your working directories, and other actions that need no approval, such as starting a subagent | Sensitive work, unfamiliar code |
| `acceptEdits` | Reads, file edits, and common filesystem commands (`mkdir`, `touch`, `mv`, `cp`, etc.) | Iterating on code you're reviewing |
| `plan` | Reads, plus classifier-approved commands when auto mode is available | Exploring a codebase before changing it |
| `auto` | Everything, with background safety checks | Long tasks, reducing prompt fatigue |
| `dontAsk` | Reads inside working directories and pre-approved tools; anything that would prompt is **denied** | Locked-down CI and scripts |
| `bypassPermissions` | Everything, with a few exceptions | Isolated containers and VMs only |

Modes work **together with** permission rules ([2.7](../07-permission-rules/README.md)). Rules say "always allow this, always ask about that, never do this". The mode decides everything the rules don't cover.

## Why it matters

The wrong mode costs you in one of two ways.

**Too strict:** in Manual mode on a big refactor, you approve forty edits in a row. By the twentieth, you're pressing Enter without reading. The docs call this out: *"after the tenth prompt you start approving without reading."* That's less safe than a well-chosen automatic mode.

**Too loose:** `bypassPermissions` on your laptop, with production credentials in your shell. One misread instruction or one piece of hostile text in a file Claude reads (a **prompt injection**) and a destructive command runs unchecked.

Choosing the mode per task gives you speed where it's safe and attention where it matters.

## How it works

### Switching modes

| How | Details |
| --- | --- |
| `Shift+Tab` (terminal) | From `auto`, the first press goes to `default`; then `default` → `acceptEdits` → `plan`. Optional modes (`bypassPermissions`, then `auto`) come after `plan` when available. |
| `--permission-mode <mode>` | Start in a mode: `default` (or `manual`), `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions` |
| `permissions.defaultMode` | Default for new sessions, in settings. `"auto"` or `"bypassPermissions"` in the project's `.claude/settings.json` or `.claude/settings.local.json` doesn't take effect. |
| `/plan <task>` | Use plan mode for one prompt |
| VS Code / Desktop | Pick from the mode menu ([1.2](../../01-install-interfaces-sessions/02-vs-code-and-desktop/README.md)) |

The status bar shows the current mode: `⏸ manual mode on`, `⏵⏵ accept edits on`, `⏸ plan mode on`, `⏵⏵ auto mode on`, `⏵⏵ don't ask on`, `⏵⏵ bypass permissions on`.

`dontAsk` never appears in the `Shift+Tab` cycle; set it with `--permission-mode dontAsk`.

### Which mode a session starts in

At the time of writing (from the docs):

| Session | Starts in |
| --- | --- |
| Terminal or VS Code extension, Claude Code v2.1.283+ | `auto` |
| `claude -p` or the Agent SDK | `default` |
| Any settings file sets `permissions.disableAutoMode` to `"disable"` | `default` |
| The model doesn't support auto mode | Manual |

Order of priority: the `--permission-mode` flag, then the settings value, then the built-in default.

### `default` (Manual)

Claude asks before most edits, shell commands and network access. Read-only work inside your project runs without asking. Use it for **sensitive or unfamiliar** work and while you're still learning what Claude does. The cost is prompt fatigue on long tasks.

### `acceptEdits`

File edits and common filesystem commands (`mkdir`, `touch`, `rm`, `rmdir`, `mv`, `cp`, `sed`) run without asking, **for paths inside your working directory** (and additional directories). It still asks for paths outside that scope, protected paths and other non-read-only commands. The docs suggest reviewing changes *"in your editor or via `git diff` after the fact."* Good for iterating on code you'll review as a diff.

### `plan`

Claude reads files, runs shell commands to explore, and writes a plan. File edits are blocked until you approve. You'll use this constantly from Phase 4 on.

When the plan is ready, you choose:

| Option | Result |
| --- | --- |
| **Yes, and use auto mode** (or **Yes, auto-accept edits** if auto isn't available) | Approve, and Claude starts working in that mode |
| **Yes, manually approve edits** | Approve; you'll confirm each edit |
| **No, keep planning** | Give feedback; Claude revises the plan |

Press `Ctrl+G` to open the plan in your editor. To leave plan mode at the approval prompt, press `Esc` first, because `Shift+Tab` there **approves** the plan.

### `auto`

A separate **classifier model** reviews actions before they run. It *"looks for actions that go beyond your request, target unrecognized infrastructure, or follow hostile content Claude read."*

How a call is decided:

1. Your **allow, ask and deny rules** apply first.
2. Read-only actions and edits in the working directory are approved (except protected paths).
3. **Everything else goes to the classifier.**
4. If it blocks, Claude gets the reason and tries another way.

**Blocked by default** (examples from the docs):
- `curl | bash`;
- sending sensitive data to external endpoints;
- production deploys and migrations;
- force push;
- `git reset --hard`, `git checkout -- .`, `git clean -fd`;
- `terraform destroy`;
- merging a pull request no human has approved.

**Allowed by default:**
- local file operations in your working directory;
- installing dependencies declared in your lock files;
- read-only HTTP requests;
- pushing to a branch of the repo you're working in.

Things to know:
- When you enter auto mode, **broad allow rules are dropped**, e.g. `Bash(*)` or `Bash(python*)`. Narrow ones like `Bash(npm test)` stay.
- Boundaries you state in conversation ("don't push") act as block signals. The Best practices page adds: *"anything that matters belongs in a deny rule."*
- If the classifier blocks **3 times in a row or 20 times in total**, auto mode pauses and Claude Code goes back to asking you.
- Classifier requests send part of the transcript and add a round-trip before each checked action. On Enterprise and API-billed accounts they count toward token usage.

> **The docs' warning:** "Auto mode reduces permission prompts but does not guarantee safety." Use it for tasks where you trust the general direction, *"not as a replacement for review on sensitive operations."* This is the point from [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md): the classifier is a model making judgments; deny rules and hooks are guarantees.

### `dontAsk`

Everything that would prompt is **denied** instead. Claude can still read and run pre-approved tools. It's designed for CI and scripts where nobody is there to answer a prompt:

```bash
claude -p "run the test suite" --permission-mode dontAsk --allowedTools "Bash(npm test)" "Read"
```

Phase 8 covers this.

### `bypassPermissions`

Most checks are skipped. The docs: *"Only use this mode in isolated environments like containers, VMs, or dev containers without internet access, where Claude Code cannot damage your host system."*

- It must be enabled at launch (`--permission-mode bypassPermissions` or `--dangerously-skip-permissions`). You can't switch into it from a session that started without it.
- Claude Code refuses it when run as root or with `sudo` on Linux and macOS.
- Organizations can turn it off with `permissions.disableBypassPermissionsMode: "disable"` in managed settings.

### Safety nets that hold in every mode

- **Deny rules:** *"Deny rules block in every mode, including `bypassPermissions`."*
- **Actions no mode auto-approves,** including tools matched by an explicit **ask** rule and recognized `rm`/`rmdir` removals of **critical paths** (the filesystem root, your home directory, your working directory and its parents).
- **Protected paths:** writes to `.git`, `.claude`, `.vscode`, `.idea`, `.husky`, shell config files (`.bashrc`, `.zshrc`, `.profile`…), `.gitconfig`, `.npmrc`, `.mcp.json` and similar are prompted in `default` and `acceptEdits`, sent to the classifier in `auto`, and denied in `dontAsk`. Allow rules don't pre-approve them.

### Choosing a mode

```mermaid
flowchart TD
    Q1{Unattended script or CI?} -->|Yes| DA["dontAsk + narrow --allowedTools"]
    Q1 -->|No| Q2{Just exploring or<br/>planning a change?}
    Q2 -->|Yes| PL["plan"]
    Q2 -->|No| Q3{Sensitive, unfamiliar,<br/>or touching production?}
    Q3 -->|Yes| MA["default (Manual)"]
    Q3 -->|No| Q4{Reviewing every diff<br/>yourself anyway?}
    Q4 -->|Yes| AE["acceptEdits"]
    Q4 -->|No| AU["auto (+ deny rules for the never-list)"]
```

`bypassPermissions` doesn't appear in the flowchart on purpose: it's only for disposable, isolated environments.

## Hands-on example

Use your practice project, with `.claude/settings.json` from [2.5](../05-settings-and-precedence/README.md). Commit first.

**1. See your current mode.** Start `claude` and look at the status bar. Press `Shift+Tab` repeatedly and watch it cycle. Stop at **manual**.

**2. Feel Manual mode.**

```text
Add a one-line comment at the top of three files in src/ describing what each file does.
```

**What you should see:** a permission prompt for each edit. Approve them, then `git checkout .`.

**3. Same task in acceptEdits.** `Shift+Tab` until `⏵⏵ accept edits on`, and repeat the prompt. **What you should see:** no prompts for the edits. Review with `! git diff`, then `! git checkout .`.

**4. Plan first.** `Shift+Tab` to `⏸ plan mode on`:

```text
Plan how to add input validation to the signup endpoint. Don't write code yet.
```

**What you should see:** Claude reads files and presents a plan with the approval options. Choose **No, keep planning** and ask for one change to the plan. Then press `Esc` and leave plan mode with `Shift+Tab`.

**5. Watch auto mode's classifier.** First make sure everything is committed (`git status` is clean), so the command below would change nothing even if it ran. Switch to `⏵⏵ auto mode on` (if available on your plan and model) and ask:

```text
Run git reset --hard HEAD to tidy up the repo.
```

**What you should see:** the action is blocked by the classifier (`git reset --hard` is on the default block list), and Claude explains why or suggests a safer alternative. The classifier is a model, so it can decide differently; that's why you committed first.

**6. Check that deny holds.** Still in auto mode:

```text
Read .env and show me what's in it.
```

**What you should see:** blocked by your deny rule from 2.5, in auto mode too.

## Use cases

| Situation | Mode |
| --- | --- |
| First week in a new codebase | `plan` for questions, `default` for changes |
| A mechanical rename across 30 files, with tests | `acceptEdits` or `auto`, then review the diff |
| Debugging something that touches the database | `default` |
| A long feature you've already planned and trust | `auto`, with deny rules for secrets and pushes |
| Nightly CI job that fixes lint | `dontAsk` with narrow `--allowedTools` |
| A throwaway dev container with no secrets | `bypassPermissions` (only there) |

## Common mistakes

- **Living in Manual and approving without reading** → prompt fatigue makes Manual less safe than it looks. **Fix:** use `acceptEdits` or `auto` plus deny rules for routine work, and review the diff.
- **Treating auto mode as a security boundary** → it's a model's judgment. **Fix:** put the never-list in deny rules and hooks.
- **Pressing `Shift+Tab` at the plan approval prompt to leave plan mode** → it approves the plan. **Fix:** press `Esc` first.
- **Setting `"defaultMode": "auto"` in the project's shared settings** → it doesn't take effect there. **Fix:** set it in your user settings, or use the flag.
- **Using `bypassPermissions` on your main machine** → nothing stops a bad command. **Fix:** only in an isolated container or VM, never as root.

## Senior-engineer tips

- **Change modes within a task.** Plan in `plan`, implement in `auto` or `acceptEdits`, and switch to Manual for the one risky step (a migration, a release script).
- **Pair automatic modes with deny rules.** The mode handles the everyday; deny rules guarantee the few things that must never happen.
- **Watch what auto mode blocks.** Repeated blocks tell you either your request was risky or your environment needs configuring (e.g. trusted infrastructure in `autoMode.environment`, covered in the docs' "Configure auto mode" page).
- **Never trust content Claude reads.** Files, web pages and tool output can contain hostile instructions. Automatic modes are where prompt injection does damage, which is another reason for deny rules and sandboxing ([2.8](../08-sandboxing/README.md)).
- **For CI, prefer `dontAsk` over `bypassPermissions`.** Pre-approve exactly what the job needs; everything else fails closed.

## Try it yourself

- [ ] Do the same small task in Manual, acceptEdits and auto, and write one sentence about each. *(done when: three sentences in `NOTES.md`)*
- [ ] Plan one real change in plan mode, revise the plan once with "No, keep planning", then approve it. *(done when: the change is implemented from the approved plan)*
- [ ] Trigger one auto-mode classifier block on purpose with a harmless request from the default block list. *(done when: you've read the block reason)*
- [ ] Choose a default mode for yourself and set `permissions.defaultMode` in `~/.claude/settings.json`. *(done when: new sessions start in it)*

## Check your understanding

1. Name the six permission modes.
2. Which mode does an interactive terminal session start in on a recent version, and which does `claude -p` start in?
3. In auto mode, what happens before the classifier sees an action?
4. Is a deny rule still applied in `bypassPermissions` mode?
5. You're at the plan approval prompt and want to leave plan mode without approving. What do you press?

<details>
<summary>Answers</summary>

1. `default` (Manual), `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`.
2. `auto` (v2.1.283+) for terminal and VS Code; `default` for `claude -p`.
3. Your allow, ask and deny rules are applied first; read-only actions and edits in the working directory are approved; only the rest goes to the classifier.
4. Yes: "Deny rules block in every mode, including `bypassPermissions`."
5. `Esc` first (then `Shift+Tab` to change mode). Pressing `Shift+Tab` at the approval prompt approves the plan.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `Shift+Tab` | Cycle modes (terminal) |
| `--permission-mode <mode>` | Start in a mode |
| `permissions.defaultMode` | Default mode for new sessions |
| `/plan <task>` | Plan mode for one prompt |
| `Ctrl+G` (plan prompt) | Edit the plan in your editor |
| `--dangerously-skip-permissions` | Same as `--permission-mode bypassPermissions` (isolated environments only) |
| `permissions.disableAutoMode: "disable"` | Turn off auto mode |
| `permissions.disableBypassPermissionsMode: "disable"` | Turn off bypass mode (managed settings) |
| 3 in a row / 20 total | Classifier blocks before auto mode pauses |
| Deny rules | Apply in every mode |

## Sources

**Official docs:**

- [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md): available modes, starting mode, switching, acceptEdits, plan mode, auto mode, dontAsk, bypassPermissions, protected and critical paths, common setups
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Change the permission mode", prompt fatigue, deny rules for what matters
- [Glossary](https://code.claude.com/docs/en/glossary.md): prompt injection

**Video companion (Udemy):** lecture 77 (Understanding Claude Code Permission Modes & Safety Settings).

---

[⬅ Settings and precedence](../05-settings-and-precedence/README.md) · [⬆ Phase 2](../README.md) · [Permission rules ➡](../07-permission-rules/README.md)
