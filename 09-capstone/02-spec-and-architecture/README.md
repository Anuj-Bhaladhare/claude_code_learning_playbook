# 9.2 Spec and architecture

> **Phase 9 · Capstone and portfolio** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~11 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Write the capstone's **`SPEC.md` through the interview prompt** from Best practices: *"Interview me until you could write the spec, then write it to SPEC.md."* Then start a **fresh session** to plan from it ([4.4](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/README.md)).
- The product spec covers the **whole v1**: users, core loop, features with acceptance criteria, data model, API surface, non-functional needs and out-of-scope items. Each feature PR later gets its own small spec or a section of this one.
- Record your biggest technical choice as an **architecture decision record (ADR)** in `docs/adr/0001-<title>.md`: context, options, decision, consequences. ADRs are a common engineering practice, not a Claude Code feature.
- Use Claude to **lay out options and argue against your choice**, in plan mode or a read-only session. You decide and sign the ADR.
- Commit both before any feature code. They're the reference every later session reads, and the first evidence in your portfolio.

## What it is

In plain words: before Claude writes code for two weeks, you write down **what** you're building (the spec) and **how it's built at the top level** (the architecture decision). Both are short documents in the repository.

**`SPEC.md`:** the product spec. You met specs for single features in [4.4](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/README.md). The capstone spec is the same idea for the whole of version 1.

**ADR (architecture decision record):** a one-page note about one important decision, such as "Next.js with server actions vs a separate REST API", saved in `docs/adr/`. Each ADR explains the context, the options considered, the decision and its consequences. Teams keep them so later readers, human or Claude, understand *why* the code looks the way it does.

## Why it matters

Without a spec, each feature session reinvents the product a little. One session stores dates in UTC, another in local time. One returns errors as `{ message }`, another as `{ error: { ... } }`. By PR 8 you're fixing inconsistencies instead of building.

Without an ADR, the big decisions are invisible. Two weeks later you can't remember why you chose a separate API server, and Claude, reading the code, can't know either. When it suggests "simplifying" by merging it into the frontend, you have no written reason to say no.

The docs' Best practices make the general point: tell Claude what it can't see. Decisions and requirements that live only in your head are exactly that.

## How it works

### The spec: interview, then a fresh session

From [4.4](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/README.md): let Claude interview you, because it asks the questions you'd forget.

```mermaid
flowchart LR
    B[docs/brief.md<br/>from 9.1] --> I["Session 1: interview<br/>→ SPEC.md"]
    I --> R[You review and edit SPEC.md]
    R --> A["Session 2: plan mode<br/>options → ADR"]
    A --> C[Commit brief, SPEC.md, ADR]
```

What a capstone `SPEC.md` should contain:

| Section | Contents |
| --- | --- |
| Users and core loop | From your brief |
| Features | Each with "done when" acceptance criteria you could test |
| Data model | Main entities and relationships (no SQL yet) |
| API surface | Endpoints or actions, inputs, outputs, error shape |
| Non-functional | Auth rules, who can see what, performance expectations, accessibility |
| Integration | The external system, what it's used for, test-mode setup |
| Out of scope | Copied from your brief, plus anything the interview surfaced |
| Open questions | Anything you decided to defer |

Use the template from 4.4: [SPEC.template.md](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/examples/SPEC.template.md).

### The ADR: options, then your decision

Plan mode is the right place for architecture: Claude reads and proposes, but doesn't edit. Start it with `claude --permission-mode plan`, or press `Shift+Tab` until the status bar shows `⏸ plan mode on`.

Good capstone ADR topics (pick the one that matters most for your product):

- Framework shape: Next.js full-stack vs a React SPA plus a separate API.
- Database access: an ORM vs a query builder vs plain SQL, and the migration tool.
- Auth: a library or hosted provider vs your own sessions.
- Where the integration runs: on request, or in a background job.

The ADR template is in [examples/0001-adr-template.md](examples/0001-adr-template.md). It has one section most ADRs don't: **How Claude helped**, so the record shows your judgment.

### Point `CLAUDE.md` at them

In 9.3 you'll add two lines to `CLAUDE.md`, so every session knows these documents exist without loading them all the time:

```markdown
- The product spec is in SPEC.md. Read the relevant section before changing a feature.
- Architecture decisions are in docs/adr/. Don't change an accepted decision without a new ADR.
```

## Hands-on example

**1. Create the repository** with your brief:

```bash
mkdir standup && cd standup && git init
mkdir -p docs/adr
cp <path>/brief.md docs/brief.md
git add docs && git commit -m "Add capstone brief"
```

**2. Interview session.** Start `claude` and type:

```text
Read docs/brief.md. Interview me until you could write the spec for version 1,
then write it to SPEC.md. Use the structure in
<path-to-playbook>/04-everyday-engineering-workflow/04-spec-and-plan-mode/examples/SPEC.template.md.
Ask about edge cases, permissions and error states. Don't write any code.
```

Answer the questions. Push back when Claude adds features: *"That's out of scope for v1; add it to Out of scope."*

