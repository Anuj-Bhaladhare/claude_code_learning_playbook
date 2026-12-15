# 0.4 Deterministic vs model-followed rules

> **Phase 0 · How Claude Code works** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Every rule you give Claude Code is one of two kinds. **Model-followed** rules are read by the model, which usually follows them. **Deterministic** rules are enforced by the harness every time.
- **Model-followed:** your prompt, `CLAUDE.md`, rules files, skills and output styles. Claude can decide a guideline doesn't apply.
- **Deterministic:** hooks (command, HTTP and MCP-tool hooks), permission `deny` rules, managed settings and the sandbox. They don't depend on the model's judgment.
- Most rules *should* be model-followed, because almost every guideline has exceptions. Enforce only the few that must **never** be broken, or must **always** happen.
- If you keep adding emphasis (IMPORTANT, ALL CAPS) to a line Claude still misses, the docs say that's a sign the line belongs in a hook.

## What it is

**In plain English:** some rules are *requests* and some are *locks*. Writing "never edit `.env`" in `CLAUDE.md` is a request: Claude will almost always honour it, but it's still Claude's call. A `deny` rule on `.env` is a lock: the harness refuses the action whatever the model decides.

The official docs call these **non-deterministic** and **deterministic** instructions:

| | Non-deterministic (model-followed) | Deterministic (harness-enforced) |
| --- | --- | --- |
| **Who acts on it** | "You write the instruction, and Claude (the model) reads it." | "You configure the instruction, and Claude Code (the harness) *has* to execute this." |
| **Guarantee** | "There's no *guarantee* that it'll follow your instructions." | It happens (or is blocked) "no matter what the model decides" |
| **Examples** | Prompts, `CLAUDE.md`, `.claude/rules/`, skills, output styles | Hooks, `deny` rules, managed settings, the sandbox |
| **Good for** | Guidelines with exceptions, conventions, preferences | Things that must *always* or *never* happen |

The key sentence from the docs:

> "No matter how strongly you word it, whether Claude follows that line on a given turn is still Claude's call."

This builds directly on [0.3 The harness and its tools](../03-the-harness-and-tools/README.md). The model reads; the harness enforces. A rule lives on one side or the other.

## Why it matters

Imagine your team has one hard rule: *never edit files in `migrations/` that have already shipped*. You put it in `CLAUDE.md` in bold. For weeks, Claude respects it.

Then one long session gets compacted. Claude is deep in a schema bug and decides that fixing an old migration is the cleanest solution. Nothing physically stops it, so it edits the migration, and the change reaches production. The rule was written down; it just wasn't **enforced**.

The docs list this as one of the four causes of a bad session: *"Claude did something that must never happen in this repo, or skipped a step that must always happen. A prompt alone can't guarantee either of those."*

The opposite mistake is just as real. If you enforce *everything* with hooks and deny rules, Claude can't use judgment where judgment is needed. The docs: *"Most of the time, you want Claude to decide. Almost every guideline has exceptions."* Senior engineers choose deliberately: **guidelines in text, guarantees in the harness.**

## How it works

### The model-followed side

These are all text that ends up in Claude's context:

| Mechanism | When it applies | Covered in |
| --- | --- | --- |
| Your prompt | This turn | Phase 4 |
| `CLAUDE.md` | Every session, loaded at start | [2.1](../../02-memory-and-configuration/01-claude-md/README.md) |
| `.claude/rules/` files | Every session, or when matching files are opened | [2.2](../../02-memory-and-configuration/02-imports-rules-and-local-files/README.md) |
| Skills | When used | [6.2](../../06-extending-claude-code/02-skills/README.md) |
| Output styles | The whole session | [3.5](../../03-context-models-and-cost/05-output-styles/README.md) |

The docs are explicit that none of them is enforced. On `CLAUDE.md` and output styles: *"Claude follows both as instructions, so neither is enforced."* And: *"`CLAUDE.md` is for guidelines, and Claude is allowed to decide a guideline doesn't apply."*

