# 1.1 Install and sign in

> **Phase 1 · Install, interfaces and sessions** · Step 1 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Install with the **native installer** (recommended): `curl -fsSL https://claude.ai/install.sh | bash` on macOS, Linux and WSL. It updates itself in the background.
- Check it worked with `claude --version`. It should print a version number followed by `(Claude Code)`.
- Run `claude` inside a project folder. On first use it opens your browser to log in. With a Pro, Max, Ultra, Team or Enterprise plan, sign in with your **claude.ai account**.
- An `ANTHROPIC_API_KEY` in your environment **takes priority over your subscription** once you approve it. If you mean to use your plan, don't have one set.
- `/status` shows which sign-in method is active. `/login` switches account; `/logout` signs out.

## What it is

**In plain English:** this step gets Claude Code onto your machine and connects it to an account, so it knows who is using it and whose plan to charge.

Three things happen:

1. **Install:** a `claude` program is placed on your machine and added to your `PATH`.
2. **Sign in (authentication):** Claude Code gets a credential that lets it call Claude models on your behalf.
3. **First session:** you start `claude` in a project and send your first prompts.

**Key terms:**

| Term | Meaning |
| --- | --- |
| **Native install** | The installer Anthropic recommends. It puts the binary at `~/.local/bin/claude` (macOS/Linux) and updates itself automatically. |
| **Subscription** | A Claude plan (Pro, Max, Ultra, Team or Enterprise) that you sign into with your claude.ai account. This playbook assumes one. |
| **Claude Console** | Anthropic's developer platform, with "API access with pre-paid credits": API-based billing that is separate from a subscription. |
| **API key** | A secret string for the Claude API, usually set as `ANTHROPIC_API_KEY`. It bills through the Console, not your plan. |

## Why it matters

Installing looks like a five-minute chore, and usually it is. But two small mistakes here cause confusing problems for weeks:

- **The wrong credential.** You have a Pro plan, but months ago you exported `ANTHROPIC_API_KEY` in your `~/.bashrc` for a side project. Claude Code asks once whether to use the key, you press Enter without reading, and from then on your usage goes to that API account instead of your plan. Or the key belongs to an expired organization, and requests fail with errors that look like an outage.
- **Two installs.** An old npm install and a new native install both exist. `claude` runs whichever comes first on your `PATH`, which may be the outdated one, and features from the docs "don't exist".

Getting a clean install and knowing *exactly* which account you're using saves you from both.

## How it works

### Before you start

From the Quickstart, you need:

- A terminal.
- A code project to work with. Use your practice project, or the [`loop-demo`](../../00-how-claude-code-works/02-the-agentic-loop/examples/loop-demo/) from Phase 0.
- A Claude subscription (Pro, Max, Ultra, Team or Enterprise), a Claude Console account, or access through a supported cloud provider.

On native Windows, the docs recommend Git for Windows so Claude Code can use the `Bash` tool. Without it, Claude Code uses PowerShell instead. WSL doesn't need it.

### Install options

| Method | Command | Updates |
| --- | --- | --- |
| **Native (recommended)**, macOS / Linux / WSL | `curl -fsSL https://claude.ai/install.sh \| bash` | Automatic, in the background |
| **Native**, Windows PowerShell | `irm https://claude.ai/install.ps1 \| iex` | Automatic |
| **Native**, Windows CMD | `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` | Automatic |
| **Homebrew** (macOS) | `brew install --cask claude-code` | Manual: `brew upgrade claude-code` |
| **WinGet** (Windows) | `winget install Anthropic.ClaudeCode` | Manual: `winget upgrade Anthropic.ClaudeCode` |

Linux package managers (apt, dnf, apk) are also supported. See the docs' advanced setup page for those commands.

Homebrew has two casks: `claude-code` tracks the **stable** channel, which is "typically about a week behind", and `claude-code@latest` tracks the **latest** channel.

**Which should you pick?** Use the native installer unless your company requires a package manager. Automatic updates matter: Claude Code ships changes almost every week, and this playbook assumes a recent version.

### What happens when you sign in

The first time you run `claude`, it opens a browser window to log in.

```mermaid
sequenceDiagram
    participant You
    participant CLI as claude (terminal)
    participant Browser
    You->>CLI: claude
    CLI->>Browser: opens the login page
    You->>Browser: sign in with your claude.ai account
    Browser-->>CLI: sends back a credential (or shows a code to paste)
    CLI->>You: "Login successful", press Enter to continue
```

Details from the Authentication docs:

- If the browser doesn't open, **press `c`** to copy the login URL, then paste it into a browser. This is useful over SSH or in WSL.
- If the browser shows a code instead of redirecting, paste it at the `Paste code here if prompted` prompt.
- When it works, the terminal shows `Login successful` and asks you to press `Enter`.

**Which account type to choose:**

