# 6.3 Hooks

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 3 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~18 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **hook** is something Claude Code runs **by itself** at a fixed point in its lifecycle (a **hook event**): before a tool call (`PreToolUse`), after one (`PostToolUse`), when Claude tries to finish (`Stop`), when a session starts (`SessionStart`), and about 30 more. Claude doesn't decide whether it runs.
- Hooks live under a `hooks` key in a settings file: **event → matcher group → handlers**. A **matcher** such as `"Edit|Write"` narrows which tool calls fire the hook. Browse them with `/hooks`.
- A command hook gets event data as **JSON on stdin**. **Exit 0** = no objection. **Exit 2** = block, and stderr is the reason. **Any other code** (including 1) is a *non-blocking error*: the action goes ahead. To enforce, use exit 2.
- Hook types: `command`, `http` and `mcp_tool` are **deterministic**. `prompt` and `agent` ask a **model** to decide (agent hooks are **experimental**).
- A hook's deny holds **in every permission mode**, even bypass. But an `Edit|Write` hook doesn't see files changed by shell commands. Pair it with deny rules and the sandbox.

## What it is

In plain words: a hook is an "if this happens, run that" rule for Claude Code itself. "After every file edit, run Prettier." "Before any edit, refuse if the file is `.env`." "When Claude says it's done, run the typecheck."

The docs: *"Hooks are user-defined shell commands. Claude Code runs them at specific points in its lifecycle, which gives you deterministic control: certain actions always happen rather than relying on the LLM to choose to run them."*

This is the piece Phase 0 promised. In [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md) you split rules into **model-followed** (instructions Claude usually obeys) and **deterministic** (mechanisms that always run). Hooks are the main deterministic tool you control.

Terms:

- **Hook event:** the lifecycle point, such as `PreToolUse`.
- **Matcher:** a filter on the event, such as a tool name.
- **Handler:** what runs: a command, an HTTP request, an MCP tool call, a prompt or an agent.

## Why it matters

A team's `CLAUDE.md` said "Run Prettier on every file you change". Most of the time Claude did. In a long session it stopped, and a PR came in with 30 files of formatting noise mixed into real changes. The reviewer missed a bug hidden in the noise.

Another team wrote "Never edit `.env`". During a debugging session Claude helpfully "fixed" a wrong database URL in `.env`, which pointed the local app at the staging database.

Both rules were *requests*. A `PostToolUse` hook would have formatted every file, every time. A `PreToolUse` hook would have blocked the `.env` edit and told Claude why.

## How it works

### The lifecycle and the events you'll use

```mermaid
flowchart LR
    SS[SessionStart] --> UP[UserPromptSubmit]
    UP --> PRE[PreToolUse<br/>can block]
    PRE --> T[Tool runs]
    T --> POST[PostToolUse]
    POST -->|more tool calls| PRE
    POST --> ST[Stop<br/>can keep Claude working]
    ST --> UP
    ST --> SE[SessionEnd]
```

| Event | Fires when | Exit 2 does |
| --- | --- | --- |
| `SessionStart` | A session begins or resumes (matcher: `startup`, `resume`, `clear`, `compact`, `fork`) | Can't block; stderr shown to you |
| `UserPromptSubmit` | You submit a prompt, before Claude processes it | Blocks the prompt |
| `PreToolUse` | Before a tool call executes | **Blocks the tool call**; stderr goes to Claude |
| `PermissionRequest` | Claude Code is about to ask you for permission | Not a decision (use JSON instead) |
| `PostToolUse` | After a tool call succeeds | Can't undo; stderr goes to Claude |
| `Notification` | Claude needs your input or permission | Ignored |
| `Stop` | Claude finishes responding | **Keeps Claude working**; stderr says why |
| `PreCompact` | Before compaction | Blocks compaction |
| `SessionEnd` | The session ends | Can't block |

