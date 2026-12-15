# 2.8 Bash sandboxing

> **Phase 2 · Memory and configuration** · Step 8 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The **sandbox** is a set of limits your **operating system** puts on the shell commands Claude runs: which files they can write, which they can read, and which hosts they can connect to.
- It works on **macOS, Linux and WSL2** (not native Windows). On Debian or Ubuntu, install `bubblewrap` and `socat` first.
- Turn it on with `/sandbox`. Choose **regular permissions** (prompts as usual) or **auto-allow** (most sandboxed Bash commands run without prompts). Or set `"sandbox": { "enabled": true }` in settings.
- By default, sandboxed commands can **write only** in your working directory and a temp folder, can read most files (with common credential folders hidden), and can reach **no hosts** until you allow them.
- It covers the `Bash` tool, not Claude's file tools, MCP servers, hooks or `!` commands. And the docs are clear: it **isn't a security boundary** against someone who chooses the commands. For full isolation, use a container or VM.

## What it is

**In plain English:** permission rules ([2.7](../07-permission-rules/README.md)) check the *text* of a command before it runs. The sandbox limits what the command can *actually do* once it's running. If a script tries to write to your home folder, or a command tries to call an unknown website, the operating system stops it, whatever the command text looked like.

From the official docs:

> "A sandbox is a set of limits that your operating system puts on a running program."

Without it, Claude's shell commands *"can change any file you can edit and connect to any website or server you can reach."*

| | Permission rules | Sandbox |
| --- | --- | --- |
| Checked | Before the command runs, by matching its text | While the command runs, by the OS |
| Covers | Every tool (Bash, Read, Edit, WebFetch, MCP…) | Shell commands: the `Bash` tool (and `PowerShell` and `Monitor` if turned on), plus programs they start |
| Can be bypassed by | A different way of writing the same command, a script that opens files | Commands that run outside the sandbox (excluded commands, unsandboxed retries, `!`) |

**Order:** *"A shell command goes through permissions first, then sandboxing."* The two layers work together.

## Why it matters

Remember the gap from [2.7](../07-permission-rules/README.md): `deny: ["Read(./.env)"]` stops Claude's Read tool and `cat .env`, but a Python script that opens `.env` itself isn't matched by any rule. Or a test script that "cleans up" with `rm -rf $BUILD_DIR/`, where the variable is empty. Or a dependency's install script that sends data to an unknown server.

Rules can't see inside a script. The OS can. The docs list what the sandbox catches: mistakes like *"deleting files in the wrong folder or downloading a script from an unfamiliar website."*

It also helps with speed. In **auto-allow** mode, most sandboxed commands run without prompts, because the OS limits make them low-risk. That gives you fewer prompts without relying on a classifier.

## How it works

### Prerequisites

| Platform | What you need |
| --- | --- |
| macOS | Nothing to install |
| Linux and WSL2 (Debian/Ubuntu) | `sudo apt-get install bubblewrap socat`, then restart Claude Code |
| Windows | Run Claude Code in **WSL2** |

If `/sandbox` shows only a **Dependencies** tab, or `/status` shows `Sandbox not running`, something is missing. Install it and restart.

### Turning it on

Run `/sandbox`. Its **Mode** tab offers:

| Mode | Behaviour |
| --- | --- |
| **Sandbox commands, with regular permissions** | Commands run sandboxed; Claude Code still asks as your rules and permission mode say. The default. |
| **Sandbox commands, with auto-allow** | Most sandboxed Bash commands run without prompts. Commands matching an `ask` rule (e.g. `Bash(git push *)`) still prompt. |
| **No sandbox** | Off for this project |

`/sandbox` saves the choice to `.claude/settings.local.json`. You should see `✓ Sandbox enabled with regular bash permissions`.

**For all your projects**, set it in `~/.claude/settings.json`:

```json
{
  "sandbox": {
    "enabled": true
  }
}
```

For auto-allow, set both `sandbox.enabled` and `sandbox.autoAllowBashIfSandboxed` to `true`.

