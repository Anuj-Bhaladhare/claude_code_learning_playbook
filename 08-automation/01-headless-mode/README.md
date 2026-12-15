# 8.1 Headless mode

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **`claude -p "<prompt>"`** (`--print`) runs Claude Code **once, without the interactive interface**, and exits. Exit code `0` means success, non-zero means failure. This is how Claude Code runs in scripts, git hooks and CI.
- **Output:** `--output-format text` (default), `json` (one object with `result`, `session_id`, `total_cost_usd`...), or `stream-json` (one event per line). Add `--json-schema` to get validated `structured_output`.
- **Permissions:** nobody is there to answer prompts. Pre-approve tools with `--allowedTools`, and set a baseline with `--permission-mode` (`dontAsk` for locked-down runs). In a Manual-mode `-p` run, anything that needs approval is **denied**.
- **Caps:** `--max-turns <n>` and `--max-budget-usd <amount>` (print mode only) stop a run that goes wrong. Ask for a final `OK` or `FAIL` line so your script can check the result.
- **`--bare`** skips hooks, skills, MCP servers, auto memory and `CLAUDE.md`, and starts faster. It's recommended for scripted calls that don't need hooks. **It doesn't use your Pro sign-in**: set `ANTHROPIC_API_KEY`.

## What it is

In plain words: so far, every session had you at the keyboard. Headless mode is Claude Code as a command-line tool: give it a prompt, it does the work, prints the result and exits. No questions back, no permission prompts on screen.

The docs: *"To run Claude Code in non-interactive mode, pass `-p` with your prompt and the CLI options you need."*

```bash
claude -p "Find and fix the bug in auth.py" --allowedTools "Read,Edit,Bash"
```

It's the foundation of everything in this phase: scheduled jobs, GitHub Actions ([8.4](../04-github-actions/README.md)) and the Agent SDK ([8.5](../05-agent-sdk/README.md)) all run Claude Code non-interactively.

Terms:

- **Print mode:** another name for `-p` mode. Several flags work only here.
- **Turn:** one round of Claude responding, including its tool calls.
- **Unattended run:** a run nobody watches as it happens. Step [8.6](../06-unattended-run-safety/README.md) covers how to make these safe.

## Why it matters

Some work is the same small task repeated: add JSDoc to 80 files, migrate 40 call sites to a new logger, summarize each failing CI log. Doing it in one interactive session fills the context and drifts by file 30. Doing it by hand takes a day.

A headless loop runs one fresh, small Claude call per file, each with the same prompt, the same tool limits and the same caps. Each call reports `OK` or `FAIL`, and you review one `git diff` at the end. The docs' advice for this pattern: *"Try it on three files first, see what goes wrong, fix the prompt, then run the rest."*

## How it works

### Input

```bash
claude -p "What does the auth module do?"                       # prompt as an argument
cat build-error.txt | claude -p 'concisely explain the root cause of this build error' > output.txt
```

`-p` reads **stdin** too, so you can pipe logs or diffs in (capped at 10 MB; for more, write a file and name it in the prompt). User-invoked skills work: start the prompt with `/skill-name`. Built-in interactive commands such as `/login` don't.

### Output formats

| `--output-format` | You get | Use for |
| --- | --- | --- |
| `text` (default) | Plain text | Reading, piping into a file |
| `json` | One JSON object: `result`, `session_id`, `total_cost_usd`, usage and more | Scripts that check the result or cost |
| `stream-json` | Newline-delimited JSON events as they happen (add `--verbose`) | Live progress, long runs |

```bash
claude -p "Summarize this project" --output-format json | jq -r '.result'
```

**Structured output:** add `--json-schema` and read `structured_output`:

```bash
claude -p "Extract the main function names from auth.py" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"functions":{"type":"array","items":{"type":"string"}}},"required":["functions"]}'
```

If Claude declines or fails, the response has **no** `structured_output` field. Check that it's there before using it.

**Cost:** with `json`, `total_cost_usd` tells you what the run cost. The docs call it a client-side estimate that *"can differ from your actual bill"*.

