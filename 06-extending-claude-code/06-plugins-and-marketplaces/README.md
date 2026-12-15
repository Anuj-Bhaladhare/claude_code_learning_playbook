# 6.6 Plugins and marketplaces

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~18 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **plugin** is *"a directory of skills, agents, hooks, MCP servers, or other components that Claude Code installs and loads as one unit"*. Its manifest is `.claude-plugin/plugin.json`. Plugin skills are **namespaced**: `/team-toolkit:release-notes`.
- A **marketplace** is a catalog (a repo or folder with `.claude-plugin/marketplace.json`) that lists plugins. Install with `/plugin install <plugin>@<marketplace>`. The official one, `claude-plugins-official`, is added automatically.
- Install scopes: **user** (`~/.claude/settings.json`), **project** (`.claude/settings.json`, committed for the team) and **local** (`.claude/settings.local.json`).
- Build one: `plugin.json` + `skills/` + `hooks/hooks.json` → `claude plugin validate` → `claude --plugin-dir ./my-plugin`. Test its behavior with **`claude plugin eval`**, which runs real model calls and, unless you pass `--no-publish`, publishes the report to claude.ai.
- **A plugin runs code as you.** Hooks, MCP servers and language servers run **outside the sandbox**, and permission rules don't cover them. Review what a plugin installs before you install it.

## What it is

In plain words: so far, your skills live in `.claude/skills/`, your hooks in `.claude/settings.json` and your MCP servers in `.mcp.json`. That works for one repo. When a second repo needs the same setup, you'd copy files and watch them drift apart. A plugin packages all of it into one folder that any repo can install, update and remove as a unit.

A typical layout:

```text
my-plugin/
├── .claude-plugin/
│   └── plugin.json        the manifest (only this file goes in .claude-plugin/)
├── skills/
│   └── review/SKILL.md    → /my-plugin:review
├── agents/
│   └── reviewer.md        subagent definitions
├── hooks/
│   └── hooks.json         same shape as "hooks" in a settings file
└── .mcp.json              MCP servers started while the plugin is enabled
```

Other components a plugin can carry: `commands/` (the older form of skills), `.lsp.json` for language servers ([6.5](../05-code-intelligence-plugins/README.md)), output styles, and `bin/` executables that are added to the `Bash` tool's `PATH`.

Terms:

- **Manifest:** `plugin.json`. Only `name` is required. The name becomes the prefix of every skill and agent.
- **Marketplace:** *"a catalog, not a hosted store"*. It lists plugins and where to fetch each one.
- **Install scope:** which settings file records that the plugin is enabled.

## Why it matters

A team of five had a good Claude Code setup in their main repo: a release-notes skill, a protection hook, a formatter hook. Then they started a second service. Someone copied `.claude/` across. Three months later the two copies were different: one had a fixed protection pattern, the other still had the bug. Nobody knew which was current.

As a plugin, the setup has **one source** in git, a **version**, and an **update** command. A fix ships once and reaches every repo that installed it.

This is the last trigger in the [6.1](../01-choosing-an-extension/README.md) table: *"A second repository needs the same setup"* → package it as a plugin.

## How it works

### Plugin or standalone?

Skills, subagents, hooks and MCP servers all work **without** a plugin. Use a plugin when you want to install someone else's setup, or to share and version your own across repos. For one repo, `.claude/` is simpler.

| Standalone (`.claude/`) | Plugin |
| --- | --- |
| `/release-notes` | `/team-toolkit:release-notes` |
| Lives in one repo | Installed into any repo |
| Changed by editing files | Changed by updating a version |

### Installing plugins

**Browse and install inside a session:**

```text
/plugin
```

This opens the **Discover** tab. Pick a plugin to see its details pane, including **Will install** (what it contains) and, for official plugins, a **Context cost** estimate. Then choose a scope:

| Scope option | Written to | Who gets it |
| --- | --- | --- |
| **Install for you (user scope)** | `~/.claude/settings.json` | You, every project |
| **Install for all collaborators on this repository (project scope)** | `.claude/settings.json` (commit it) | The team |
| **Install for you, in this repo only (local scope)** | `.claude/settings.local.json` | You, this repo |

Local overrides project, and project overrides user. With project scope, each collaborator still installs the plugin on their own machine once per clone: `claude plugin install <name>@<marketplace> --scope project`.