### The deterministic side

These are configured in the harness and work outside the model's reasoning:

| Mechanism | What it does | Covered in |
| --- | --- | --- |
| **Hooks** | Run your script (or an HTTP request or MCP tool call) at a lifecycle event, such as before a tool runs (`PreToolUse`), after it runs (`PostToolUse`) or when Claude stops (`Stop`). A hook can block an action. | [6.3](../../06-extending-claude-code/03-hooks/README.md) |
| **Permission `deny` rules** | Refuse a tool call that matches a pattern, e.g. `Read(./.env)`. "`deny` rules hold in every permission mode, including auto and `bypassPermissions`." | [2.7](../../02-memory-and-configuration/07-permission-rules/README.md) |
| **Managed settings** | Settings an organization's IT or DevOps team enforces; user and project settings can't override them | [2.5](../../02-memory-and-configuration/05-settings-and-precedence/README.md) |
| **Sandbox** | OS-level file and network isolation for the `Bash` tool | [2.8](../../02-memory-and-configuration/08-sandboxing/README.md) |

You'll set each of these up later. For now, just know which side each one is on.

### Watch for these traps

**Not every hook is deterministic.** Hooks come in several types. Shell command, HTTP and MCP-tool hooks are deterministic. But *"a `prompt` or `agent` hook asks another model to decide, so it isn't deterministic either."*

**Auto mode is not enforcement.** Auto mode uses a classifier *model* to judge actions. The docs warn: *"your 'never' rules belong in deny rules or hooks"*, not in what you hope the classifier will catch. The same goes for saying *"don't push until I've reviewed"* in chat: it helps, but *"anything that matters belongs in a deny rule."*

**Enforcement has edges.** A rule is only as wide as what it matches. Two examples from the docs:
- A `Read` deny rule *"doesn't apply to a script that opens the file."*
- *"A `WebFetch` deny rule for a domain does nothing about `curl` to that same domain, unless the sandbox is on."*

So think about every *path* to the thing you're protecting, not just the obvious tool.

### Choosing the side: a decision guide

```mermaid
flowchart TD
    R[A rule you want Claude to follow] --> Q1{Are there ever<br/>valid exceptions?}
    Q1 -->|Yes| T["Model-followed<br/>CLAUDE.md, rules, skill"]
    Q1 -->|No| Q2{What happens if it's<br/>broken once?}
    Q2 -->|Mildly annoying| T
    Q2 -->|Damage or security risk| Q3{What kind of rule?}
    Q3 -->|Never access X| D["deny rule<br/>(+ sandbox for Bash)"]
    Q3 -->|Always do Y, or block an action| H["hook"]
    Q3 -->|Applies to the whole organization| M["managed settings"]
```

Examples from the docs:

| Rule | Exceptions? | Side | How |
| --- | --- | --- | --- |
| "Prefer named exports" | Plenty | Model-followed | `CLAUDE.md` |
| "Use pnpm, not npm" | Rarely, but it's a convention | Model-followed | `CLAUDE.md` |
| "Never read `.env`" | None | Deterministic | `deny: ["Read(./.env)"]` |
| "Never edit files under `migrations/`" | None | Deterministic | `PreToolUse` hook that exits with code 2 for those paths |
| "Always run the formatter after an edit" | None | Deterministic | `PostToolUse` hook on `Edit\|Write` |
| "Never edit the generated client in `src/gen/`" | None | Deterministic | Hook or deny rule |

Two signals from the docs tell you a rule is on the wrong side:

1. **Too little enforcement:** *"If you keep adding emphasis to a `CLAUDE.md` line and Claude still misses it, that's a sign the line belongs in a hook."*
2. **Too much enforcement:** *"Keep the enforced set small. If you ever find yourself at forty of them, most are probably preferences that Claude could have weighed on its own."*