### Permissions for unattended runs

There's no one to click "Allow", so decide up front.

| Flag | Effect |
| --- | --- |
| `--allowedTools "Read,Edit,Bash(git commit *)"` | These run without prompting. Uses permission-rule syntax ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)) |
| `--disallowedTools "Edit"` | Deny rules; a bare tool name removes the tool |
| `--permission-mode dontAsk` | Denies every call that would prompt. Reads and the read-only command set still run, plus anything in `--allowedTools`. *"Useful for locked-down CI runs."* |
| `--permission-mode acceptEdits` | Edits and common file commands (`mkdir`, `mv`, `cp`) run; other shell commands still need allow rules |
| `--permission-mode auto` | A classifier reviews actions instead of you; a blocked action is denied and the run carries on |
| `--permission-prompts none` | Nobody answers prompts: deny them instead of waiting on a permission host (v2.1.259+) |

What happens by default: *"With Claude Code v2.1.302 or later, `claude -p` runs start in Manual mode when nothing sets a permission mode."* In Manual mode, a call that needs approval is denied unless something approves it.

A detail worth knowing: in `Bash(git commit *)`, the space before `*` matters. Without it, `Bash(git commit*)` would also match `git commit-tree`.

### Caps

| Flag | Stops the run when | Notes |
| --- | --- | --- |
| `--max-turns <n>` | It reaches `n` turns | Print mode only; no limit by default. The run exits with an error |
| `--max-budget-usd <amount>` | Estimated spend reaches the amount | Print mode only. Spend can pass the cap, so leave headroom. Subagent spend counts |

Without caps, a confused run can loop until it hits your plan limit. Always set at least `--max-turns` in a script.

### Bare mode

```bash
claude --bare -p "Summarize README.md" --allowedTools "Read"
```

`--bare` skips *"auto-discovery of your hooks, skills, custom commands, subagents, MCP servers, auto memory, and CLAUDE.md"*. Settings files and their permission rules still load. Pass what the run needs explicitly:

| To load | Use |
| --- | --- |
| Extra instructions | `--append-system-prompt`, `--append-system-prompt-file` |
| Settings | `--settings <file-or-json>` |
| MCP servers | `--mcp-config <file-or-json>` |
| Custom agents | `--agents <file-or-json>` |
| A plugin | `--plugin-dir <path>` |

Two things to know:

- **Authentication:** bare mode *"doesn't use your claude.ai login, your Console login, or the `CLAUDE_CODE_OAUTH_TOKEN` variable"*. Set `ANTHROPIC_API_KEY` (from the Claude Console; this is API billing, not your Pro plan) or an `apiKeyHelper`.
- **Hooks don't run** in bare mode, even ones you pass with `--settings`. Don't use `--bare` for a run that relies on hooks.

The docs say `--bare` *"is the recommended mode for scripted and SDK calls that don't need hooks, and will become the default for `-p` in a future release."* Without `--bare`, `-p` uses your normal sign-in, so it draws on your Pro plan.

### Workspace trust: a warning

*"If you omit `--bare`, `claude -p` runs the hooks in a project's `.claude/settings.json` and connects the MCP servers in its `.mcp.json`, even in a folder you've never trusted. You see no workspace trust dialog and no per-server approval prompt."* Before scripting `claude -p` over a repository you didn't write, read its `.claude/` folder and `.mcp.json`, or use `--bare`.

### Continuing a conversation

```bash
session_id=$(claude -p "Start a review" --output-format json | jq -r '.session_id')
claude -p "Continue that review" --resume "$session_id"
```

`--continue` picks up the most recent conversation. With `--resume`, `total_cost_usd` reports the whole conversation's total.

### Adding instructions

```bash
gh pr diff "$1" | claude -p \
  --append-system-prompt "You are a security engineer. Review for vulnerabilities." \
  --output-format json
```

`--append-system-prompt` keeps Claude Code's default behavior and adds to it. `--system-prompt` replaces it entirely.

## Hands-on example