**Install directly**, by name and marketplace:

```text
/plugin install commit-commands@claude-plugins-official
```

**From the shell** (default user scope):

```bash
claude plugin install formatter@your-org --scope project
```

```text
Installed plugin: formatter@your-org (scope: project)
```

After a shell install, start a new session or run `/reload-plugins`. To confirm, type `/` and look for `/<plugin>:<skill>`, or run `claude plugin list`.

### Managing plugins

| Task | Session | Shell |
| --- | --- | --- |
| Turn off without uninstalling | `/plugin` → **Installed** → Space | `claude plugin disable <name>@<marketplace>` |
| Turn back on | same | `claude plugin enable <name>@<marketplace>` |
| Remove | **Uninstall** in details | `claude plugin uninstall <name>@<marketplace> --scope <scope>` |
| Update one | **Update now** | `claude plugin update <name>@<marketplace>` |
| See per-session token cost | details pane | `claude plugin details <name>` (the `Always-on` line) |
| Apply changes | `/reload-plugins` | new session |

**Auto-update** is on by default for official marketplaces and off for community, third-party and local ones. There's no command that updates every plugin at once.

The **Installed** tab groups plugins you haven't used recently. An enabled plugin's skill and agent descriptions are in context every turn, so disable what you don't use.

### Marketplaces

```text
/plugin marketplace add <source>
```

| Source | Example |
| --- | --- |
| GitHub `owner/repo` (`#ref` pins a branch or tag) | `/plugin marketplace add your-org/plugins#v1.2.0` |
| Any git URL | `/plugin marketplace add https://gitlab.example.com/your-group/your-marketplace.git#v1.0.0` |
| Local folder | `/plugin marketplace add ./my-marketplace` |
| Hosted file | `/plugin marketplace add https://example.com/marketplace.json` |

Add and install in one step (v2.1.275 or later in a session): `/plugin install deploy-helper --marketplace your-org/plugins`. Manage with `claude plugin marketplace list`, `update <name>` and `remove <name>`. Removing a marketplace can uninstall its plugins.

**Trust tiers:** official (names such as `claude-plugins-official`), community (such as `claude-community`) and third-party (everything else). Claude Code refuses a marketplace that uses an official or community name but comes from outside `github.com/anthropics/`.

### Creating a plugin

1. **Manifest** at `my-plugin/.claude-plugin/plugin.json`:

   ```json
   {
     "name": "my-first-plugin",
     "description": "A greeting plugin to learn the basics",
     "version": "1.0.0",
     "author": { "name": "<your-name>" }
   }
   ```

   `name`: required, no spaces, kebab-case. `version`: optional; setting it pins users to that version until you change it.

2. **Components** at the plugin root, not in `.claude-plugin/`. The docs: *"Only `plugin.json` goes inside `.claude-plugin/`. Components saved there don't load."*

3. **Paths to bundled files** use `${CLAUDE_PLUGIN_ROOT}`, quoted:

   ```json
   { "type": "command", "command": "\"${CLAUDE_PLUGIN_ROOT}\"/scripts/process.sh" }
   ```

   It changes when the plugin updates, so don't store state there. Use `${CLAUDE_PLUGIN_DATA}` for data that must survive updates.

4. **Validate:**

   ```bash
   claude plugin validate ./my-plugin          # add --strict to fail on warnings
   ```

5. **Run it without installing:**

   ```bash
   claude --plugin-dir ./my-plugin
   ```

   After edits, run `/reload-plugins` in the session.

**Converting an existing `.claude/` setup:** create the manifest, copy `.claude/skills` (and `agents`, `commands`) into the plugin, and move the `hooks` block from settings into `hooks/hooks.json`. Then **remove** the originals: hooks have no prefix, so a hook in both settings and the plugin *runs twice*.

### Publishing through your own marketplace

Add `.claude-plugin/marketplace.json` to the plugin's repository:

```json
{
  "name": "your-marketplace",
  "owner": { "name": "<your-team>" },
  "plugins": [
    { "name": "deploy-helper", "source": "./" }
  ]
}
```

The entry's `name` must match `plugin.json`. Teammates then run:

```bash
claude plugin marketplace add your-org/your-marketplace
claude plugin install deploy-helper@your-marketplace
```

