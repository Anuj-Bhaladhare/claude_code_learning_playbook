# 6.4 MCP servers

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **MCP** (Model Context Protocol) is an open standard that lets Claude Code use **tools from outside its built-in set**: your issue tracker, a database, a browser, a docs search. Those tools come from **MCP servers**, which run on your machine (`stdio`) or as hosted services (`http`).
- Add a server **from your shell**, not inside a session: `claude mcp add --transport http <name> <url>`, or `claude mcp add <name> -- <command>` for a local server. Check with `claude mcp list` and, inside a session, `/mcp`.
- **Scopes:** `local` (the default: you, this project, stored in `~/.claude.json`), `project` (`.mcp.json`, committed and shared, approved by each teammate) and `user` (you, every project).
- **Prefer a CLI when one exists.** The docs: if a system *"has a CLI, that's usually the easiest way in... For systems without a CLI, there's MCP."* MCP gives **access**; a skill gives **know-how**, and they work well together.
- Idle servers are cheap but not free: tool **names** and server instructions load every session; full schemas load on demand. Only connect servers you trust, because a server that fetches outside content can carry **prompt injection**.

## What it is

In plain words: an MCP server is a small adapter that tells Claude Code "here are some extra tools, and here's how to call them". Once it's connected, Claude can, say, read a Sentry error or a Notion page directly, instead of you copying it into chat.

The docs: *"The Model Context Protocol (MCP) lets Claude Code use tools beyond its built-in set, such as searching an issue tracker, querying a database, or controlling a web browser. These tools come from MCP servers, which run on your machine or as hosted services."*

Terms:

- **Transport:** how Claude Code talks to the server. `http` for a server at a URL. `stdio` for a program Claude Code starts on your machine. (`sse` still works but is **deprecated**; use `http`.)
- **Scope:** who the server is configured for, and where the setting is stored.
- **MCP tool name:** tools appear to Claude as `mcp__<server>__<tool>`, for example `mcp__github__search_repositories`. You'll use this form in permission rules and hook matchers.

## Why it matters

The docs' trigger: *"Connect a server when you find yourself copying data into chat from another tool, like an issue tracker or a monitoring dashboard."*

A developer fixed production errors like this: open the error dashboard, copy the stack trace, paste it into Claude, go back for the request details, paste those, go back again for the affected users. Each round trip lost context, and Claude worked from whatever got pasted, which was often incomplete.

With the error tracker connected as an MCP server, the prompt becomes *"Look at the top unresolved error from the last 24 hours and find the cause"*. Claude reads the error, its breadcrumbs and the related code itself.

## How it works

```mermaid
flowchart LR
    CC[Claude Code] -->|http| R[Hosted server<br/>e.g. Sentry, Notion]
    CC -->|stdio: starts a process| L[Local server<br/>e.g. Playwright]
    R --> S1[(The service's API)]
    L --> S2[Your browser,<br/>files, database]
```

### Adding a server

Run these **in your terminal**, not inside `claude`.

**A hosted server (http):**

```bash
claude mcp add --transport http <name> <url>

# example from the docs
claude mcp add --transport http notion https://mcp.notion.com/mcp

# with a static token
claude mcp add --transport http secure-api https://api.example.com/mcp \
  --header "Authorization: Bearer <your-token>"
```

**A local server (stdio):**

```bash
claude mcp add [options] <name> -- <command> [args...]

# example from the docs: browser automation
claude mcp add playwright -- npx -y @playwright/mcp@latest

# with an environment variable
claude mcp add --env AIRTABLE_API_KEY=<your-key> --transport stdio airtable \
  -- npx -y airtable-mcp-server
```

The **`--` rule**: everything after `--` is the command that starts the server, passed through untouched. Claude Code's own options (`--transport`, `--env`, `--scope`) go **before** the name. Without `--`, Claude Code tries to parse the server's flags as its own.

One more ordering trap from the docs: `--env` accepts several `KEY=value` pairs, so don't put the server name right after it. Put another option, such as `--transport stdio`, in between.

**From JSON** (for setups copied from other clients):

```bash
claude mcp add-json <name> '<json>'
claude mcp add-json local-weather '{"type":"stdio","command":"/path/to/weather-cli","args":["--api-key","<your-key>"]}'
```

### Managing servers