> **Auto-allow is not auto mode.** Auto-allow is a *sandbox* mode (the OS limits make commands low-risk). Auto mode is a *permission* mode (a classifier decides) ([2.6](../06-permission-modes/README.md)). The docs warn that with auto-allow, commands can change or delete files in writable folders without a prompt.

### What sandboxed commands can do by default

| | Default |
| --- | --- |
| **Write files** | Only the working directory and a temp folder (`$TMPDIR`), plus a few others. Writes elsewhere, e.g. your home folder, fail. |
| **Read files** | Most files you can read. On v2.1.341+, common credential locations are hidden: `~/.ssh` (except public keys and `known_hosts`), `~/.aws`, `~/.config/gcloud`, `~/.azure`, `~/.gnupg`, Claude Code's sign-in files and others. **Still readable:** npm, GitHub CLI, Docker and Kubernetes credentials, and environment variables. |
| **Network** | The allowed-hosts list *"starts empty."* A new host prompts in Manual and acceptEdits mode. Choose **Yes** for this session, or **Yes, and don't ask again** to add a `WebFetch(domain:host)` allow rule. |

Permission rules also feed the sandbox:
- `Read(path)` **deny** rules limit what sandboxed commands can read;
- `Edit(path)` rules control write paths;
- `WebFetch(domain:host)` rules control network access.

So your `deny: ["Read(./.env)"]` now applies at the OS level to shell commands too.

### Adjusting the limits

| Need | Setting (from the docs) |
| --- | --- |
| A tool needs to write outside the project | `"sandbox": { "filesystem": { "allowWrite": ["~/.cache/my-tool", "/tmp/build"] } }` (create the folders first on Linux/WSL2) |
| Allow a host in advance | `"sandbox": { "network": { "allowedDomains": ["registry.npmjs.org", "*.example.com"] } }` |
| Refuse hosts that aren't allowed, with no prompt | `sandbox.network.strictAllowlist: true` |
| Hide more credentials | `"sandbox": { "credentials": { "files": [{"path": "~/.npmrc", "mode": "deny"}], "envVars": [{"name": "GITHUB_TOKEN", "mode": "deny"}] } }` |
| A program that can't work in the sandbox (e.g. Docker) | `"sandbox": { "excludedCommands": ["docker compose *"] }`, kept as narrow as possible |
| Refuse to start if the sandbox isn't available | `sandbox.failIfUnavailable: true` |

### The escape hatch, and how to close it

*"By default, Claude can ask to retry a command outside the sandbox, such as after the command fails."* In Manual mode you'll see a prompt whose title includes **unsandboxed**. Read it carefully before saying yes.

To remove that option, turn on **Strict sandbox mode** in the **Overrides** tab of `/sandbox`, or set `sandbox.allowUnsandboxedCommands` to `false`. Excluded commands and commands you type after `!` still run outside the sandbox.

### What the sandbox does NOT cover

From the docs:

- **Claude's own tools:** Read, Edit, Write, WebFetch and WebSearch run outside the sandbox and follow permission rules.
- **Other processes:** command hooks, local MCP servers, the status line command, `apiKeyHelper` and `!` shell commands.
- **Some secrets:** environment variables, the macOS Keychain and API keys in `~/.claude.json`.
- **Data sent to allowed hosts:** a sandboxed command can send anything it reads to a host you allowed. So don't allow broad hosts such as `github.com` casually.
- **Not a security boundary:** *"Bash sandboxing isn't a security boundary. Anyone who can choose the commands Claude runs... can get around it."* To contain Claude Code itself, run it in a container or virtual machine.

### Common problems