**3. Review the spec yourself.** Read every acceptance criterion and ask: *could a test check this?* Rewrite vague ones ("fast", "easy") into checkable ones ("the team feed loads in under 1 second with 50 updates").

**4. Architecture session.** Run `/clear` (or start a new session), switch to plan mode, then:

```text
Read SPEC.md. I need to decide how to structure the app: Next.js full-stack with
server actions, or a React SPA with a separate REST API. List the options with
pros and cons for THIS spec, a two-week timeline and free-tier hosting.
Then argue against whichever option you'd recommend.
```

**5. Decide and write the ADR.** You choose. Then leave plan mode (`Shift+Tab`) and ask Claude to draft it:

```text
Write docs/adr/0001-app-structure.md using the template at
<path-to-playbook>/09-capstone/02-spec-and-architecture/examples/0001-adr-template.md.
Decision: <your choice>. Reasons: <your reasons>. Fill "How Claude helped" honestly,
including where I disagreed with you.
```

Read it, fix anything that isn't your reasoning, and set **Status: Accepted**.

**6. Commit:**

```bash
git add SPEC.md docs/adr && git commit -m "Add v1 spec and ADR 0001"
```

## Use cases

| Situation | Write |
| --- | --- |
| Choosing the app's overall shape | ADR 0001 |
| Choosing the auth approach | An ADR, if it's not obvious |
| A feature with tricky rules (permissions, billing states) | A detailed section in `SPEC.md`, or a feature spec |
| Changing a decision mid-project | A new ADR that supersedes the old one, not an edit |
| A small, obvious choice (a date library) | Nothing; not every choice needs an ADR |

## Common mistakes

- **Letting Claude write the spec without the interview.** → A generic spec full of features you didn't ask for. **Fix:** the interview prompt, and you answer every question.
- **Building in the interview session.** → The context is full of Q&A; the build drifts. **Fix:** fresh session after `SPEC.md` is written.
- **Untestable acceptance criteria.** → "Done" becomes a feeling. **Fix:** every criterion should be checkable by a test or a look at the app.
- **An ADR with one option.** → It records a choice, not a decision. **Fix:** at least two real options with honest trade-offs.
- **Letting Claude decide the architecture.** → The ADR shows no judgment. **Fix:** Claude lists and argues; you decide, and the ADR says why.
- **Editing an accepted ADR when you change your mind.** → The history of the decision is lost. **Fix:** a new ADR that supersedes it.

## Senior-engineer tips

- **Ask Claude to argue against you.** "Argue against the option you'd recommend" surfaces the risks a friendly answer hides.
- **Prefer boring choices.** Two weeks and a free tier reward well-known tools that Claude also knows well.
- **The spec is a living document; the ADR is a record.** Update `SPEC.md` when requirements change (in the same PR as the change). Don't rewrite ADRs; add new ones.
- **Write for the next session.** Every future Claude session starts with no memory of this conversation. `SPEC.md` and the ADR are how you hand over.

## Try it yourself

- [ ] Write `SPEC.md` through the interview prompt and review every acceptance criterion. *(done when: each criterion is something a test or a quick look could check)*
- [ ] Write ADR 0001 for your biggest technical decision, with at least two options and a "How Claude helped" section. *(done when: it's marked Accepted)*
- [ ] Commit both before any application code. *(done when: they're the first commits after the brief, the first part of the syllabus checklist)*

## Check your understanding

1. What's the docs' interview prompt, and why start a fresh session afterwards?
2. What's the difference between `SPEC.md` and an ADR?
3. Why use plan mode for the architecture discussion?
4. You change your mind about an accepted decision. What do you do with the ADR?

<details>
<summary>Answers</summary>

1. *"Interview me until you could write the spec, then write it to SPEC.md."* A fresh session builds from the written spec with a clean context, instead of a context full of interview back-and-forth.
2. `SPEC.md` says what the product does and how you'll know it works. An ADR records one important technical decision: context, options, choice and consequences.
3. In plan mode Claude reads and proposes but doesn't edit, which suits weighing options before anything is built.
4. Write a new ADR that supersedes it, and mark the old one as superseded. Don't rewrite the old one.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| "Interview me until you could write the spec, then write it to SPEC.md." | Write the spec |
| `/clear` or a new session | Start building from the spec |
| `claude --permission-mode plan`, `Shift+Tab` | Plan mode for architecture |
| `SPEC.md` | What v1 does; acceptance criteria |
| `docs/adr/0001-<title>.md` | One decision: context, options, decision, consequences |
| [SPEC.template.md](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/examples/SPEC.template.md), [0001-adr-template.md](examples/0001-adr-template.md) | Templates |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): the interview prompt and starting a fresh session to build (as covered in 4.4)
- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): "Plan before editing" (`--permission-mode plan`, `Shift+Tab`)

**Primary syllabus:** the capstone checklist item "`SPEC.md` written through the interview prompt, plus one architecture decision record in `docs/adr/`". The ADR format itself is a common engineering practice, not something the Claude Code docs define.

**Video companion (Udemy):** 112

---

[⬅ The capstone brief](../01-the-brief/README.md) · [⬆ Phase 9](../README.md) · [Project setup for Claude ➡](../03-project-setup/README.md)