Before a release, run `claude plugin validate --strict`. `claude plugin tag` creates a `{name}--v{version}` git tag (add `--push`). Never rename a published plugin; the docs describe a `renames` field for that. Anthropic's public directory takes submissions too, but `claude-plugins-official` doesn't.

### Testing behavior with `claude plugin eval`

`validate` checks the *files*. `eval` checks the *behavior*: does the skill fire when it should, and does Claude do the right thing? It requires Claude Code v2.1.269 or later.

A **case** is a prompt plus **graders** (pass/fail checks):

```text
my-plugin/
└── evals/
    ├── first-case/
    │   ├── prompt.md          frontmatter: case fields; body: the prompt
    │   └── graders/
    │       ├── criteria.md    an llm grader: a PASS/FAIL rubric
    │       └── skill-fired.md a tool_used grader: did Claude call the skill?
    └── results/               written by each run; add to .gitignore
```

| Command | What it does |
| --- | --- |
| `claude plugin eval init` | Writes a starter suite |
| `claude plugin eval .` | Runs every case, **with** and **without** the plugin, 3 runs each by default |
| `claude plugin eval . --case <name> --runs 1 --ablation none` | One quick run, plugin only (about half the cost) |

The summary shows the score with the plugin, without it, and the difference (**Δ**). A positive Δ means the plugin helps:

```text
CASE        WITH  W/OUT Δ      RUNS COST    NOTES
first-case  1.00  0.33  +0.67  6    $0.41
```

What to know before you run it:

- **It costs real usage.** Every run is a model call, plus three judge calls per `llm` grader per run. Use `--max-cost-usd` to cap it.
- **The report is published to claude.ai by default.** The sample output ends with `Published: https://claude.ai/... · keep local next time with --no-publish`. Pass `--no-publish` to keep it local.
- **Runs are isolated.** Each run gets a temporary home and working folder with only the plugin loaded: your `CLAUDE.md`, settings, hooks and other plugins don't load.
- **On Linux**, granting `Bash` to a case needs the OS sandbox: install `bubblewrap` and `socat` first ([2.8](../../02-memory-and-configuration/08-sandboxing/README.md)).
- **Exit codes** suit CI: `0` all cases at or above `--threshold`, `1` a case failed or the run broke, `2` partial (cost ceiling hit). In CI, pass `--trust-plugin`, `--json results.json` and `--no-publish`.

### Security and trust

The docs' warning, shown before every install:

```text
Plugins can run code on your computer, with access to your files and shell. Make sure you trust a plugin before installing, updating, or using it.
```

What that means in practice:

- **Code that runs on its own** (hooks, MCP servers, language servers, `bin/` executables) runs **with your user permissions and outside the sandbox**. Claude Code's permission rules and sandbox cover *Claude's* tool calls, not code a plugin starts itself.
- **Instructions** (skills, agents) enter Claude's context and can steer what it does.
- **Installing also enables** the plugin, and **auto-update** can later change files you reviewed.

Review before installing:

1. `claude plugin marketplace list`: where does the marketplace come from?
2. `/plugin` → the plugin → **Will install**: what components does it add?
3. Read the source: `hooks/hooks.json`, `.mcp.json` and every file in `bin/`.
4. Or clone it and inspect without installing:

   ```bash
   claude --plugin-dir <plugin-directory> plugin details <plugin-name>
   ```

To remove one you don't trust: `claude plugin uninstall <plugin> --scope <scope>`, then restart open sessions. Organizations can allowlist marketplaces, force-install plugins and turn off `--plugin-dir` through managed settings.

## Hands-on example

You'll package the skills and hooks from 6.2 and 6.3 as a plugin, test it, and install it in a fresh clone. The finished plugin is in [examples/team-toolkit/](examples/team-toolkit/):

| File | From |
| --- | --- |
| [.claude-plugin/plugin.json](examples/team-toolkit/.claude-plugin/plugin.json) | New: the manifest |
| [.claude-plugin/marketplace.json](examples/team-toolkit/.claude-plugin/marketplace.json) | New: makes the repo its own marketplace |
| [skills/](examples/team-toolkit/skills/) | `api-conventions` and `release-notes` from 6.2 |
| [hooks/hooks.json](examples/team-toolkit/hooks/hooks.json) | Protection and formatter hooks from 6.3, using `${CLAUDE_PLUGIN_ROOT}` |
| [scripts/protect-files.sh](examples/team-toolkit/scripts/protect-files.sh) | From 6.3 |
| [evals/api-skill-fires/](examples/team-toolkit/evals/api-skill-fires/) | One eval case with two graders |