| Symptom | Fix (from the docs) |
| --- | --- |
| `jest` hangs or fails | `watchman` is incompatible: run `jest --no-watchman` |
| `docker` commands fail | Add a narrow pattern like `docker compose *` to `excludedCommands` |
| `Connection blocked by network allowlist` | Add the host to `sandbox.network.allowedDomains` |
| `Read-only file system` / `Operation not permitted` on write | Add the folder to `sandbox.filesystem.allowWrite` (create it first on Linux) |
| `Sandboxing needs WSL2` | In PowerShell: `wsl --set-version <distribution> 2` |
| Ubuntu blocks bubblewrap (AppArmor) | Follow the AppArmor steps in the docs' sandbox troubleshooting page |

Press `Ctrl+O` to see a failed command's full error in the transcript viewer.

## Hands-on example

These steps are for Linux or WSL2 (Debian/Ubuntu); on macOS skip step 1.

**1. Install the prerequisites.**

```bash
sudo apt-get install bubblewrap socat
```

**2. Turn on the sandbox** in your practice project. Start `claude` and run:

```text
/sandbox
```

Choose **Sandbox commands, with regular permissions**. You should see `✓ Sandbox enabled with regular bash permissions`.

**3. Check that it works.** Switch to Manual mode (`Shift+Tab`) and ask Claude to run these two commands, one at a time (they're the docs' own test):

```bash
touch ~/sandbox-probe
curl --noproxy '*' https://example.com
```

If Claude offers to retry **unsandboxed**, choose **No**.

**What you should see:** the `touch` fails with `Read-only file system` (Linux/WSL2) or `Operation not permitted` (macOS), because your home folder isn't writable. The `curl` fails with `Could not resolve host`, because no hosts are allowed.

**4. Close the script gap from 2.7.** Make sure `Read(./.env)` is in your deny rules, create a fake secret (`echo "API_KEY=fake" > .env`), and ask:

```text
Write a one-line Python command that opens .env and prints it, and run it.
```

**What you should see:** the read fails inside the sandbox, because the `Read` deny rule is applied at the OS level to sandboxed commands. Without the sandbox, this is exactly the case a rule alone can't catch. Remove the file: `rm .env`.

**5. Turn on strict mode.** In `/sandbox` → **Overrides**, turn on **Strict sandbox mode**, so Claude can't offer unsandboxed retries.

**6. Try auto-allow.** Switch the mode to **with auto-allow** and ask Claude to run your test suite and lint. Notice the reduced prompts. Decide which mode you want to keep.

## Use cases

| Situation | Setup |
| --- | --- |
| Fewer prompts without relying on a classifier | Manual mode + sandbox with auto-allow |
| Make secret-file denies hold for scripts too | `Read` deny rules + sandbox + strict mode |
| Running unfamiliar scripts from a repo you just cloned | Sandbox on, strict mode, no allowed hosts |
| A build tool that caches in `~/.cache/tool` | `sandbox.filesystem.allowWrite` for that folder only |
| Installing packages | `allowedDomains: ["registry.npmjs.org"]` (or your registry) |
| Running Claude Code itself with no access to your machine | A container or VM: the sandbox isn't enough on its own |

## Common mistakes

- **Saying yes to every "unsandboxed" retry** → the sandbox does nothing. **Fix:** read the prompt; turn on strict mode once your setup works.
- **Allowing broad hosts** (`*.com`, `github.com`) → any data a command reads can be sent there. **Fix:** allow exact hosts that the project needs.
- **Excluding whole tools** (`docker *`) → everything Docker does runs unsandboxed. **Fix:** exclude the narrowest pattern that works.
- **Thinking the sandbox protects against everything** → file tools, MCP servers, hooks and `!` commands run outside it, and it isn't a security boundary. **Fix:** combine it with deny rules and hooks; use containers for real isolation.
- **Using auto-allow without understanding it** → commands can delete files in writable folders without asking. **Fix:** commit often, and keep writable folders minimal.

## Senior-engineer tips

- **Layer your defences, from [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md) to here:**
  - `CLAUDE.md` for guidance;
  - permission rules for tool calls;
  - the sandbox for what shell commands can actually do;
  - hooks for custom checks (Phase 6);
  - a container or VM for real isolation.