| You have | Sign in with |
| --- | --- |
| Pro, Max or Ultra | Your claude.ai account (**the path this playbook uses**) |
| Team or Enterprise | The claude.ai account your admin invited |
| Claude Console | Console credentials (API-based billing) |
| Bedrock, Google Cloud, Microsoft Foundry | Provider environment variables, or "3rd-party platform" at the login prompt |

### Where credentials live

| OS | Location |
| --- | --- |
| macOS | The encrypted macOS Keychain (falls back to `~/.claude/.credentials.json` if the Keychain is locked, e.g. over SSH) |
| Linux | `~/.claude/.credentials.json`, file mode `0600` |
| Windows | `%USERPROFILE%\.claude\.credentials.json` |

Treat that file like a password: never commit it or copy it to another machine. The troubleshooting docs list "a copied `.credentials.json` from another machine" as a cause of login errors.

### Which credential wins

You can have several credentials at once. Claude Code uses **the first one it finds** in this order (simplified from the Authentication docs):

1. Cloud provider credentials, when `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX` or `CLAUDE_CODE_USE_FOUNDRY` is set
2. `ANTHROPIC_AUTH_TOKEN`
3. `ANTHROPIC_API_KEY`
4. An `apiKeyHelper` script
5. `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`)
6. An Anthropic profile named in `ANTHROPIC_PROFILE`
7. **Your subscription login from `/login`**: "the default for Claude Pro, Max, Ultra, Team, and Enterprise users"

Your subscription is **last**. The docs: *"If you have an active Claude subscription but also have `ANTHROPIC_API_KEY` set in your environment, Claude Code uses the API key once you approve it."* In interactive mode you're asked once, and the choice is remembered (you can change it later with the "Use custom API key" toggle in `/config`). In non-interactive mode (`claude -p`), the key is always used when present.

To fall back to your subscription: `unset ANTHROPIC_API_KEY`, then check `/status`.

### Switching and signing out

| Want to | Do |
| --- | --- |
| See which account and method are active | `/status` |
| Switch account or re-authenticate | `/login` inside a session |
| Sign out | `/logout` (it also resets first-launch setup, so the next `claude` walks you through login again) |
| Sign in from the shell before starting a session | `claude auth login` |
| Keep separate work and personal accounts | A different `CLAUDE_CONFIG_DIR` per account, e.g. `alias claude-work='CLAUDE_CONFIG_DIR=~/.claude-work claude'` |

## Hands-on example

These commands are for **macOS, Linux or WSL**. On Windows, use the PowerShell command from the table above.

**1. Check for an API key that would override your plan.**

```bash
echo "${ANTHROPIC_API_KEY:+ANTHROPIC_API_KEY is set}"
```

If it prints `ANTHROPIC_API_KEY is set` and you want to use your subscription, run `unset ANTHROPIC_API_KEY` and remove the export from your shell config (`~/.bashrc`, `~/.zshrc`).

**2. Install.**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

The installer shows no progress while it downloads. Wait for it to finish.

**3. Open a new terminal and verify.**

```bash
claude --version
```

```text
<a version number> (Claude Code)
```

If you get `command not found: claude`, see "Common mistakes" below.

**4. Start your first session in a real project.**

```bash
cd ~/code/your-practice-project
claude
```

Your browser opens. Sign in with your claude.ai account, return to the terminal, and press `Enter` at `Login successful`. The prompt area shows the version, the current model and your working directory.

**5. Confirm which account you're using.**

```text
/status
```

**What you should see:** your account and sign-in method. Make sure it's your subscription, not an API key.

**6. Ask your first questions** (prompts from the Quickstart):

```text
what does this project do?
```

```text
where is the main entry point?
```

The Quickstart notes: *"Claude Code reads your project files as needed. You don't have to manually add context."*

**7. Make a first, safe change.** First make sure the project is a git repo with a clean working tree (`git status`), so you can see and undo the change. Then:

```text
add a hello world function to the main file
```

If Claude asks before editing, choose **Yes**. Check the result with `git diff`, then remove it with `git checkout .`. Step [1.6](../06-checkpointing-and-rewind/README.md) covers undoing changes from inside Claude Code.

## Use cases

| Situation | What to do |
| --- | --- |
| Personal laptop with a Pro plan | Native install, sign in with claude.ai, no API key in your environment |
| Work laptop with a Team or Enterprise plan | Sign in with the account your admin invited; follow your company's install policy |
| A remote server over SSH, or WSL | Native install; at login, press `c` to copy the URL and sign in from your local browser |
| Work and personal accounts on one machine | One `CLAUDE_CONFIG_DIR` per account, with a shell alias for each |
| You also build apps on the Claude API | Keep `ANTHROPIC_API_KEY` out of the shell you run `claude` in, or decline it when asked |

## Common mistakes

