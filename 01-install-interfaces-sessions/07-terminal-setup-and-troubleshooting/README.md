# 1.7 Terminal setup and troubleshooting

> **Phase 1 · Install, interfaces and sessions** · Step 7 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Run `/terminal-setup` once if you use VS Code, Cursor, Zed or an older Alacritty. It installs a `Shift+Enter` keybinding for new lines. Many terminals (Ghostty, Kitty, iTerm2, WezTerm, Warp, Windows Terminal 1.25+) need no setup.
- `Ctrl+J`, or `\` followed by `Enter`, inserts a new line in **every** terminal, including gnome-terminal and JetBrains terminals, where `Shift+Enter` isn't available.
- On macOS, set **Option as Meta** in your terminal so `Option`/`Alt` shortcuts work. In tmux, add four lines to `~/.tmux.conf`.
- When something's wrong, run **`/doctor`** inside a session (a checkup that proposes fixes) or **`claude doctor`** from your shell (installation diagnostics).
- Most install and login problems have a known fix: `PATH` for "command not found", `/logout` and log in again for login failures, `claude update` for a failed auto-update.

## What it is

**In plain English:** Claude Code runs inside your terminal, so your terminal's settings affect how it behaves: whether `Shift+Enter` makes a new line, whether `Option` shortcuts work on a Mac, whether you hear a sound when Claude needs you. This step sets those up once, and gives you a short troubleshooting playbook for the problems people actually hit.

| Term | Meaning |
| --- | --- |
| **Keybinding** | A key combination mapped to an action, e.g. `Shift+Enter` → new line |
| **Option as Meta** | A macOS terminal setting that lets the `Option` key act as `Alt`/`Meta`, which many shortcuts need |
| **Renderer** | How Claude Code draws its interface: **classic** or **fullscreen** (flicker-free) |
| **`/doctor`** | A bundled skill that checks your setup and proposes fixes, applied only after you confirm |
| **`claude doctor`** | The shell command for installation diagnostics |

## Why it matters

These are small annoyances that wear you down every day: a prompt sent by accident when you meant to add a new line, `Alt+P` typing a strange character instead of switching models, a long task finishing silently while you're in another window, Claude asking for approval while you wait for it.

And when something breaks (`command not found`, a login loop, a red "Auto-update failed" line), the time lost is rarely in the fix. It's in finding it. Ten minutes of setup and a known troubleshooting path save hours over the coming weeks.

## How it works

### New lines in your prompt

`Enter` sends. How you get a new line depends on your terminal (from the docs):

| Terminal | `Shift+Enter` for a new line |
| --- | --- |
| Ghostty, Kitty, iTerm2, WezTerm, Warp, Windows Terminal 1.25 or later | Works without setup |
| Other terminals with the kitty keyboard protocol (e.g. foot, Alacritty 0.16+) | Works without setup (Claude Code v2.1.269+) |
| VS Code, Cursor, Devin Desktop, Alacritty before 0.16, Zed | Run `/terminal-setup` once |
| gnome-terminal, Windows Terminal before 1.25, JetBrains IDEs | Not available: use `Ctrl+J` or `\` then `Enter` |

**`/terminal-setup`** *"writes a Shift+Enter keybinding into the terminal's configuration file."* Run it in the host terminal, not inside tmux or screen. For VS Code, Cursor and Devin Desktop it also changes two terminal settings: it sets `terminal.integrated.gpuAcceleration` to `"off"` and adjusts the mouse-wheel scroll sensitivity. In Apple Terminal it turns off the audible bell instead, and in iTerm2 it turns on clipboard access so `/copy` works.

### macOS: Option as Meta

Many shortcuts (`Alt+P` to switch model, `Alt+B`/`Alt+F` to move by word) need `Option` to act as Meta:

| Terminal | Setting |
| --- | --- |
| Apple Terminal | Settings → Profiles → Keyboard → check **"Use Option as Meta Key"** |
| iTerm2 | Settings → Profiles → Keys → General → set Left and Right Option key to **"Esc+"** |
| VS Code terminal | Add `"terminal.integrated.macOptionIsMeta": true` to your settings |

### Notifications: know when Claude needs you

When Claude finishes or needs approval, you want to hear about it.

- Ghostty, Kitty and iTerm2 show a **desktop notification** by default.
- To force a **terminal bell** instead, set `preferredNotifChannel` in your settings:

```json
{ "preferredNotifChannel": "terminal_bell" }
```

- In Apple Terminal, also turn on **Audible bell** under Settings > Profiles > Advanced.
- For a custom sound or OS notification, use a `Notification` **hook** (Phase 6 covers hooks).

### tmux

If you run Claude Code inside tmux, add this to `~/.tmux.conf`, then run `tmux source-file ~/.tmux.conf`:

```text
set -g allow-passthrough on
set -g focus-events on
set -s extended-keys on
set -as terminal-features 'xterm*:extkeys'
```

Without these, the docs say `Shift+Enter` submits instead of making a new line, and notifications don't reach your outer terminal. Detach, reattach and restart Claude Code afterwards. (tmux older than 3.3 lacks `allow-passthrough`.) Also remember from [1.3](../03-interactive-mode/README.md) that `Ctrl+B` (background a command) needs to be pressed **twice** in tmux.

### Appearance and rendering

| Want | How |
| --- | --- |
| Match light/dark to your terminal | `/theme` and choose **auto** |
| Colorblind-friendly colours | `/theme` → a daltonized theme |
| Less flicker, smoother scrolling | `/tui fullscreen` (saved for future sessions); `/tui classic` to go back |
| Vim keys in the prompt | `/config` → Editor mode, or `"editorMode": "vim"` in `~/.claude/settings.json` |

Claude Code doesn't control your terminal's own colour scheme; `/theme` sets Claude Code's colours.

**Large pastes:** pasting more than 800 characters or more than three lines collapses into a placeholder like `[Pasted text #1 +120 lines]`. The full content is still sent. For very large inputs, save them to a file and ask Claude to read it. The docs note the VS Code terminal can drop characters from very large pastes.

### Your troubleshooting playbook

**Step 1: run the right doctor.**

| Tool | Where | What it does |
| --- | --- | --- |
| `/doctor` | Inside a session | **Skill.** "Run a setup checkup that diagnoses installation, settings, extension, and `CLAUDE.md` problems and proposes fixes that Claude applies after you confirm." Alias: `/checkup` |
| `claude doctor` | Your shell | Installation diagnostics, including the last update attempt |
| `claude --version` | Your shell | Confirms the binary runs |
| `/status` | Inside a session | Version, model, account, connectivity |

**Step 2: match the error.** These come from the docs' "Find your error" table and sections:

| You see | Fix |
| --- | --- |
| `command not found: claude` | `~/.local/bin` isn't on your `PATH`. Open a new terminal; if it's still missing, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc` (Linux Bash) or `~/.zshrc` (Zsh), then `source` it ([1.1](../01-install-and-sign-in/README.md)) |
| An old version runs, or features are missing | `which -a claude` to find duplicate installs; remove the extras |
| `Auto-update failed · Run claude doctor` (red, in the footer) | "You can keep working without doing anything." To finish the update or see why it failed, run `claude update` in your shell |
| Login fails for an unclear reason | "Run `/logout` to sign out completely", close Claude Code, restart with `claude`, and sign in again |
| `That doesn't look like the full code` | Copy the **whole** login code from the browser, "including the `#` in the middle", and paste again |
| `OAuth error: Invalid code...` | The code expired or was cut off: press `Enter` to retry and finish quickly, or press `c` to copy the full URL |
| No browser opens (WSL2, SSH, containers), or a `localhost` connection error | Press `c` to copy the URL, sign in from a local browser, and paste the code at the `Paste code here` prompt. If pasting does nothing, run `claude auth login` |
| `API Error: 403 Request not allowed` after login | Pro/Max/Ultra: check your subscription at claude.ai/settings. Console: you need the "Claude Code" or "Developer" role. Behind a proxy: check network configuration |
| Asked to log in again and again | Run `/login`; check your system clock. Don't copy `.credentials.json` between machines; run `/login` on each |
| `cannot execute binary file: Exec format error` in WSL | You're on WSL1. Convert from PowerShell: `wsl --set-version <DistroName> 2` |
| Install script prints HTML or `curl: (22) ... 403` | Use Homebrew (`brew install --cask claude-code`) or WinGet instead |

**Step 3: still stuck?** Ask Claude Code itself ([0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md)): it can look up the current docs. Report a bug with `/bug`, which lets you choose how much session history to include and asks for consent before sending anything.

**Windows tip:** if `Backspace` deletes a whole word, set the environment variable `CLAUDE_CODE_BS_AS_CTRL_BACKSPACE=0`.

## Hands-on example

**1. Fix new lines for your terminal.** Check the table above. If you use the VS Code terminal, Cursor or Zed, start `claude` and run:

```text
/terminal-setup
```

```text
Installed VSCode terminal Shift+Enter key binding
```

(If it was already set, you'll see `VSCode terminal Shift+Enter key binding already configured`.) On gnome-terminal, skip this and use `Ctrl+J`.

Test it: type `line one`, press `Shift+Enter` (or `Ctrl+J`), type `line two`. Both lines should be in one prompt.

**2. Set up notifications.** Start a task that takes a while, switch to another window, and see whether you're notified when it finishes. If not, add `"preferredNotifChannel": "terminal_bell"` to `~/.claude/settings.json` and try again.

**3. Pick a theme and renderer.**

```text
/theme
```

Choose **auto**. Then try `/tui fullscreen` for a session; if you prefer the old look, run `/tui classic`.

**4. Run both health checks.**

```bash
claude doctor
```

Then, inside a session:

```text
/doctor
```

**What you should see:** `claude doctor` prints installation diagnostics, including the last update attempt. `/doctor` runs a broader checkup (settings, extensions, `CLAUDE.md`) and proposes fixes. Don't accept a fix you don't understand: ask Claude to explain it first.

**5. Practise one recovery.** Run `which -a claude`. If it lists more than one path, you have duplicate installs. Remove the extra one (see [1.1](../01-install-and-sign-in/README.md)).

## Use cases

| Situation | What to do |
| --- | --- |
| You keep sending half-written prompts | Fix `Shift+Enter` with `/terminal-setup`, or use `Ctrl+J` |
| `Alt+P` types `π` on your Mac | Turn on Option as Meta in your terminal |
| You miss when Claude needs approval | Desktop notifications, or `"preferredNotifChannel": "terminal_bell"` |
| You live in tmux | Add the four tmux lines; press `Ctrl+B` twice to background |
| A login loop over SSH | Press `c`, sign in locally, paste the code; or `claude auth login` |
| A teammate's install "doesn't have" a feature | `claude --version`, `which -a claude`, `claude update` |

## Common mistakes

- **Running `/terminal-setup` inside tmux** → it configures the wrong place. **Fix:** run it in the host terminal.
- **Fighting `Shift+Enter` in gnome-terminal** → it's not supported there. **Fix:** use `Ctrl+J` or `\` + `Enter`.
- **Accepting every `/doctor` fix without reading it** → `/doctor` is a skill that proposes changes. **Fix:** read each proposed fix, and ask for an explanation if it's unclear.
- **Ignoring the red auto-update line forever** → your install falls behind and docs features "don't exist". **Fix:** run `claude update` from your shell.
- **Copying credentials between machines** → repeated `Login expired` messages. **Fix:** run `/login` on each machine.

## Senior-engineer tips

- **Fix friction once, then forget it.** Spend ten minutes on this step now rather than losing a few seconds a hundred times a day.
- **Notifications let you work in parallel.** Once you trust Claude to run for a few minutes, a reliable notification lets you do something else, which is the start of the parallel work in Phase 7.
- **When reporting a problem, gather facts first.** Version (`claude --version`), install method (`which -a claude`), `claude doctor` output, and the exact error text. The same applies when you help a teammate.
- **Keep your terminal setup in your dotfiles.** `~/.tmux.conf` and terminal settings belong in version control, so a new machine works the same way.
- **Look up exact errors in the troubleshooting docs.** The docs' "Find your error" table maps error text to fixes. It's faster than guessing.

## Try it yourself

- [ ] Get new lines working in your main terminal (`Shift+Enter` or `Ctrl+J`). *(done when: you've written a two-line prompt without sending it by accident)*
- [ ] Set up a notification and test it with a task that takes more than a minute. *(done when: you were notified while in another window)*
- [ ] Run `/doctor` until it's clean (the syllabus exercise for this phase). *(done when: it reports no problems, or you understand every remaining one)*
- [ ] Write your personal "terminal setup" notes in `NOTES.md`: terminal, new-line key, notification method. *(done when: you could set up a new machine from them)*

## Check your understanding

1. Which key combination makes a new line in every terminal?
2. What does `/terminal-setup` do, and where should you **not** run it?
3. What's the difference between `/doctor` and `claude doctor`?
4. You see `Auto-update failed · Run claude doctor` in red. Do you need to stop working? What do you run?
5. Login over SSH: no browser opens. What are the steps?

<details>
<summary>Answers</summary>

1. `Ctrl+J`, or `\` followed by `Enter`.
2. It writes a `Shift+Enter` keybinding into the terminal's configuration (for VS Code, Cursor, Devin Desktop, older Alacritty and Zed). Don't run it inside tmux or screen.
3. `/doctor` is a bundled skill you run inside a session: it checks installation, settings, extensions and `CLAUDE.md` and proposes fixes that Claude applies after you confirm. `claude doctor` is a shell command for installation diagnostics.
4. No, you can keep working. Run `claude update` in your shell to finish the update or see why it failed.
5. Press `c` to copy the login URL, open it in a browser on your local machine and sign in, then paste the code it shows at the `Paste code here` prompt. If pasting does nothing, run `claude auth login`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/terminal-setup` | Install a `Shift+Enter` keybinding (VS Code, Cursor, Zed, older Alacritty) |
| `Ctrl+J`, `\` + `Enter` | New line in any terminal |
| Option as Meta | macOS setting needed for `Option`/`Alt` shortcuts |
| `"preferredNotifChannel": "terminal_bell"` | Force a terminal bell for notifications |
| `/theme` | Colour theme (`auto` matches your terminal) |
| `/tui fullscreen` / `/tui classic` | Switch renderer |
| `/doctor` | In-session setup checkup (skill) |
| `claude doctor` | Shell installation diagnostics |
| `claude update` | Update Claude Code |
| `which -a claude` | Find duplicate installs |
| `claude auth login` | Sign in from the shell |
| `/bug` | Report a bug, with a consent step |

## Sources

**Official docs:**

- [Configure your terminal](https://code.claude.com/docs/en/terminal-config.md): multiline input, `/terminal-setup`, Option as Meta, notifications, tmux, themes, fullscreen rendering, large pastes, vim mode
- [Troubleshoot installation and login](https://code.claude.com/docs/en/troubleshoot-install.md): find your error, `PATH`, login and authentication, WSL, auto-update failed
- [Commands](https://code.claude.com/docs/en/commands.md): `/doctor`, `/terminal-setup`, `/theme`, `/tui`, `/bug`

**Video companion (Udemy):** lecture 70 (Setup and Installation).

---

[⬅ Checkpointing and rewind](../06-checkpointing-and-rewind/README.md) · [⬆ Phase 1](../README.md) · [Phase 2: Memory and configuration ➡](../../02-memory-and-configuration/README.md)
