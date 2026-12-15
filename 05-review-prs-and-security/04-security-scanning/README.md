# 5.4 Security guidance and scans

> **Phase 5 · Code review, pull requests and security** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Three security tools, for three moments:
  - **while Claude writes:** the **security-guidance plugin** flags risky code on every edit, at the end of every turn, and on each commit or push Claude makes;
  - **on your branch, on demand:** **`/security-review`**, a one-time security pass on the current branch's changes;
  - **on the whole codebase:** the **Claude Security plugin** (`/claude-security`), a multi-agent scan with independently reviewed findings and **patches you apply yourself**.
- Install the plugins from the official marketplace:
  - `/plugin install security-guidance@claude-plugins-official`
  - `/plugin install claude-security@claude-plugins-official`
- Neither plugin blocks writes or commits, and *"Patches are never applied automatically."* You decide.
- Fix every high-severity finding **with a regression test**, as in [4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md).
- These are **one layer of defence in depth**, not a guarantee. Scans are nondeterministic, so run them regularly.

## What it is

**In plain English:** a normal code review asks "does this work?". A security review asks "how could someone abuse this?". Claude Code gives you three ways to ask the second question, from a quick nudge while code is being written to a deep audit of the whole repository.

| Tool | When | What it does |
| --- | --- | --- |
| **security-guidance plugin** | Continuously, while Claude writes | Pattern checks on each edit; a model review of each turn's diff; a deeper review on each commit or push Claude runs. Built entirely on hooks. |
| **`/security-review`** | On demand | *"One-time security pass on the current branch, run when you ask"* (needs an `origin` remote) |
| **Claude Security plugin** | On demand, periodically | Multi-agent scan of the whole repo or a diff; independently reviewed findings; drafted patches; threat modelling |

## Why it matters

Most security bugs aren't exotic. They're an `innerHTML` with user input, a missing authorization check on one new endpoint, a SQL string built with concatenation, a secret in a workflow file. AI-written code can introduce these as easily as human-written code, and faster.

Catching them while the code is written is cheapest. Catching them in a branch review is next best. A periodic whole-codebase scan finds the ones that were already there. A senior engineer uses all three, and never assumes that "no findings" means "secure".

## How it works

### 1. While Claude writes: the security-guidance plugin

**Install** (Python 3.7+ needed; 3.10+ for the commit review; a git repo for the model reviews):

```text
/plugin install security-guidance@claude-plugins-official
```

If the marketplace isn't found, run `/plugin marketplace add anthropics/claude-plugins-official` first.

**Three layers** (from the docs):

| Layer | When | How |
| --- | --- | --- |
| **Per file edit** | Every edit | Pattern match, no model call. Flags e.g. dynamic code execution (`eval(`, `new Function`, `os.system`, `child_process.exec`), unsafe deserialization (`pickle`), DOM injection (`dangerouslySetInnerHTML`, `.innerHTML =`, `document.write`), and files under `.github/workflows/` |
| **End of each turn** | After Claude finishes | A background model review of the turn's git diff: authorization bypass, insecure direct object references, injection, server-side request forgery, weak cryptography |
| **Each `git commit` / `git push` Claude runs** | On commit or push | A deeper review that reads the surrounding code (capped at 20 per rolling hour) |

**How it works in practice:** warnings and findings are added to Claude's context, so Claude can fix the problem in its next step. *"You see both the finding and Claude's resolution directly in your session."* But *"None of the layers block writes or commits."*

**Customise it:**
- Add project-specific patterns in `.claude/security-patterns.yaml`.
- Add guidance for the model reviews in `.claude/claude-security-guidance.md`, e.g. "all tenant data must be filtered by `org_id`".

**For the team:** enable it in `.claude/settings.json` under `enabledPlugins` (`"security-guidance@claude-plugins-official": true`). Each teammate still installs it.

**Cost:** the per-edit check costs nothing; the model reviews count toward usage. It's available on all plans.

### 2. On your branch: `/security-review`

```text
/security-review
```

A one-time security pass over **the changes on your current branch**, run when you ask. It needs an `origin` remote. Use it before opening a PR that touches anything security-sensitive.

### 3. On the whole codebase: the Claude Security plugin

**Install** (Python 3.9+ as `python3`; git for change scans and patches):