- **`command not found: claude` after installing** → the terminal was opened before install, or `~/.local/bin` isn't on your `PATH`. **Fix:** open a new terminal. If it still fails, add it to your shell config, e.g. for Bash on Linux: `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc` (Zsh: use `~/.zshrc`).
- **An API key silently taking over** → usage goes to the wrong account, or requests fail if the key's organization is disabled. **Fix:** `unset ANTHROPIC_API_KEY`, then confirm with `/status`.
- **Several installs fighting** → an old version runs instead of the new one. **Fix:** `which -a claude` lists every `claude` on your `PATH`; remove the extras (e.g. `npm uninstall -g @anthropic-ai/claude-code` for an old npm install).
- **Assuming the VS Code extension installed the CLI** → it didn't. The docs: the extension's copy of Claude Code "doesn't add the `claude` command to your terminal." **Fix:** run the native installer too.
- **Install command fails on Windows** → `The token '&&' is not a valid statement separator` means you're in PowerShell (use the PowerShell command); `'irm' is not recognized` means you're in CMD (use the CMD command).

## Senior-engineer tips

- **Know your billing path before you start.** Run `/status` in your first session and whenever something feels off. "Which credential is this using?" is the first question when you debug a login or usage problem.
- **Keep API keys out of your global shell config.** Put them in a project-specific environment (a `.env` loaded only for that project), so they can't take over your Claude Code sessions.
- **Prefer automatic updates.** The native installer keeps you current. With Homebrew or WinGet, update weekly, or you'll read about features you don't have.
- **Use a separate config dir for client or employer work.** `CLAUDE_CONFIG_DIR` keeps credentials, settings and history apart. That's cleaner than signing in and out.
- **First prompts in a new repo should be read-only.** Ask what the project does before asking for changes. It shows you how well Claude understands the code before it touches anything.

## Try it yourself

- [ ] Install Claude Code and run `claude --version`. *(done when: it prints a version followed by `(Claude Code)`)*
- [ ] Sign in with your subscription and run `/status`. *(done when: you've confirmed the active method is your subscription, not an API key)*
- [ ] In your practice project, ask the three Quickstart questions: what it does, what technologies it uses, and where the main entry point is. *(done when: you've checked each answer against what you know)*
- [ ] Make the "hello world" change, inspect it with `git diff`, and revert it. *(done when: `git status` is clean again)*

## Check your understanding

1. Which install method does the documentation recommend, and what's its main advantage?
2. You have a Max plan, and `ANTHROPIC_API_KEY` is exported in your `~/.zshrc`. You approved the key when Claude Code asked. Which credential is used?
3. Your browser didn't open during login over SSH. What do you do?
4. Where are your credentials stored on Linux?
5. How do you check which sign-in method is active in a session?

<details>
<summary>Answers</summary>

1. The native installer. It updates itself automatically in the background, while Homebrew and WinGet installs must be upgraded by hand.
2. The API key. It comes before subscription login in the order of precedence, and you approved it. Run `unset ANTHROPIC_API_KEY` (and remove the export) to fall back to your plan.
3. Press `c` to copy the login URL, open it in a local browser, and paste the code back at the `Paste code here if prompted` prompt.
4. `~/.claude/.credentials.json`, with file mode `0600`.
5. Run `/status`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `curl -fsSL https://claude.ai/install.sh \| bash` | Native install (macOS, Linux, WSL) |
| `claude --version` | Check the install |
| `claude update` | Update Claude Code |
| `claude doctor` | Diagnose installation problems from your shell |
| `claude` | Start a session (log in on first use) |
| `claude auth login` | Sign in from the shell |
| `/login` / `/logout` | Switch account / sign out |
| `/status` | Show the active account and sign-in method |
| `which -a claude` | Find duplicate installs |
| `~/.local/bin/claude` | Native binary location (macOS, Linux) |
| `ANTHROPIC_API_KEY` | API key; overrides your subscription once approved |
| `CLAUDE_CONFIG_DIR` | Use a separate config and credential directory |

## Sources

**Official docs:**

- [Quickstart](https://code.claude.com/docs/en/quickstart.md): prerequisites, install, first session, first questions and change
- [Authentication](https://code.claude.com/docs/en/authentication.md): login flow, account types, credential storage, precedence, `/logout`, `CLAUDE_CONFIG_DIR`
- [Troubleshoot installation and login](https://code.claude.com/docs/en/troubleshoot-install.md): `PATH` fixes, conflicting installs, `claude doctor`
- [VS Code settings](https://code.claude.com/docs/en/vs-code-settings.md): the extension doesn't add `claude` to your terminal

**Video companion (Udemy):** lecture 70 (Setup and Installation). Lecture 71 (API key) is optional; this playbook uses a subscription.

---

[⬅ Phase 1 overview](../README.md) · [⬆ Phase 1](../README.md) · [VS Code and the desktop app ➡](../02-vs-code-and-desktop/README.md)