The syllabus exercise: add JSDoc to files with a headless loop, 3 files first, then the folder. The script is [examples/add-jsdoc.sh](examples/add-jsdoc.sh). It's based on the docs' loop, with three additions: it reads the file list safely, saves each run's JSON to `.claude-runs/`, and gives `claude` an empty stdin (`< /dev/null`). Without that, `claude -p` would read the rest of the file list from stdin and the loop would stop after one file.

**1. Prepare.** On a clean branch of your practice project:

```bash
git switch -c chore/jsdoc
cp <playbook>/08-automation/01-headless-mode/examples/add-jsdoc.sh .
echo ".claude-runs/" >> .gitignore
```

**2. Three files first:**

```bash
git ls-files 'src/utils/*.ts' | head -3 > files.txt
./add-jsdoc.sh files.txt
```

```text
OK    src/utils/date.ts  ($0.04)
OK    src/utils/format.ts  ($0.03)
FAIL  src/utils/money.ts  (exit 1, see .claude-runs/src_utils_money.ts.json)
---
2 OK, 1 FAIL. Review the changes with: git diff
```

(Your costs and results will differ.)

**3. Review.** Run `git diff`. Are the comments useful? Did anything other than comments change? For a `FAIL`, read its JSON file: `jq -r .result .claude-runs/src_utils_money.ts.json`. A run that hit `--max-turns` exits with an error.

**4. Fix the prompt, not the files.** If the comments are too long, or Claude touched code, tighten the prompt in the script and run the 3 files again (`git checkout -- src/` first).

**5. The rest:**

```bash
git ls-files 'src/*.ts' > files.txt   # git's * also matches subfolders
./add-jsdoc.sh files.txt
```

Review the whole `git diff`, run your tests and typecheck, commit, and open a PR as usual ([Phase 5](../../05-review-prs-and-security/README.md)).

**Note on billing.** This script doesn't use `--bare`, so it runs on your normal sign-in (your Pro plan) and loads your `CLAUDE.md`. If you'd rather use an API key (for example in CI), add `--bare` and set `ANTHROPIC_API_KEY`.

## Use cases

| Situation | Command shape |
| --- | --- |
| The same small change in many files | A loop over files with `--allowedTools`, `dontAsk`, `--max-turns`, OK/FAIL |
| Explain a build error | `cat error.log \| claude -p "explain the root cause"` |
| A typo or style linter in `package.json` | `git diff main \| claude -p "you are a typo linter..."` |
| Pull data out of code for another tool | `--output-format json --json-schema '...'`, read `structured_output` |
| Review a PR in a script | `gh pr diff 123 \| claude -p --append-system-prompt "..."` |
| A CI job | `claude --bare -p ...` with `ANTHROPIC_API_KEY` from a secret |

## Common mistakes

- **No caps.** → A run that misunderstands the task loops until it hits your plan limit. **Fix:** always `--max-turns`; add `--max-budget-usd` with an API key.
- **Forgetting `--allowedTools`.** → In Manual mode the run is denied every edit and "finishes" having done nothing. **Fix:** pre-approve exactly the tools the task needs.
- **`claude -p` inside `while read`** without redirecting stdin. → It reads the rest of the list as input; only the first file is processed. **Fix:** `< /dev/null`.
- **`--bare` with no API key.** → An authentication error: bare mode doesn't use your sign-in. **Fix:** set `ANTHROPIC_API_KEY`, or drop `--bare`.
- **Trusting "OK" without looking.** → The model said OK; that's a claim, not a check. **Fix:** review `git diff` and run tests; for real checks, see 8.6.
- **Running over the whole repo first.** → 200 runs with a prompt that has a flaw. **Fix:** 3 files, review, fix the prompt, then the rest.
- **Scripting `-p` over an untrusted repo.** → Its hooks and MCP servers run without a trust prompt. **Fix:** read `.claude/` first, or use `--bare`.

## Senior-engineer tips