| Command | Where | What it does |
| --- | --- | --- |
| `claude mcp list` | Shell | Every server with a health status |
| `claude mcp get <name>` | Shell | Details for one server |
| `claude mcp remove <name>` | Shell | Remove it (add `--scope` if it exists in several) |
| `claude mcp login <name>` / `logout <name>` | Shell | Sign in or out of a server that uses OAuth |
| `claude mcp reset-project-choices` | Shell | Show the project-server approval prompts again |
| `/mcp` | Session | Status, authenticate, turn a server off for this project |

Statuses you'll see in `claude mcp list`:

| Status | Meaning |
| --- | --- |
| `✔ Connected` | Ready |
| `! Needs authentication` | Reachable; sign in through `/mcp` or pass a token with `--header` |
| `✘ Failed to connect` | Didn't respond |
| `` ⏸ Pending approval (run `claude` to approve) `` | A project server you haven't approved yet |
| `⊘ Disabled for this project (re-enable via /mcp)` | You turned it off here |

### Scopes

| Scope | Stored in | Available to | Use for |
| --- | --- | --- | --- |
| `local` (default) | `~/.claude.json`, under this project | Only you, only this project | Trying a server; personal credentials |
| `project` | `.mcp.json` in the project root | Everyone who clones the repo | Team tools, such as the team's issue tracker |
| `user` | `~/.claude.json`, top-level `mcpServers` | Only you, every project | Personal tools you use everywhere |

Choose with `--scope local|project|user`. Scope is fixed when you add a server; to change it, remove and re-add. Note the naming clash: MCP **local** scope lives in `~/.claude.json`, not in `.claude/settings.local.json`.

If the same server name exists in several places, Claude Code uses **one** entry, from the highest source: local, then project, then user, then plugin-provided servers. Fields aren't merged.

**Project servers need approval.** A teammate who clones the repo sees a prompt to approve each server in `.mcp.json` before it connects. That protects them from a malicious `.mcp.json`. But there's no prompt in `claude -p`, Agent SDK or some cloud runs: *"it loads project-scoped servers without asking"*.

### Secrets in `.mcp.json`

Never commit a token. `.mcp.json` expands environment variables in `command`, `args`, `env`, `url` and `headers`:

- `${VAR}`: the value of `VAR`
- `${VAR:-default}`: `VAR` if set, otherwise `default`

```json
{
  "mcpServers": {
    "api-server": {
      "type": "http",
      "url": "${API_BASE_URL:-https://api.example.com}/mcp",
      "headers": { "Authorization": "Bearer ${API_KEY}" }
    }
  }
}
```

Each teammate sets `API_KEY` in their own environment. If it's missing, the config still loads with a warning.

### Authentication

For servers that use OAuth (most hosted ones): add the server, then in a session run `/mcp`, select it, choose **Authenticate** and finish in your browser. Tokens are stored securely and refreshed automatically. Use **Clear authentication** in `/mcp` to revoke access. On a machine without a browser, `claude mcp login <name> --no-browser` prints the URL.

### Context cost: tool search

*"Tool search keeps MCP context usage low by deferring tool definitions until Claude needs them. Only tool names and server instructions load at session start."* It's on by default.

So ten idle servers cost far less than ten servers' full schemas, but not zero. Best practices: *"Connected servers add their tool names and instructions to the context even when you're not using them, so it's worth turning off the ones you don't need."* Check with `/context all`, and turn servers off in `/mcp`.

Large tool results are capped too: the transcript shows a warning above 10,000 tokens, and the default maximum is **25,000 tokens** (change it with `MAX_MCP_OUTPUT_TOKENS`).

### Resources and prompts

Some servers offer more than tools:

- **Resources**, referenced with `@`, like files: `Can you analyze @github:issue://123 and suggest a fix?`
- **Prompts**, which show up as commands: `/mcp__github__pr_review 456`

### MCP vs a CLI vs a skill

| You need | Use | Why |
| --- | --- | --- |
| A system with a good CLI that's installed and signed in (`gh`, `aws`, `psql`) | The CLI, through `Bash` | Nothing to configure; for a CLI Claude hasn't seen, *"pointing it at `--help` is enough"* |
| A system with no CLI (a SaaS tool, a design tool) | MCP server | Purpose-built tools, with connection and sign-in handled by the server |
| Know-how: your schema, query patterns, formatting rules | Skill | Knowledge, not access |
| Both access and know-how | MCP + skill | The docs' "Skill + MCP" pattern |