The full list (about 35 events, including `SubagentStop`, `ConfigChange`, `FileChanged` and `PostToolBatch`) is in the [Hooks reference](https://code.claude.com/docs/en/hooks.md). `Stop` doesn't fire when *you* interrupt Claude; that's the `Interrupt` event.

### Configuration shape

Three levels: **event → matcher group → handlers**.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\""
          }
        ]
      }
    ]
  }
}
```

All matching hooks for an event **run in parallel**. Each event name is a key inside the *single* `hooks` object. When you add a second event, add it next to the first; don't replace the object.

**Where hooks can live:**

| Location | Scope | Shared |
| --- | --- | --- |
| `~/.claude/settings.json` | All your projects | No |
| `.claude/settings.json` | This project | Yes, commit it |
| `.claude/settings.local.json` | This project | No |
| Managed policy settings | Organization | Yes, admin-controlled |
| Plugin `hooks/hooks.json` | While the plugin is enabled | Yes ([6.6](../06-plugins-and-marketplaces/README.md)) |
| Skill or subagent frontmatter | While that skill or subagent is active | Yes |

Unlike skills, **all** hooks from all locations apply. To turn every hook off without deleting them, set `"disableAllHooks": true`.

### Matchers

| Matcher value | Treated as | Example |
| --- | --- | --- |
| `"*"`, `""` or no matcher | Match everything | Every `Notification` |
| Only letters, digits, `_`, `-`, spaces, `,` and `\|` | Exact names | `Bash`; `Edit\|Write`; `Edit, Write` |
| Anything else | JavaScript regex, unanchored | `mcp__github__.*` (every tool of the `github` MCP server) |

Matchers are **case-sensitive**. What they match depends on the event: tool name for `PreToolUse` and `PostToolUse`, how the session started for `SessionStart`, notification type for `Notification`. `Stop` and `UserPromptSubmit` don't support matchers.

For finer filtering, a handler can have an **`if`** field in permission-rule syntax, such as `"if": "Bash(git *)"`. It works only on tool events (`PreToolUse`, `PostToolUse` and a few others). The docs call it best-effort, so *"use the permission system rather than a hook to enforce an allow or deny"* on command patterns.

### Input: JSON on stdin

For a `PreToolUse` on a `Bash` call, your script receives something like:

```json
{
  "session_id": "abc123",
  "cwd": "/home/user/my-project",
  "permission_mode": "default",
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": { "command": "npm test" }
}
```

For `Edit` and `Write`, the file is in `tool_input.file_path`. A `Stop` hook gets `stop_hook_active` (`true` when Claude is already continuing because of a Stop hook) and `last_assistant_message`. The docs' examples parse input with `jq` (`sudo apt-get install jq` on Debian and Ubuntu).

### Output: exit codes

| Exit code | Meaning | What happens |
| --- | --- | --- |
| **0** | No objection | The action goes ahead. For `PreToolUse` this is **not** an approval: normal permission checks still run. For `SessionStart` and `UserPromptSubmit`, stdout is added to Claude's context. |
| **2** | Block | On events that can block, the action stops. stderr is the reason (sent to Claude for `PreToolUse`, `PostToolUse` and `Stop`). |
| **Anything else** | Non-blocking error | The action **goes ahead**, and you see a `hook failed` notice. |

The docs underline the trap: *"Exit code 1 without valid JSON output is a non-blocking error... To enforce a policy, use `exit 2`."* Also note that a timed-out or crashed hook doesn't block either, unless you set `"onFailure": "block"` on it.

### Output: structured JSON

For more control, exit 0 and print JSON. A `PreToolUse` hook can **deny**, **ask** (show the normal prompt) or **allow** (skip the prompt):

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "Use rg instead of grep for better performance"
  }
}
```

`Stop` and `PostToolUse` use a top-level `{"decision": "block", "reason": "..."}` instead. Pick one style per hook: exit 2 with stderr, *or* exit 0 with JSON. If you print JSON, print nothing else to stdout: a shell profile that echoes a line first makes Claude Code ignore your JSON.

### How hooks interact with permissions

- When several `PreToolUse` hooks answer, the strictest wins: `deny` > `defer` > `ask` > `allow`.
- A hook's `"allow"` **can't** override a deny rule from settings.
- A hook's `"deny"` (or exit 2) **holds in every permission mode**, including `bypassPermissions` and `--dangerously-skip-permissions`. `PreToolUse` fires before any mode check.

So a hook can tighten your permissions but never loosen them past your rules.

### Hook types: deterministic vs model-judged

| `type` | What runs | Decides by | Default timeout |
| --- | --- | --- | --- |
| `command` | A shell command | Your script's exit code / JSON | 600 s |
| `http` | POST of the event JSON to a URL | The response body | 600 s |
| `mcp_tool` | A tool on a configured MCP server | The tool's result | 600 s |
| `prompt` | One model call with your prompt | The model returns `{"ok": true}` or `{"ok": false, "reason": "..."}` | 30 s |
| `agent` | A subagent that can read files and run tools (up to 50 turns) | Same `ok`/`reason` | 60 s |