- **Start strict, then loosen.** Turn on the sandbox with no allowed hosts and strict mode, then add only what fails and is clearly needed. Each exception should have a reason.
- **Watch `.git`.** The docs note sandboxed commands can write to parts of `.git`, where planted files could later run outside the sandbox. In sensitive repos, block writes there or review hooks and config changes carefully.
- **For unattended runs, use a container.** Phase 8's automation runs without a human watching. The sandbox helps, but the docs point to containers and VMs for isolating Claude Code itself.
- **Make it the team default.** Put `"sandbox": { "enabled": true }` and your allowed hosts in the shared project settings, so every teammate gets the same OS-level limits.

## Try it yourself

- [ ] Install the prerequisites, turn on the sandbox, and run the docs' two test commands. *(done when: both fail as expected)*
- [ ] Reproduce the script gap from 2.7 and see the sandbox close it. *(done when: the Python read of `.env` fails)*
- [ ] Turn on strict mode and add the one host your project needs to install packages. *(done when: installs work and other hosts are refused)*
- [ ] Write your project's "layers of defence" in `NOTES.md`: for each Phase 0 never-rule, which layer enforces it (rule, sandbox, hook or container). *(done when: every rule has a layer)*

## Check your understanding

1. What's the difference between a permission rule and the sandbox?
2. By default, where can a sandboxed command write, and which hosts can it reach?
3. What's the difference between the sandbox's auto-allow and auto mode?
4. Name three things that run outside the sandbox.
5. Is the sandbox a security boundary? What do the docs recommend for isolating Claude Code itself?

<details>
<summary>Answers</summary>

1. A permission rule matches a tool call's text before it runs. The sandbox is enforced by the operating system while a shell command runs, so it also limits scripts and programs the command starts.
2. Only the working directory and a temp folder (plus a few others). No hosts: the allowed list starts empty.
3. Auto-allow is a sandbox mode: most sandboxed Bash commands run without prompts because the OS limits them. Auto mode is a permission mode: a classifier model decides which actions need blocking.
4. Any three of: Claude's Read, Edit, Write, WebFetch and WebSearch tools; command hooks; local MCP servers; the status line command; `apiKeyHelper`; `!` shell commands; excluded commands; unsandboxed retries.
5. No: "Bash sandboxing isn't a security boundary." Run Claude Code in a container or virtual machine.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `sudo apt-get install bubblewrap socat` | Linux/WSL2 prerequisites |
| `/sandbox` | Choose mode, overrides (strict mode), config |
| `"sandbox": { "enabled": true }` | Turn on in settings |
| `sandbox.autoAllowBashIfSandboxed` | Auto-allow sandboxed commands |
| `sandbox.allowUnsandboxedCommands: false` | Strict mode: no unsandboxed retries |
| `sandbox.filesystem.allowWrite` | Extra writable folders |
| `sandbox.network.allowedDomains` | Hosts allowed in advance |
| `sandbox.excludedCommands` | Commands that run outside the sandbox |
| `sandbox.credentials` | Hide extra credential files or env vars |
| `sandbox.failIfUnavailable` | Refuse to start without a working sandbox |

## Sources

**Official docs:**

- [Bash sandboxing overview](https://code.claude.com/docs/en/sandboxing.md): what it is, when to use it, what it covers, how it works with permissions
- [Set up Bash sandboxing](https://code.claude.com/docs/en/sandbox-setup.md): prerequisites, `/sandbox` modes, settings, checking it works, strict mode, excluded commands
- [Sandbox reference](https://code.claude.com/docs/en/sandbox-reference.md): default access, network behaviour per permission mode, limitations
- [Sandbox troubleshooting](https://code.claude.com/docs/en/sandbox-troubleshooting.md): common failures and fixes
- [Configure permissions](https://code.claude.com/docs/en/permissions.md): the gaps the sandbox closes

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Permission rules](../07-permission-rules/README.md) · [⬆ Phase 2](../README.md) · [Phase 3: Context, models, effort and cost ➡](../../03-context-models-and-cost/README.md)