A CLI also has a context advantage: it costs nothing until Claude runs it. MCP tools cost their names on every session. The trade-off: through a CLI, Claude can do anything your signed-in CLI can do, while an MCP server exposes only the tools its author chose. For permissions, you can allow or deny MCP tools by name, such as `mcp__issues__create_issue` ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).

### Security

The docs: *"Verify you trust each server before connecting it. Servers that fetch external content can expose you to prompt injection risk."*

- A **stdio** server is a program running on your machine as you. Treat `npx -y some-package` like installing any package.
- A server that reads web pages, emails or tickets can return text written by someone else. That text can contain instructions aimed at Claude. Review what Claude does after reading external content ([5.5](../../05-review-prs-and-security/05-security-model-and-data/README.md)).
- Servers can also provide skills, and *"Servers can change skills at any time. Add only servers you trust."*

## Hands-on example

You'll connect the official Claude Code docs server (hosted, free, no sign-in), use it, share it with your team, and remove it.

**1. Add it (in your shell, in your practice project):**

```bash
claude mcp add --transport http claude-code-docs https://code.claude.com/docs/mcp
```

```text
Added HTTP MCP server claude-code-docs with URL: https://code.claude.com/docs/mcp to local config
```

`local config` means: registered for you, in this project.

**2. Check it:**

```bash
claude mcp list
```

Look for `✔ Connected` next to `claude-code-docs`.

**3. Use it.** Start `claude` and ask:

```text
Use the claude-code-docs server to look up what MCP_TIMEOUT does
```

Claude calls a tool named like `mcp__claude-code-docs__...` and answers from the docs. You'll normally not name the server; Claude picks relevant tools itself. Run `/mcp` to see the server's status, and `/context all` to see its token cost.

**4. Share it with the team.** Move it to project scope:

```bash
claude mcp remove claude-code-docs --scope local
claude mcp add --scope project --transport http claude-code-docs https://code.claude.com/docs/mcp
```

This writes `.mcp.json` in your project root. Commit it. A teammate who clones the repo and starts `claude` gets a prompt to approve the server. You can compare your file with [examples/mcp.json](examples/mcp.json). It also shows a local `stdio` server and a server whose URL and token come from environment variables.

**5. (Optional) A local server.** If you have Node.js 18 or later and Chrome:

```bash
claude mcp add playwright -- npx -y @playwright/mcp@latest
```

Then ask Claude to open your app's login page at `http://localhost:3000` and report any console errors.

**6. Clean up what you won't use:**

```bash
claude mcp remove playwright
```

## Use cases

| Situation | Server type | Scope |
| --- | --- | --- |
| The team's issue tracker or error tracker (no good CLI) | Hosted `http`, OAuth via `/mcp` | `project` |
| Checking UI flows in a real browser | Local `stdio` (Playwright) | `local` or `user` |
| A local development database | Local `stdio`, connection string from an env variable | `local` |
| Docs search you want in every project | Hosted `http` | `user` |
| GitHub | Usually none: `gh` already works | — |

## Common mistakes

- **Running `claude mcp add` inside a session.** → It's a shell command. **Fix:** run it in your terminal, then start `claude`. Inside a session, use `/mcp`.
- **Forgetting `--`** before a local server's command. → Claude Code tries to read the server's flags as its own and fails. **Fix:** `claude mcp add <name> -- <command> <args>`.
- **A token in `.mcp.json`.** → It's committed and visible to everyone with the repo. **Fix:** `${VAR}` expansion; each person sets the variable.
- **Editing `.mcp.json` and expecting it to apply now.** → It's read at startup. **Fix:** restart the session. If you dismissed the approval prompt, run `claude mcp reset-project-choices`.
- **A server added in another project "isn't there".** → Local scope is tied to the project where you added it. **Fix:** re-add with `--scope user` if you want it everywhere.
- **Connecting everything "just in case".** → Every server's tool names and instructions load every session. **Fix:** connect when the trigger appears; turn off servers you're not using in `/mcp`.
- **Startup timeouts on a slow server.** → `✘ Failed to connect`. **Fix:** `MCP_TIMEOUT=60000 claude` (the default startup timeout is 30 seconds).

## Senior-engineer tips