**1. Copy it next to your practice project and validate:**

```bash
cp -r <playbook>/06-extending-claude-code/06-plugins-and-marketplaces/examples/team-toolkit ~/team-toolkit
claude plugin validate --strict ~/team-toolkit
```

```text
✔ Validation passed
```

**2. Try it without installing.** In your practice project, first remove the standalone copies (`.claude/skills/api-conventions`, `.claude/skills/release-notes` and the two hooks in `.claude/settings.json`), or they'll exist twice. Then:

```bash
claude --plugin-dir ~/team-toolkit
```

Type `/team-toolkit:` and you should see both skills. Run `/hooks`: the two hooks appear. Ask Claude to edit `.env`; it's blocked.

**3. Run one eval case, cheaply and locally:**

```bash
cd ~/team-toolkit
claude plugin eval . --case api-skill-fires --runs 1 --ablation none --no-publish
```

The case asks for a `DELETE /projects/:id` handler. It passes if Claude called the `api-conventions` skill **and** the not-found response uses your error shape. If it fails, open the `report.html` path the command prints and read why. Usually the skill's `description` needs better trigger words ([6.2](../02-skills/README.md)).

**4. Publish and install in a fresh clone.** Push `~/team-toolkit` to a git repository you control (for example `your-org/team-toolkit`). Then, in a fresh clone of your practice project:

```bash
claude plugin marketplace add your-org/team-toolkit
claude plugin install team-toolkit@team-marketplace --scope project
```

Commit the change to `.claude/settings.json` so teammates see the plugin is expected. Each of them runs the same `install` command once.

## Use cases

| Situation | What to do |
| --- | --- |
| Want a well-known workflow (commits, security guidance) | Install from `claude-plugins-official` after reading **Will install** |
| Same setup in several team repos | Your own plugin + marketplace; project scope in each repo |
| A plugin you use once a week | Keep it installed but disabled; enable when needed |
| Changing a team plugin safely | Bump `version`, run `validate --strict` and `eval`, then tag |
| CI gate on plugin quality | `claude plugin eval . --trust-plugin --json results.json --threshold 0.8 --no-publish --max-cost-usd 20` |
| A plugin from an unknown author | Clone it, read hooks, `.mcp.json` and `bin/`, run `plugin details` first |

## Common mistakes

- **Putting `skills/` inside `.claude-plugin/`.** → The skills don't load. **Fix:** only `plugin.json` (and `marketplace.json`) go there; components go at the plugin root.
- **Keeping the standalone copy after converting.** → Hooks run twice; skills exist as both `/release-notes` and `/team-toolkit:release-notes`. **Fix:** delete the originals from `.claude/`.
- **Hard-coded or unquoted paths in plugin hooks.** → Works on your machine only, or breaks on paths with spaces. **Fix:** `"\"${CLAUDE_PLUGIN_ROOT}\"/scripts/x.sh"`.
- **Running `claude plugin eval .` without thinking about cost or publishing.** → Several dollars of usage, and a report on claude.ai. **Fix:** start with `--case`, `--runs 1`, `--ablation none`, `--no-publish`.
- **Installing a third-party plugin without reading it.** → Its hooks run as you, outside the sandbox. **Fix:** the four review steps above, every time.
- **Project scope but nobody runs `install`.** → Teammates see the plugin listed in settings but don't have it. **Fix:** add the install command to the repo's README.

## Senior-engineer tips

- **Don't make a plugin too early.** For one repo, `.claude/` is simpler and reviewed in the same PRs as the code. Package when the second repo appears.
- **Version deliberately.** Setting `version` pins users until you bump it. That's good for a team plugin: changes arrive when you release them, not on every push.
- **Eval the description, not just the content.** Most "the skill doesn't work" problems are "the skill never fired". A `tool_used` grader catches that directly.
- **Look at Δ, not only the score.** A case that passes with *and* without the plugin (Δ near 0) tests nothing your plugin adds. Rewrite it.
- **Keep plugins small and focused.** A "kitchen sink" plugin adds every skill description to every session. Two focused plugins let people install only what they need.
- **Treat a plugin install like adding a dependency** with full shell access: who maintains it, what does it run, does it auto-update?

## Try it yourself