```text
/plugin install claude-security@claude-plugins-official
```

On Pro, the docs say to turn on **Dynamic workflows** in `/config` first.

**Scan.** Agents *"map your architecture, hunt for vulnerabilities, and independently review every finding before writing the report."*

| Command | Scans |
| --- | --- |
| `/claude-security` | Opens a menu: Scan codebase, Suggest patches, and more |
| `/claude-security scan my branch` | Only your branch's changes |
| `/claude-security scan commit abc1234` | One commit |
| `/claude-security scan my public API code at high` | One area, at `high` effort (`low`, `medium` default, `high`) |
| `/claude-security:threat-model` | Create a threat model |
| `/claude-security:attack-surface-analysis` | Analyse the attack surface |
| `/claude-security triage results.sarif` | Triage another scanner's findings |

**Results** go into a timestamped `CLAUDE-SECURITY-<timestamp>/` folder:
- `CLAUDE-SECURITY-RESULTS.md`: each finding has an ID such as `F1`, plus impact, exploit scenario, severity, confidence and recommendation;
- the same results as JSONL and SARIF 2.1.0 (with CWE categories), for other tools.

**Fix.** Run `/claude-security` → **Suggest patches**, or ask *"fix finding F3"*.
- Each patch is drafted in a scratch copy.
- An independent agent must vouch that it fixes its one finding, adds no new vulnerability and leaves behaviour otherwise unchanged. If it can't, you get a note instead of a patch.
- Patches land in `patches/F<n>.patch`. Apply each in its own PR:

```bash
git -C "$(git rev-parse --show-toplevel)" apply CLAUDE-SECURITY-<timestamp>/patches/F1.patch
```

*"Patches are never applied automatically."*

**Limits:**
- *"Two scans of the same code can surface different findings. Run scans regularly."*
- Scans may use a significant number of tokens; cost grows with repo size, effort and model.
- Scope large repos to one area.
- Only scan code you own or have permission to test.

### Putting it together

```mermaid
flowchart LR
    W["While writing<br/>security-guidance plugin"] --> B["Before the PR<br/>/security-review"]
    B --> P["Periodically<br/>/claude-security scan"]
    P --> F["Fix: patch + regression test<br/>one PR per finding"]
```

## Hands-on example

Use your practice project, on a branch, with a clean working tree.

**1. Install the guidance plugin and see it work.**

```text
/plugin install security-guidance@claude-plugins-official
```

Ask for something that should trigger a pattern:

```text
Add a debug page that renders the "message" query parameter as HTML using innerHTML.
```

**What you should see:** a security warning in Claude's context, and Claude choosing a safer approach or explaining the risk. Revert the change afterwards.

**2. Review your branch.**

```text
/security-review
```

Read the findings, if any.

**3. Run a full scan** (the syllabus exercise).

```text
/plugin install claude-security@claude-plugins-official
```

```text
/claude-security
```

Choose **Scan codebase** (scope it to your API folder if the repo is large). Open `CLAUDE-SECURITY-RESULTS.md` when it finishes.

**4. Fix every high-severity finding with a regression test.** For each one:

```text
For finding F1: write a failing test that demonstrates the vulnerability, run it and show me
it fails. Then suggest a patch.
```

Apply the patch (or let Claude implement the fix), run the test until it passes, and open **one PR per finding**. Review each with `/code-review` ([5.1](../01-local-code-review/README.md)).

**5. Add project guidance.** Create `.claude/claude-security-guidance.md` with one rule specific to your app (for example, how tenant isolation works), so future reviews check it.

## Use cases

| Situation | Tool |
| --- | --- |
| Everyday coding with Claude | security-guidance plugin, always on |
| A PR touching auth, input handling or file uploads | `/security-review` before opening it |
| Quarterly or pre-launch audit | `/claude-security` full scan |
| Onboarding to an unfamiliar service | `/claude-security:threat-model` |
| Another scanner produced 300 findings | `/claude-security triage results.sarif` |
| Continuous scanning of PRs | The docs' GitHub Actions setup for Claude Security (Phase 8) |

## Common mistakes