- **One file per call.** Small, independent runs fail independently and keep each context small. One giant call over 80 files drifts.
- **Make the result machine-checkable.** "Reply with exactly OK or FAIL on the last line" or a `--json-schema` turns Claude's answer into something `if` can test.
- **Prefer allowlists to modes.** `--allowedTools "Read,Edit"` with `dontAsk` says exactly what the run may do. A broad mode says what it may *not*.
- **Log everything.** Save each run's JSON. When something looks wrong next week, the log shows what Claude did and what it cost.
- **Do it on a branch.** Unattended edits belong on a branch you review, never directly on `main`.

## Try it yourself

- [ ] Run the JSDoc loop on 3 files, review, fix the prompt, then run it on a whole folder. *(done when: the PR is open, and you can say what you changed in the prompt after the first 3)*
- [ ] Write one `--json-schema` call that extracts something useful from your code (for example, every API route and its HTTP method). *(done when: `jq .structured_output` prints valid data)*
- [ ] Add a `claude -p` typo-linter script to `package.json` that reads `git diff main`. *(done when: `pnpm run lint:claude` reports a typo you planted)*
- [ ] Run one call with `--bare` and an API key, and one without, on the same prompt. *(done when: you can explain what loaded differently and which one billed your Pro plan)*

## Check your understanding

1. A `claude -p` run with no `--allowedTools` and no `--permission-mode` tries to edit a file. What happens on a current version?
2. What's the difference between `--max-turns` and `--max-budget-usd`?
3. Why does `--bare` need `ANTHROPIC_API_KEY`?
4. Your loop processes only the first file in the list. What's the likely cause?
5. When is running `claude -p` in an unfamiliar repository risky?

<details>
<summary>Answers</summary>

1. The run starts in Manual mode, and a call that needs approval is denied, because nothing approves it.
2. `--max-turns` caps the number of agentic turns. `--max-budget-usd` stops the run when estimated spend reaches the amount. Both work in print mode only.
3. Bare mode doesn't use your claude.ai or Console login, or `CLAUDE_CODE_OAUTH_TOKEN`. It needs an API key (or `apiKeyHelper`, or cloud provider credentials).
4. `claude -p` read the rest of the list from stdin. Redirect its input: `< /dev/null`.
5. Without `--bare`, `-p` runs the repo's hooks and connects its `.mcp.json` servers with no trust dialog or approval prompt.

</details>

## Quick reference

| Flag or command | Purpose |
| --- | --- |
| `claude -p "<prompt>"` | Run once, non-interactively |
| `--output-format text\|json\|stream-json` | Output shape (`--verbose` for stream-json) |
| `--json-schema '<schema>'` | Validated `structured_output` |
| `--allowedTools "Read,Edit"` / `--disallowedTools` | Pre-approve / deny tools |
| `--permission-mode dontAsk\|acceptEdits\|auto` | Baseline for the run |
| `--permission-prompts none` | Deny instead of waiting on a permission host |
| `--max-turns <n>` | Turn cap (print mode) |
| `--max-budget-usd <amount>` | Spend cap (print mode) |
| `--bare` | Skip hooks, skills, MCP, memory, `CLAUDE.md`; needs `ANTHROPIC_API_KEY` |
| `--append-system-prompt "<text>"` | Add instructions |
| `--continue`, `--resume <session-id>` | Continue a conversation |
| `jq -r '.result'`, `.session_id`, `.total_cost_usd` | Read JSON output |

## Sources

**Official docs:**

- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md): `-p`, exit codes, bare mode, workspace trust warning, output formats, structured output, `--allowedTools`, permission modes, `--permission-prompts`, continuing conversations, system prompt flags, stdin, recipes, cost reporting
- [CLI reference](https://code.claude.com/docs/en/cli-reference.md): `--max-turns`, `--max-budget-usd`, `--permission-mode`, `--disallowedTools`, `--bare`
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Run Claude from a script" and the per-file loop

**Video companion (Udemy):** 110

---

[⬅ Phase 8 overview](../README.md) · [⬆ Phase 8](../README.md) · [/loop and local scheduling ➡](../02-loop-and-local-scheduling/README.md)