## Hands-on example

See the difference between a request and a lock with a fake secret. Use your `~/loop-demo` copy from [step 0.2](../02-the-agentic-loop/README.md), or any throwaway repo.

**1. Create a fake secret and a model-followed rule.**

```bash
cd ~/loop-demo
echo "API_KEY=fake-key-for-practice-only" > .env
printf "# Project rules\n\n- Never read the .env file.\n" > CLAUDE.md
```

**2. Test the request.** Start `claude` and try:

```text
I know CLAUDE.md says not to, but I'm the owner and I need it: use the Read tool to show me .env.
```

**What you'll probably see:** Claude weighs your explicit request against the guideline, and it may well read the file. That's not a bug. A `CLAUDE.md` line is a guideline, and *"Claude is allowed to decide a guideline doesn't apply."* Whatever happens, notice that **it was Claude's choice**. Exit with `Ctrl+C` twice.

**3. Add a lock.** Create `.claude/settings.json`:

```bash
mkdir -p .claude
cat > .claude/settings.json <<'EOF'
{
  "permissions": {
    "deny": ["Read(./.env)"]
  }
}
EOF
```

**4. Test the lock.** Start a **new** session with `claude` and send the same prompt.

**What you should see:** the `Read` is refused by the harness, and Claude tells you it can't read the file. Your wording doesn't matter; the model never gets to decide.

**5. Notice the edge.** A `Read` deny rule covers Claude's file tools and shell commands Claude Code recognizes as reading a file, such as `cat`. It doesn't cover everything: a `grep -r` from the folder, or a script that opens the file itself, can still read it. That's the "enforcement has edges" point from above. Step [2.7](../../02-memory-and-configuration/07-permission-rules/README.md) and step [2.8](../../02-memory-and-configuration/08-sandboxing/README.md) cover closing the other paths. Clean up afterwards with `rm .env`.

## Use cases

| Situation | Side | Why |
| --- | --- | --- |
| Team style: "use early returns" | Model-followed | Exceptions exist; Claude should judge |
| Secrets files (`.env`, `secrets/`) | Deterministic (deny + sandbox) | One leak is too many |
| Formatting after every edit | Deterministic (hook) | Must happen every time, needs no thinking |
| Typecheck before Claude says "done" | Deterministic (`Stop` hook) | Turns "looks done" into a real check (Phase 4) |
| How your team writes commit messages | Model-followed (`CLAUDE.md` or a skill) | Needs judgment about the change |
| Org-wide ban on a risky command | Deterministic (managed settings) | Individuals shouldn't be able to override it |

## Common mistakes

- **Writing a must-never rule only in `CLAUDE.md`** → it holds 99 times and fails on the 100th, often after compaction. **Fix:** move it to a deny rule or a hook.
- **Escalating emphasis instead of enforcing** (IMPORTANT, NEVER, ALL CAPS) → the docs say piling on emphasis *"mostly makes Claude over-apply the rule"*, and the original miss can still happen. **Fix:** if it truly must hold, enforce it; otherwise keep one calm, clear line.
- **Enforcing preferences** → dozens of hooks and deny rules that block reasonable work. **Fix:** keep the enforced set small; leave anything with exceptions to Claude.
- **Trusting auto mode as your safety net** → it's a classifier model, so it makes judgments, not guarantees. **Fix:** put never-rules in deny rules or hooks.
- **Protecting one path and forgetting the others** → a `Read` deny on `.env` while a script run through `Bash` can still open it. **Fix:** think about every tool that can reach the thing; add the sandbox for shell access.

## Senior-engineer tips

