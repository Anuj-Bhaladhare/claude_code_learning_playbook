# 5.5 Security model and data usage

> **Phase 5 · Code review, pull requests and security** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code's protection rests on **permissions**: modes, rules, the sandbox and trust prompts ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md)–[2.8](../../02-memory-and-configuration/08-sandboxing/README.md)). Built-in safeguards help against **prompt injection**, but *"no system is completely immune to all attacks."*
- **What's sent to Anthropic:** *"all user prompts and model outputs, encrypted in transit via TLS 1.2+."* That includes the code and command output Claude reads in your session.
- **Training, at the time of writing:**
  - consumer accounts (Free, Pro, Max, Ultra): data is used for training **only when the setting is on**;
  - commercial accounts (Team, Enterprise, API, cloud providers): Anthropic doesn't train on your code or prompts unless you opt in.
- **Retention:**
  - consumer opted in to training: 5 years;
  - consumer not opted in: 30 days;
  - commercial standard: 30 days;
  - Zero Data Retention: available to qualified Enterprise accounts.
- **Locally**, transcripts sit in plaintext in `~/.claude/projects/` for 30 days by default. Telemetry can be turned off with `DISABLE_TELEMETRY=1`, `DISABLE_ERROR_REPORTING=1`, or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`.

## What it is

**In plain English:** this step answers two questions your security team (and you) should ask before using Claude Code on real work. **What stops it from doing something harmful?** And **where does my code go?** The answers come from the official Security and Data usage pages.

| Topic | Covered here |
| --- | --- |
| Security model | Permissions, built-in protections, prompt injection, MCP, cloud sessions, best practices |
| Data usage | What's sent, training policy, retention, telemetry, feedback, local storage |

Numbers and policies in this step change over time. Check the linked pages before you rely on them for a compliance decision.

## Why it matters

Picture your first week using Claude Code at work. Someone in security asks:
- "Does our source code train your models?"
- "How long is it kept?"
- "What if a README in a dependency tells Claude to send our `.env` somewhere?"

If you can't answer, Claude Code gets blocked, or worse, used carelessly.

A senior engineer knows the model well enough to explain it, configure it for the project's sensitivity, and point to the official sources. That's the difference between "AI is a risk" and "here's how we use it safely".

## How it works

### Part 1: the security model

**Permissions are the foundation.**
- Auto mode is the default for interactive terminal and VS Code sessions: *"a separate classifier reviews actions and blocks ones it judges unsafe."*
- Manual mode *"starts with read-only permissions"* and asks before edits, tests and commands.
- Deny rules apply in every mode ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md), [2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).

**Built-in protections** (from the docs):

| Protection | What it does |
| --- | --- |
| Sandboxed Bash tool | File and network isolation, via `/sandbox` ([2.8](../../02-memory-and-configuration/08-sandboxing/README.md)) |
| Working directory boundary | In Manual mode, file tools ask before reading or writing outside your project. *"A Bash command you approve can still write anywhere your user account can."* |
| Prompt fatigue mitigation | Allowlisting safe, frequently used commands per user, project or organization |
| Prompts for unanalysable commands | In Manual mode, asks before a Bash command it can't fully analyse |
| Fail-closed matching | *"In Manual mode, unmatched commands require approval by default."* |
| Network request approval | Most network tools require approval by default in Manual mode; `curl` and `wget` prompt by default |
| Web page summaries | *"For most WebFetch fetches, a separate model call reads the page, and Claude receives that call's answer instead of the raw page."* |
| Trust verification | A workspace trust dialog for new folders; a separate approval for project MCP servers in `.mcp.json` |
| Secure credential storage | macOS Keychain; a `0600` file on Linux ([1.1](../../01-install-interfaces-sessions/01-install-and-sign-in/README.md)) |

**Prompt injection** means hostile instructions hidden in a file, web page or tool result that try to redirect Claude ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md)). The docs' best practices for untrusted content:

1. Review suggested commands before approval.
2. Avoid piping untrusted content directly to Claude.
3. Verify proposed changes to critical files.
4. Use virtual machines to run scripts and tool calls, especially with external web services.
5. Report suspicious behaviour with `/feedback`.

**MCP servers** connect Claude to outside systems (Phase 6). Anthropic *"does not security-audit or manage any MCP server."* Servers can come from `.mcp.json`, your user config, claude.ai connectors or plugins, so reviewing `.mcp.json` alone doesn't show every server.

**Cloud sessions** run in an isolated, Anthropic-managed VM:
- network access is limited by default;
- GitHub credentials stay on Anthropic's servers, never in the VM, and traffic goes through a proxy that rejects branch deletions and tag pushes;
- all operations are logged;
- VMs are cleaned up after inactivity.

**Best practices for sensitive code:**
- review changes;
- use project-specific permissions;
- run Claude Code in the sandbox or a dev container;
- audit with `/permissions`.

**For teams:**
- managed settings;
- shared permission configs in git;
- training;
- OpenTelemetry monitoring;
- `ConfigChange` hooks to audit or block settings changes.

**Found a vulnerability in Claude Code?** Don't disclose it publicly; report it through Anthropic's HackerOne program (linked from the Security page), with reproduction steps.

### Part 2: data usage

**What's sent.** For local sessions, *"all user prompts and model outputs, encrypted in transit via TLS 1.2+."* In practice, everything Claude reads into the context (file contents, command output) is part of the requests. That's why deny rules on secrets matter ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).

**Training policy** (at the time of writing):

| Account | Policy |
| --- | --- |
| **Consumer:** Free, Pro, Max, Ultra | *"We will train new models using data from Free, Pro, Max, and Ultra accounts when this setting is on (including when you use Claude Code from these accounts)."* You choose. |
| **Commercial:** Team, Enterprise, API, cloud providers | *"Anthropic does not train generative models using code or prompts sent to Claude Code under commercial terms,"* unless the customer opts in (e.g. the Development Partner Program) |

**Retention** (at the time of writing):

| Account | Retention |
| --- | --- |
| Consumer, training setting on | 5 years |
| Consumer, training setting off | 30 days |
| Commercial standard (Team, Enterprise, API) | 30 days |
| Zero Data Retention | Available to qualified accounts on Claude for Enterprise; enabled per organization |
| Feedback you send with `/feedback`, `/bug` or `/share` | 5 years |

**On your machine.** Transcripts are stored *"in plaintext under `~/.claude/projects/` for 30 days by default"*. Change that with `cleanupPeriodDays` ([2.4](../../02-memory-and-configuration/04-the-claude-directory/README.md)).

**Telemetry and opt-outs:**

| Data | What the docs say | Opt out |
| --- | --- | --- |
| Metrics | *"Metrics never include your code, prompts, or file paths."* | `DISABLE_TELEMETRY=1` |
| Error reports | Sent to a third-party error tracker with secrets, paths and emails redacted | `DISABLE_ERROR_REPORTING=1` |
| Everything non-essential | One switch | `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` |
| `/feedback` and `/bug` | Sends conversation history (including code) after you choose the scope and confirm | `DISABLE_FEEDBACK_COMMAND=1` |
| Session quality surveys | The rating sends only your rating; a follow-up asks before uploading a transcript | `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1` |

Note: turning off telemetry or non-essential traffic also turns off feature-flag checks, which can make some features (such as Remote Control) unavailable. On Bedrock, Google Cloud and Foundry, metrics, error reports and `/feedback` are **off by default**.

**WebFetch safety check.** Before fetching, only the **hostname** is sent to `api.anthropic.com` for a blocklist check.

## Hands-on example

**1. Know your account's policy.** Write down your account type (Pro, Team…). From the tables above, note:
- whether your data can be used for training, and where that setting is;
- the retention period that applies.

**2. Check your local footprint.**

```bash
du -sh ~/.claude/projects/
ls ~/.claude/projects/ | wc -l
```

Decide whether 30 days of plaintext transcripts is right for your work. If not, set `cleanupPeriodDays` in `~/.claude/settings.json`.

**3. Decide on telemetry.** If your work requires it, add the opt-outs to the `env` block of your settings:

```json
{
  "env": {
    "DISABLE_TELEMETRY": "1",
    "DISABLE_ERROR_REPORTING": "1"
  }
}
```

**4. Review your MCP and trust exposure.**

```text
/mcp
```

List every connected server and where it comes from. Remove any you don't recognise or use.

**5. Write a one-page "how we use Claude Code safely" note** for your practice project: account type and data policy, permission mode and deny rules, sandbox on or off, MCP servers, retention settings, and how to report a problem. Link the official Security and Data usage pages.

## Use cases

| Question from your security team | Answer to point to |
| --- | --- |
| "Does our code train your models?" | Data usage → training policy for your account type |
| "How long is it kept?" | Data usage → retention table |
| "What if a file tells Claude to exfiltrate secrets?" | Security → prompt injection protections + deny rules + sandbox |
| "Can we stop telemetry?" | `DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` |
| "Can we enforce settings for everyone?" | Managed settings ([2.5](../../02-memory-and-configuration/05-settings-and-precedence/README.md)) |
| "Who audits MCP servers?" | You do: Anthropic doesn't security-audit them |

## Common mistakes

- **Assuming consumer and commercial terms are the same** → wrong answers about training and retention. **Fix:** check your account type against the Data usage page.
- **Forgetting local transcripts** → secrets Claude read stay on disk in plaintext. **Fix:** deny reads of secret files; set `cleanupPeriodDays`; protect your machine.
- **Trusting every folder you open** → trust lets git and Claude Code run programs named in the repo's configuration. **Fix:** only trust code you trust.
- **Adding MCP servers casually** → each can read data and take actions. **Fix:** treat them like dependencies: review, pin, remove unused ones.
- **Sending `/feedback` with sensitive sessions** → the transcript is kept for 5 years. **Fix:** check the scope and contents before you confirm.

## Senior-engineer tips

- **Match the setup to the sensitivity.** Personal side project: defaults. Client code: commercial account, deny rules, sandbox, short retention. Regulated data: talk to your organization about Enterprise, ZDR and managed settings.
- **Keep the official pages as your source.** Policies change; link to them in your team docs rather than copying numbers.
- **Defence in depth beats any single control.** Permissions, deny rules, sandbox, containers for unattended runs, review, and monitoring. No one layer is enough.
- **Make untrusted input explicit.** When Claude reads web pages, issues or third-party code, assume they may contain instructions, and keep automatic modes on a tight leash there.
- **Plan for the report, not just the prevention.** Know how to report a Claude Code vulnerability (HackerOne) and how your team reports suspicious behaviour (`/feedback`).

## Try it yourself

- [ ] Write down the training policy and retention that apply to your account. *(done when: both are in `NOTES.md` with links to the docs)*
- [ ] Set `cleanupPeriodDays` and telemetry options deliberately (even if you keep the defaults). *(done when: decision recorded)*
- [ ] List every MCP server available to your sessions and where it's configured. *(done when: the list is complete and unused ones are removed)*
- [ ] Write the one-page "how we use Claude Code safely" note for your project. *(done when: a teammate could follow it)*

## Check your understanding

1. What's the foundation of Claude Code's security model?
2. Name three built-in protections against prompt injection or harmful actions.
3. What's the training policy difference between a Pro account and a Team account?
4. Where are local transcripts stored, in what form, and for how long by default?
5. Which single environment variable turns off all non-essential traffic?

<details>
<summary>Answers</summary>

1. Permissions: permission modes (auto's classifier, Manual's approvals), allow/ask/deny rules (deny applies in every mode), plus the sandbox and trust prompts.
2. Any three: the sandboxed Bash tool; the working directory boundary; prompts for commands it can't analyse; fail-closed matching; network request approval; web page summaries via a separate model call; trust verification for folders and MCP servers.
3. Pro (consumer) data is used for training only when the training setting is on; Team (commercial) code and prompts aren't used for training unless the customer opts in.
4. In `~/.claude/projects/`, in plaintext, for 30 days by default (`cleanupPeriodDays`).
5. `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Deny rules, sandbox, trust prompts | Core protections ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md)–[2.8](../../02-memory-and-configuration/08-sandboxing/README.md)) |
| `/permissions` | Audit your rules |
| `/mcp` | Review connected MCP servers |
| `cleanupPeriodDays` | Local transcript retention (default 30 days) |
| `DISABLE_TELEMETRY=1` | Turn off metrics |
| `DISABLE_ERROR_REPORTING=1` | Turn off error reports |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` | Turn off all non-essential traffic |
| `DISABLE_FEEDBACK_COMMAND=1` | Turn off `/feedback` |
| `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1` | Turn off session surveys |
| HackerOne (via the Security page) | Report a Claude Code vulnerability |

## Sources

**Official docs:**

- [Security](https://code.claude.com/docs/en/security.md): security foundation, permission-based architecture, built-in protections, prompt injection, MCP security, cloud execution security, best practices, reporting
- [Data usage](https://code.claude.com/docs/en/data-usage.md): training policy, retention, data flow, telemetry, feedback, surveys, defaults by provider, WebFetch safety check

**Video companion (Udemy):** lectures 132–142 (Production Readiness: guardrails, monitoring, audit logs).

---

[⬅ Security guidance and scans](../04-security-scanning/README.md) · [⬆ Phase 5](../README.md) · [Managed Code Review ➡](../06-managed-code-review/README.md)