- **CLI first, MCP second.** If `gh`, `aws` or `psql` already works in your shell, Claude can use it with no setup and no idle context cost.
- **Pair every important server with a skill.** The server gives access; a skill with your schema, naming rules and "never query X in production" gives judgment ([6.2](../02-skills/README.md)).
- **Least privilege.** Give a database server a read-only user. Deny dangerous MCP tools by name in `permissions.deny`. Use read-only API tokens where the service supports them.
- **Hooks see MCP tools too.** A `PreToolUse` hook with matcher `mcp__issues__.*` can log or block every call to one server ([6.3](../03-hooks/README.md)).
- **Treat `.mcp.json` in a repo you didn't write like code you'd run.** Read it before approving the servers.

## Try it yourself

- [ ] Do the hands-on with the docs server, through step 4. *(done when: `.mcp.json` is committed, and a fresh clone shows the approval prompt)*
- [ ] Connect one server you'll really use (issue tracker, error tracker, database or browser), with any secret coming from an environment variable. *(done when: Claude answers a real question from that system without you pasting anything)*
- [ ] Write a short skill that teaches Claude how to use that server well (for a database: the main tables and "read-only, never write"). *(done when: the skill loads automatically for a matching question)*
- [ ] Run `/context all` with and without the server turned off in `/mcp`. *(done when: you've written down how many tokens the server costs per session)*

## Check your understanding

1. You run `claude mcp add myserver npx my-mcp --port 8080` and it fails. What's wrong?
2. Where is a server stored when you add it with no `--scope`, and who can use it?
3. A teammate clones your repo, which has an `.mcp.json`. Does the server connect automatically?
4. The system you need has a solid, signed-in CLI. Should you still add an MCP server?
5. Why does an idle MCP server still cost some context?

<details>
<summary>Answers</summary>

1. The `--` separator is missing, so Claude Code tries to parse `--port` as its own option. Use `claude mcp add myserver -- npx my-mcp --port 8080`.
2. Local scope: in `~/.claude.json`, under this project. Only you, only in this project.
3. Not in an interactive session: they see an approval prompt first. In `claude -p` and SDK runs there's no prompt, so it loads without asking.
4. Usually not. The docs call a CLI *"usually the easiest way in"*. Add MCP for systems without one.
5. Tool search defers the full schemas, but each server's tool names and instructions still load at session start.

</details>

## Quick reference

| Command or file | Purpose |
| --- | --- |
| `claude mcp add --transport http <name> <url>` | Add a hosted server |
| `claude mcp add <name> -- <command> [args]` | Add a local (stdio) server |
| `--scope local\|project\|user` | Choose the scope (default `local`) |
| `--env KEY=value`, `--header "Authorization: Bearer <token>"` | Pass secrets at add time |
| `claude mcp add-json <name> '<json>'` | Add from a JSON config |
| `claude mcp list` / `get <name>` / `remove <name>` | Manage servers |
| `claude mcp login <name>` / `logout <name>` | OAuth from the shell |
| `claude mcp reset-project-choices` | Re-show project approval prompts |
| `/mcp` | In-session status, Authenticate, turn off |
| `.mcp.json` | Project-scope servers (commit it) |
| `~/.claude.json` | Local- and user-scope servers |
| `${VAR}`, `${VAR:-default}` | Env expansion in `.mcp.json` |
| `mcp__<server>__<tool>` | Tool name for permissions and hook matchers |
| `@server:protocol://path` | Reference an MCP resource |
| `/mcp__<server>__<prompt>` | Run an MCP prompt |
| `MCP_TIMEOUT`, `MAX_MCP_OUTPUT_TOKENS` | Startup timeout (ms); maximum output (default 25,000 tokens) |
| `/context all` | Tokens per loaded MCP tool |

## Sources

**Official docs:**

- [Connect to MCP servers](https://code.claude.com/docs/en/mcp-quickstart.md): first server, status values, scopes and files, local stdio server, sign-in, editing `.mcp.json`, troubleshooting
- [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md): transports, the `--` rule, managing servers, scopes and precedence, project approval, environment expansion, authentication, `add-json`, output limits, tool search, resources, prompts, security notes
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Connect the tools Claude needs" (CLI vs MCP)
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): MCP vs skill, context cost

**Video companion (Udemy):** 95–99, 36, 38

---

[⬅ Hooks](../03-hooks/README.md) · [⬆ Phase 6](../README.md) · [Code intelligence plugins ➡](../05-code-intelligence-plugins/README.md)