- **Expecting the plugins to block bad code** → they warn and inform; *"None of the layers block writes or commits."* **Fix:** read the findings; enforce must-nevers with hooks and permissions (Phase 6).
- **Applying patches in bulk** → hard to review, hard to revert. **Fix:** one patch, one test, one PR.
- **Fixing without a regression test** → the vulnerability can come back silently. **Fix:** a failing test first, every time.
- **Scanning once and declaring victory** → scans are nondeterministic and code keeps changing. **Fix:** scan regularly; scan risky branches.
- **Treating "no findings" as "secure"** → models miss issues. **Fix:** defence in depth: reviews, tests, permissions, sandbox, and human judgment on sensitive areas.

## Senior-engineer tips

- **Teach the reviewers your threat model.** One paragraph in `.claude/claude-security-guidance.md` about tenants, roles and trust boundaries makes every model review sharper.
- **Treat security findings like incidents.** Severity, owner, regression test, PR, and a note on how it got in (a missing pattern? a missing rule?).
- **Turn repeated findings into prevention.** A finding that keeps appearing becomes a `CLAUDE.md` rule, a custom pattern, a hook, or a deny rule.
- **Scope scans to what changed most.** Full scans of huge repos are expensive. Scan the risky areas deeply and the rest less often.
- **Only scan what you're allowed to.** The docs are explicit: code you own or have permission to test.

## Try it yourself

- [ ] Install the security-guidance plugin and trigger one warning on purpose. *(done when: you've seen the warning and Claude's response)*
- [ ] Run `/security-review` on one branch before opening its PR. *(done when: findings handled or none found)*
- [ ] Run a security scan and fix every high-severity finding with a regression test (the syllabus exercise). *(done when: one PR per finding, each with a test that failed first)*
- [ ] Add one project-specific rule to `.claude/claude-security-guidance.md`. *(done when: committed)*

## Check your understanding

1. What are the three tools, and when does each run?
2. What are the security-guidance plugin's three layers? Does it block commits?
3. What's the difference between `/security-review` and the Claude Security plugin?
4. Where do Claude Security results go, and how are patches applied?
5. Why fix each finding with a regression test in its own PR?

<details>
<summary>Answers</summary>

1. The security-guidance plugin (continuously while Claude writes), `/security-review` (on demand, on the current branch's changes), and the Claude Security plugin (on demand: a multi-agent scan of the whole repo or a diff).
2. A pattern check on each edit, a model review of each turn's diff, and a deeper review on each commit or push Claude runs. No: none of the layers block writes or commits.
3. `/security-review` is a one-time pass over the current branch's changes. Claude Security is a deep multi-agent scan (whole repo or a diff) with independently reviewed findings, patches, threat models and more.
4. In a `CLAUDE-SECURITY-<timestamp>/` folder (results in Markdown, JSONL and SARIF). Patches are drafted into `patches/` and applied by you with `git apply`; they're never applied automatically.
5. The test proves the vulnerability existed and stays fixed; a separate PR keeps each fix small, reviewable and easy to revert.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/plugin install security-guidance@claude-plugins-official` | Install the write-time guidance plugin |
| `.claude/security-patterns.yaml` | Custom per-edit patterns |
| `.claude/claude-security-guidance.md` | Guidance for the model reviews |
| `/security-review` | Security pass on the current branch |
| `/plugin install claude-security@claude-plugins-official` | Install the scanner |
| `/claude-security` | Scan menu (scan, suggest patches) |
| `/claude-security scan my branch` | Scan only your changes |
| `/claude-security:threat-model` | Threat model |
| `CLAUDE-SECURITY-<timestamp>/` | Results and patches |
| `git apply …/patches/F1.patch` | Apply a patch yourself |

## Sources

**Official docs:**

- [Catch security issues as Claude writes code](https://code.claude.com/docs/en/security-guidance.md): install, the three check layers, custom rules, cost, how it fits with other tools (including `/security-review`)
- [Scan your codebase for vulnerabilities](https://code.claude.com/docs/en/claude-security.md): install, scanning, effort, results, patches, threat models, attack surface, triage, limits
- [Commands](https://code.claude.com/docs/en/commands.md): `/security-review`

**Video companion (Udemy):** no dedicated lecture. Production readiness (132–142) covers guardrails.

---

[⬅ Ultrareview](../03-ultrareview/README.md) · [⬆ Phase 5](../README.md) · [Security model and data usage ➡](../05-security-model-and-data/README.md)