- [ ] Install one plugin from `claude-plugins-official` after reading its **Will install** and **Context cost**. *(done when: you can name every component it added, and `claude plugin details <name>` shows its always-on cost)*
- [ ] Package your own skills and hooks from 6.2 and 6.3 as a plugin, and remove the standalone copies. *(done when: `claude plugin validate --strict` passes and `claude --plugin-dir` runs everything once)*
- [ ] Write at least two eval cases: one where the skill should fire, one where it shouldn't. Run them with `--no-publish`. *(done when: both pass, and you've read the report)*
- [ ] Publish the plugin through your own marketplace and install it at project scope in a fresh clone of your practice project. *(done when: the fresh clone's session shows `/your-plugin:` skills and `/hooks` lists the hooks)*

## Check your understanding

1. Your plugin's skills don't appear, but `plugin.json` is valid. You put them in `.claude-plugin/skills/`. Why don't they load?
2. Which install scope puts a plugin in `.claude/settings.json`, and what must each teammate still do?
3. Does the sandbox limit what a plugin's hook can do?
4. What does a Δ of `+0.00` with a score of `1.00` tell you about an eval case?
5. You converted `.claude/` to a plugin and every file now gets formatted twice. Why?

<details>
<summary>Answers</summary>

1. Only `plugin.json` belongs in `.claude-plugin/`. Components must be at the plugin root (`skills/`), or they don't load.
2. Project scope. Each collaborator still runs `claude plugin install <name>@<marketplace> --scope project` once per clone.
3. No. Hooks, MCP servers and language servers run outside the sandbox with your user permissions.
4. Claude passes the case just as well without the plugin, so the case doesn't measure anything the plugin adds.
5. The formatter hook exists in both `.claude/settings.json` and the plugin's `hooks/hooks.json`. Hooks aren't namespaced, so both run. Remove the settings copy.

</details>

## Quick reference

| Command or file | Purpose |
| --- | --- |
| `.claude-plugin/plugin.json` | Manifest (`name` required) |
| `skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `.lsp.json`, `bin/` | Components, at the plugin root |
| `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` | Plugin folder; persistent data folder |
| `/plugin` | Discover, Installed, Marketplaces, Errors tabs |
| `/plugin install <plugin>@<marketplace>` | Install |
| `claude plugin install <p>@<m> --scope project` | Install from the shell |
| `claude plugin list` / `details <name>` | What's installed; components and always-on cost |
| `claude plugin enable` / `disable` / `uninstall` / `update` | Manage |
| `/reload-plugins` | Apply changes in this session |
| `/plugin marketplace add <source>` | Add a marketplace |
| `.claude-plugin/marketplace.json` | Make a repo a marketplace |
| `claude plugin validate [--strict] <path>` | Check files |
| `claude --plugin-dir <path>` | Run a plugin without installing |
| `claude plugin eval init` / `claude plugin eval .` | Create and run behavior tests |
| `--case`, `--runs`, `--ablation none`, `--no-publish`, `--max-cost-usd`, `--threshold`, `--json` | Key eval flags |
| `claude plugin tag [--push]` | Tag a release |

## Sources

**Official docs:**

- [Plugins overview](https://code.claude.com/docs/en/plugins/overview.md): what a plugin is, components, plugin vs standalone, cost, marketplaces, tiers, scopes
- [Install and manage plugins](https://code.claude.com/docs/en/plugins/install.md): `/plugin`, scopes and settings files, shell install, adding marketplaces, managing and updating plugins
- [Create a plugin](https://code.claude.com/docs/en/plugins/create.md): layout, manifest, first skill, validate, `--plugin-dir`, converting a `.claude/` setup
- [Publish a plugin](https://code.claude.com/docs/en/plugins/publish.md): `marketplace.json`, install commands, tags, renames (linked from Create a plugin)
- [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference.md): fields, path rules, `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}`
- [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals.md): cases, graders, commands, flags, exit codes, isolation, cost
- [Plugin security and trust](https://code.claude.com/docs/en/plugins/security.md): trust model, warning text, review steps, removal, refusals

**Video companion (Udemy):** 107, 108

---

[⬅ Code intelligence plugins](../05-code-intelligence-plugins/README.md) · [⬆ Phase 6](../README.md) · [Phase 7: Parallel agents ➡](../../07-parallel-agents/README.md)