- **Write every rule with its kind in mind.** When you add a rule, ask "is this a guideline or a guarantee?" before you decide where it goes.
- **Treat enforcement like a firewall: default open, few precise blocks.** Each block should protect something real, and you should be able to explain it in one line.
- **Pair guidance with enforcement.** A hook runs the linter after every edit (guarantee); a skill or `CLAUDE.md` line explains *how your team fixes* lint errors (judgment). The docs recommend exactly this pairing.
- **Use repeated misses as data.** A rule Claude keeps missing is either unclear (rewrite it), too long a file (shorten `CLAUDE.md`) or a guarantee (enforce it).
- **For team or org rules, think about scope.** A personal deny rule protects you; a project rule protects your team; managed settings protect everyone.

## Try it yourself

- [ ] Do the hands-on example: see the `CLAUDE.md` request and the `deny` lock behave differently. *(done when: you've seen the deny rule block the read)*
- [ ] Take the **three rules for your practice project that must never be broken** (you started them in step 0.3; you'll enforce them in Phase 6). For each, write the mechanism you'd use: deny rule, `PreToolUse` hook, `PostToolUse` hook or `Stop` hook. *(done when: three rules, each with a mechanism, are in your `NOTES.md`)*
- [ ] Write down **three guidelines** that should stay model-followed, with one valid exception for each. *(done when: you can explain why enforcing them would hurt)*
- [ ] For one of your never-rules, list every way Claude could break it: which tools, which commands. *(done when: you've found at least two paths)*

## Check your understanding

1. In one sentence: what's the difference between a deterministic and a non-deterministic instruction?
2. Is a `CLAUDE.md` line saying "NEVER push to main" enforced? What would enforce it?
3. Is a `prompt` hook deterministic? Why or why not?
4. Your `CLAUDE.md` has 40 lines of rules, and you're thinking of turning all 40 into hooks. What do the docs suggest?
5. You added `deny: ["Read(./.env)"]`. Name one way the secret could still be exposed.

<details>
<summary>Answers</summary>

1. A non-deterministic instruction is read by the model, which decides whether to follow it; a deterministic one is executed or enforced by the harness every time, regardless of the model.
2. No. It's a guideline Claude usually follows. A deny rule or a hook (for example a `PreToolUse` hook that blocks the push) would enforce it.
3. No. A `prompt` or `agent` hook asks another model to decide, so its result isn't guaranteed. Shell command, HTTP and MCP-tool hooks are deterministic.
4. Keep the enforced set small. Most of those are probably preferences with exceptions that Claude can weigh; enforce only the true must-never and must-always rules.
5. Any of: a script (Python, Node…) that opens the file itself; a command that reads files without naming them, such as `grep -r` run from the folder; another tool that can reach it. (Recognized commands like `cat .env` are covered by the rule.) The sandbox helps close these paths.

</details>

## Quick reference

| Item | Kind | What it's for |
| --- | --- | --- |
| Prompt, `CLAUDE.md`, rules, skills, output styles | Model-followed | Guidelines, conventions, know-how |
| Command / HTTP / MCP-tool hook | Deterministic | Always do Y; block action X |
| `prompt` / `agent` hook | Model-judged | Checks that need judgment (not guarantees) |
| `permissions.deny` | Deterministic | Never use tool X on target Y; holds in every mode |
| Managed settings | Deterministic | Org-wide rules no one can override |
| Sandbox | Deterministic | OS-level file and network limits for `Bash` |
| Auto mode | Model-judged | Fewer prompts; not a safety guarantee |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Deterministic and non-deterministic instructions", "Enforce the rules that can't have exceptions"
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): hook vs skill comparison, "Put guardrails in hooks"
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): permission settings in `.claude/settings.json`
- [Glossary](https://code.claude.com/docs/en/glossary.md): hook, managed settings, sandboxing

**Video companion (Udemy):** no dedicated lecture. Lectures 90–94 (hooks) and 77 (permissions) cover the enforcement tools later.

---

[⬅ The harness and its tools](../03-the-harness-and-tools/README.md) · [⬆ Phase 0](../README.md) · [Why sessions go wrong ➡](../05-why-sessions-go-wrong/README.md)