The first three are deterministic: the same input always gives the same decision. Prompt and agent hooks use judgment, which is useful for questions like "are all requested tasks done?". But in [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md) terms they're model-followed, not guaranteed. The docs mark agent hooks **experimental** and say *"For production workflows, prefer command hooks."*

A prompt-based `Stop` hook from the docs:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Check if all tasks are complete. If not, respond with {\"ok\": false, \"reason\": \"what remains to be done\"}."
          }
        ]
      }
    ]
  }
}
```

### Pairing a hook with a skill

A hook gives **consistency**; a skill gives **judgment**. The docs' pattern: *"Use a `PostToolUse` hook to run your linter and send the errors to Claude. To give Claude your own rules for fixing the errors, write a skill such as `/fix-lint`."* The hook makes sure errors are always seen. The skill makes sure they're fixed your team's way.

### Security: hooks run as you

*"Command hooks execute shell commands with your full user permissions."* Two consequences:

- **Workspace trust.** In an interactive session, Claude Code holds back hooks from settings files until you accept the folder's trust dialog. In a `-p` or SDK run there is no dialog, so a repository's committed hooks **run in a folder you've never trusted**. Before scripting `claude -p` over a repo you didn't write, review its `.claude/` files, or run with `--settings '{"disableAllHooks": true}'`.
- **Write hooks defensively.** The docs' best practices: validate input, always quote variables (`"$VAR"`), block `..` path traversal, use absolute paths (`"$CLAUDE_PROJECT_DIR"/...`), and skip sensitive files.

## Hands-on example

You'll turn your three Phase 0 "must never / must always" rules into three hooks. The files are in [examples/](examples/):

| File | Event | Rule it enforces |
| --- | --- | --- |
| [hooks/protect-files.sh](examples/hooks/protect-files.sh) | `PreToolUse` on `Edit\|Write` | Never edit `.env`, the lockfile, `.git/` or migrations by hand |
| (inline command) | `PostToolUse` on `Edit\|Write` | Every edited file is formatted with Prettier |
| [hooks/stop-typecheck.sh](examples/hooks/stop-typecheck.sh) | `Stop` | Claude can't finish while the typecheck fails |
| [settings.json](examples/settings.json) | — | Registers all three |

**1. Install them in your practice project.**

```bash
mkdir -p .claude/hooks
cp <playbook>/06-extending-claude-code/03-hooks/examples/hooks/*.sh .claude/hooks/
chmod +x .claude/hooks/*.sh
```

Merge the `hooks` block from [examples/settings.json](examples/settings.json) into `.claude/settings.json`. Edit `PROTECTED_PATTERNS` in `protect-files.sh` for your project.

**2. Test the scripts outside Claude first.** This is the fastest way to find bugs:

```bash
echo '{"tool_name":"Edit","tool_input":{"file_path":"/app/.env"}}' | .claude/hooks/protect-files.sh; echo "exit $?"
```

```text
Blocked: /app/.env matches protected pattern '.env'
exit 2
```

```bash
echo '{"tool_name":"Edit","tool_input":{"file_path":"/app/src/api/users.ts"}}' | .claude/hooks/protect-files.sh; echo "exit $?"
```

```text
exit 0
```

**3. Confirm Claude Code sees them.** Start `claude` (accept the trust dialog if asked) and run:

```text
/hooks
```

You should see one hook each under `PreToolUse`, `PostToolUse` and `Stop`.

**4. Trigger the block.**

```text
Add a comment to the top of .env saying "local only".
```

The edit is blocked before it runs. Claude receives `Blocked: ... matches protected pattern '.env'`. It should explain it can't edit the file rather than retry.

**5. Trigger the formatter.** Ask for a change that's badly formatted on purpose:

```text
In src/utils/format.ts add: export const greet = (name:string)=>{return 'hi '+name}
```

Open the file. With Prettier's defaults it's reformatted (spacing, double quotes). The hook shows nothing in the conversation when it succeeds.

**6. Trigger the Stop check.** Ask Claude to add a function that returns a `string` where a `number` is declared, and say "don't run the typecheck". When Claude tries to finish, the hook runs `pnpm tsc --noEmit`, exits 2, and Claude keeps working with the errors in front of it. Press `Ctrl+O` to see the hook's message in the transcript.

> **About the loop guard.** `stop-typecheck.sh` exits 0 when `stop_hook_active` is `true`, as the docs recommend. That gives Claude one extra pass to fix the errors, then lets it stop. Without the guard, Claude Code still overrides a Stop hook after it blocks **eight times in a row** with no tool call in between (raise this with `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). Choose based on how strict you want to be.

**7. Close the shell-command gap.** The `PreToolUse` hook only sees `Edit` and `Write`. Claude could still change `.env` with a shell command. The docs say so directly and recommend an `Edit` deny rule plus the sandbox ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md), [2.8](../../02-memory-and-configuration/08-sandboxing/README.md)). Add:

```json
{
  "permissions": {
    "deny": ["Edit(/.env)"]
  }
}
```

## Use cases

| Situation | Hook | Notes |
| --- | --- | --- |
| Keep formatting consistent | `PostToolUse` on `Edit\|Write` running your formatter | Silent on success |
| Protect secrets, lockfiles, generated code | `PreToolUse` on `Edit\|Write`, exit 2 | Pair with deny rules and the sandbox |
| "Done" must mean "typechecks" (or "tests pass") | `Stop` hook, exit 2 on failure | Use the `stop_hook_active` guard |
| Get pinged when Claude needs you | `Notification` with `notify-send` (Linux) | Install `libnotify-bin` if it's missing |
| Re-state key context after compaction | `SessionStart` with matcher `compact`, `echo` the reminder | stdout goes into Claude's context |
| Log every shell command for audit | `PreToolUse` or `PostToolUse` on `Bash`, append `tool_input.command` to a file | Doesn't block anything |
| Judge "are all tasks done?" | `Stop` with `type: "prompt"` | Model-judged, not a guarantee |

Linux notification hook from the docs, for `~/.claude/settings.json`:

```json
{
  "hooks": {
    "Notification": [
      {
        "matcher": "",
        "hooks": [
          { "type": "command", "command": "notify-send 'Claude Code' 'Claude Code needs your attention'" }
        ]
      }
    ]
  }
}
```

## Common mistakes

- **`exit 1` to block.** → It's a non-blocking error; the edit happens anyway. **Fix:** use `exit 2`.
- **Script not executable.** → `hook failed` or nothing happens. **Fix:** `chmod +x .claude/hooks/*.sh`.
- **Relative script path.** → "command not found" when Claude's working directory changes. **Fix:** `"\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/name.sh"`.
- **Matcher in the wrong case** (`edit|write`). → The hook never fires. **Fix:** matchers are case-sensitive: `Edit|Write`.
- **Trusting an `Edit|Write` hook to protect a file.** → A `sed -i` or `echo >` through `Bash` gets past it. **Fix:** add a deny rule and the sandbox, or also match `Bash` and check `git status --porcelain`.
- **JSON output with a stray line before it** (often from `~/.bashrc`). → Claude Code ignores the JSON, with no error. **Fix:** print only JSON; wrap profile `echo`s in `if [[ $- == *i* ]]`. Run `claude --debug` and search for `Hook output does not start with {`.
- **Broad auto-approve hooks.** → A `PermissionRequest` hook with an empty matcher approves *every* prompt. **Fix:** keep matchers as narrow as one tool.

## Senior-engineer tips

- **Every hook runs on every matching event, so keep it fast.** A 20-second `PostToolUse` hook on `Edit|Write` makes every edit take 20 seconds. Format one file, not the whole repo.
- **Fail closed for guards, open for helpers.** A protection hook that can't read its input should exit 2 (the docs' script does this). A formatter that fails should not stop Claude.
- **Silence is golden.** Hooks cost zero context *unless they print*. A `PostToolUse` hook that dumps 200 lines after every edit fills your context fast. Print only what Claude must act on.
- **Use the right layer.** Permission rules for "never run X". Hooks for "always do Y" and for checks that need logic. The sandbox for "can't touch Z at the OS level". Defense in depth means all three.
- **Commit team hooks, keep personal ones personal.** The formatter and protection hooks belong in `.claude/settings.json`. Your desktop notification belongs in `~/.claude/settings.json`.
- **Prefer `command` hooks for anything that must hold.** Use prompt hooks for soft checks where a wrong answer is cheap.

## Try it yourself

- [ ] Install the three hooks from the hands-on on your practice project. *(done when: `/hooks` lists all three and each one fires as shown in steps 4–6)*
- [ ] Add a `Notification` hook to your user settings. *(done when: you get a desktop notification while Claude waits for a permission answer)*
- [ ] Write a `/fix-lint` skill ([6.2](../02-skills/README.md)) and a `PostToolUse` hook that runs your linter on the edited file and exits 2 with the errors. *(done when: after a lint-breaking edit, Claude sees the errors and fixes them in your team's way without being asked)*
- [ ] Prove the shell-command gap, then close it. *(done when: you've seen `echo X >> .env` through Bash get past the hook alone, added the deny rule and sandbox from 2.7 and 2.8, and written down which layer now stops it. The docs say a deny rule blocks only some shell writes, so the sandbox is the layer to rely on)*

## Check your understanding

1. Your `PreToolUse` hook prints "Not allowed" and exits 1. What happens to the tool call?
2. Which permission modes can skip a hook's `deny`?
3. What's the difference between exit 0 from a `PreToolUse` hook and returning `"permissionDecision": "allow"`?
4. Why does `stop-typecheck.sh` check `stop_hook_active`?
5. You want Claude to follow your team's way of fixing lint errors every time. Is a hook enough?

<details>
<summary>Answers</summary>

1. It goes ahead. Exit 1 is a non-blocking error. Use exit 2 to block.
2. None. A hook's deny holds in every mode, including `bypassPermissions`.
3. Exit 0 means "no objection": the normal permission flow still runs and may prompt you. `"allow"` skips the prompt (deny and ask rules still apply).
4. To avoid an endless loop on errors Claude can't fix. When it's `true`, Claude is already continuing because of a Stop hook, so the script lets it stop.
5. No. A hook can make sure the errors are always seen. *How* to fix them needs judgment, so pair the hook with a skill.

</details>

## Quick reference

| Item | Meaning |
| --- | --- |
| `"hooks": { "<Event>": [ { "matcher": "...", "hooks": [ {...} ] } ] }` | Configuration shape |
| `PreToolUse` / `PostToolUse` / `Stop` / `SessionStart` / `Notification` | Most-used events |
| `"matcher": "Edit\|Write"` | Exact tool names (case-sensitive) |
| `"matcher": "mcp__github__.*"` | Regex: every tool of one MCP server |
| `"if": "Bash(git *)"` | Extra filter on tool arguments (best-effort) |
| `exit 0` / `exit 2` / other | No objection / block / non-blocking error |
| `permissionDecision`: `allow`, `ask`, `deny` | `PreToolUse` JSON output |
| `{"decision": "block", "reason": "..."}` | `Stop` / `PostToolUse` JSON output |
| `"type"`: `command`, `http`, `mcp_tool`, `prompt`, `agent` | Handler types |
| `"timeout"`, `"onFailure": "block"`, `"async": true` | Per-handler options |
| `$CLAUDE_PROJECT_DIR` | Project root, for script paths |
| `stop_hook_active` | `true` when already continuing because of a Stop hook |
| `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` | Raise the 8-blocks-in-a-row cap |
| `/hooks` | Browse configured hooks |
| `"disableAllHooks": true` | Turn hooks off |
| `claude --debug-file /tmp/claude.log`, `/debug` | Debug logging |
| `Ctrl+O` | Transcript: see what a hook did |

## Sources

**Official docs:**

- [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide.md): first hook, examples (notifications, formatting, protected files, compaction context), how hooks work, exit codes, JSON output, matchers, hook locations, prompt, agent and HTTP hooks, limitations, permission modes, troubleshooting
- [Hooks reference](https://code.claude.com/docs/en/hooks.md): event list, exit-code behavior per event, matcher rules, input fields, `PreToolUse` and `Stop` decision control, timeouts, environment variables, security considerations
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): hook vs skill, pairing a hook with a skill
- [Best practices](https://code.claude.com/docs/en/best-practices.md): the `Stop` typecheck hook (previewed in [4.2](../../04-everyday-engineering-workflow/02-best-practices-deep-dive/README.md))

**Video companion (Udemy):** 90–94

---

[⬅ Skills](../02-skills/README.md) · [⬆ Phase 6](../README.md) · [MCP servers ➡](../04-mcp/README.md)
