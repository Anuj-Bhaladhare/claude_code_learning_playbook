# 4.8 Large codebases and monorepos

> **Phase 4 · The everyday engineering workflow** · Step 8 of 8
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- In a big repo, the challenge is **focus**: Claude should load the instructions for the area you're working in, read only what matters, and not wade through generated or vendored code.
- **Where you start Claude matters.**
  - From the **repo root**: access to everything, and subfolder `CLAUDE.md` files load on demand. Good for cross-package work.
  - From a **package directory**: that subtree only, plus its parents' `CLAUDE.md` files. Good for focused work.
- **Layer `CLAUDE.md`**: repo-wide rules at the root, stack-specific rules per package, each owned by that directory's team. Skip irrelevant ones with `claudeMdExcludes`.
- **Reduce what Claude reads:**
  - `Read` deny rules for checked-in generated and vendored code;
  - code intelligence plugins for jump-to-definition instead of reading files;
  - subagents for wide exploration.
- **Scope access:** `--add-dir` or `additionalDirectories` for sibling packages, per-package skills, and sparse worktrees (`worktree.sparsePaths`) for parallel work.

## What it is

**In plain English:** in a small project, Claude can read almost everything it needs. In a monorepo with dozens of packages and millions of lines, that approach wastes context and money, and it loads the wrong team's rules. This step is about setting up a large repository so every session starts **focused on the right part**.

The docs' example monorepo, used throughout this step:

```text
monorepo/
  CLAUDE.md                     # root instructions
  packages/
    api/
      CLAUDE.md                 # API-specific instructions
      .claude/skills/
      src/
    web/
      CLAUDE.md                 # frontend-specific instructions
      .claude/skills/
      src/
    shared/
      CLAUDE.md                 # shared library instructions
      src/
```

## Why it matters

The docs say oversized instructions and unrelated file reads *"cost tokens and degrade Claude's performance."* In a monorepo this shows up as:
- the frontend team's React rules loaded while you fix a database query;
- Claude reading through 40,000 lines of generated client code to find one type;
- a search returning thousands of matches from `vendor/`;
- two parallel sessions each checking out the whole 10GB repo.

Each of these is cause 4 (cost) and often cause 1 (the right information buried under the wrong information) from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md). The setup in this step fixes them once, for the whole team.

## How it works

### 1. Choose where to start Claude

From the docs:

| Start from | File access | `CLAUDE.md` loaded at launch | Use for |
| --- | --- | --- | --- |
| **Repository root** | Every file | Root only; subdirectory files load on demand | Tasks that span multiple packages |
| **A subdirectory** (e.g. `packages/api/`) | That subtree only, until you grant more | That directory's and its parents' files | Work scoped to one package |

Note: *"Project settings in `.claude/settings.json` aren't inherited from parent directories the way CLAUDE.md files are."* A package started on its own uses its own `.claude/settings.json`.

### 2. Layer `CLAUDE.md` by directory

*"A common split is two levels"*: the root for repo-wide rules, and each package for its own stack. From the docs' example:

```markdown
<!-- monorepo/CLAUDE.md -->
Run package scripts from the package directory, not the monorepo root.
Prefix commit subjects with the package name, for example `api: add rate limiting`.
Never edit files under packages/*/generated/. Run `npm run codegen` in the package instead.
```

```markdown
<!-- monorepo/packages/api/CLAUDE.md -->
Copy `.env.example` to `.env` before running anything. Tests and the dev server fail without it.
Write database queries with the Knex query builder. Never put raw SQL strings in route handlers.
Never edit a migration after it has merged. Add a new migration instead.
```

Starting in `packages/api/` loads both files. Confirm with `/context all` → **Memory files**.

- **Ownership:** *"Commit these files to the repository so teammates inherit them. Each directory's owner typically maintains its file."*
- **Per-directory `CLAUDE.md` vs path-scoped rules:** a per-directory file lives next to the code its team owns. A rule in the root `.claude/rules/` with a `paths:` glob is managed centrally and loads when Claude touches matching files ([2.2](../../02-memory-and-configuration/02-imports-rules-and-local-files/README.md)).

**Skip what's irrelevant to you** with `claudeMdExcludes` in `.claude/settings.local.json`:

```json
{
  "claudeMdExcludes": [
    "**/packages/web/**"
  ]
}
```

If you create `settings.local.json` by hand, add it to `.gitignore` yourself.

### 3. Reduce what Claude reads

**Generated and vendored code.** Claude's searches respect `.gitignore` by default, so `node_modules/` and `dist/` usually stay out. For generated or vendored code that **is** checked in, add `Read` deny rules (from the docs):

```json
{
  "permissions": {
    "deny": [
      "Read(./**/dist/**/*)",
      "Read(./**/build/**/*)",
      "Read(./**/*.generated.*)",
      "Read(./**/vendor/**/*)"
    ]
  }
}
```

The `/**/*` ending *"covers everything inside the directory but not the directory itself,"* so `ls dist` still works. As in [2.7](../../02-memory-and-configuration/07-permission-rules/README.md), these rules cover Claude's file tools and commands like `cat`, but a Bash `grep -r` or `find` still includes those files in its output.

**Code intelligence.** Code intelligence plugins *"connect Claude to a language server so it can jump to definitions, find references, and surface type errors"*, instead of reading through files to find a symbol. The official marketplace has plugins for TypeScript, Python, Go, Rust and other languages:

```text
/plugin install typescript-lsp@claude-plugins-official
```

Each developer also needs the language server installed. Phase 6 covers plugins.

**Subagents for exploration.** Wide searches across packages are a good job for a subagent, so *"file reads stay out of the main conversation"* ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md), Phase 7).

### 4. Scope access across packages

**Add a sibling package** for one session:

```bash
claude --add-dir ../shared
```

Or permanently, in `packages/api/.claude/settings.json`:

```json
{
  "permissions": {
    "additionalDirectories": [
      "../shared"
    ]
  }
}
```

The difference (from the docs):
- `additionalDirectories` grants **file access only**: no `CLAUDE.md`, rules or skills from those folders.
- `--add-dir` also loads skills.
- Both load `CLAUDE.md` and rules only with `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.

### 5. Per-package skills

Put package-specific procedures in that package's `.claude/skills/`, e.g. `packages/api/.claude/skills/api-testing/SKILL.md`:

```markdown
---
name: api-testing
description: Testing patterns for the API package. Use when writing or modifying tests in packages/api/.
---

## Test structure

Tests are in `src/__tests__/` mirroring the `src/` directory structure.
Each route file has a corresponding `.test.ts` file.
```

Keep descriptions short and specific. With many skills, the docs warn that *"some skills lose their descriptions entirely."* Shared skills go in the root `.claude/skills/`. Phase 6 covers skills.

### 6. Sparse worktrees for parallel work

When you run parallel sessions in worktrees (Phase 7), check out only what each needs:

```json
{
  "worktree": {
    "sparsePaths": [
      ".claude",
      "packages/api",
      "packages/shared"
    ],
    "symlinkDirectories": [
      "node_modules"
    ]
  }
}
```

- Paths are relative to the repository root; list directories, not files.
- Include `.claude` to keep the root config.
- `symlinkDirectories` shares `node_modules` with the main checkout instead of reinstalling.

### 7. Cross-package changes

For a change that spans packages, the docs recommend giving *"Claude the whole change in one session"*, starting from the root and planning first in plan mode ([4.4](../04-spec-and-plan-mode/README.md)). The plan is re-injected after each compaction, which matters on long cross-package tasks.

### When layering stops scaling

For many teams, the docs suggest centralising conventions:
- a platform team maintains **plugins** in an internal marketplace (installable for everyone through managed settings);
- or **MCP servers** that expose a repo search or index.

A `SessionStart` hook can recommend the right plugin based on the directory you started in. Phases 6 and 8 cover these.

### The full picture

The docs' example after setup:

```text
monorepo/
  CLAUDE.md
  .claude/settings.json                           # deny rules for worktree sessions
  packages/
    api/
      CLAUDE.md
      .claude/settings.json                       # worktree, additionalDirectories, deny rules
      .claude/skills/api-testing/SKILL.md
    web/
      CLAUDE.md
      .claude/skills/component-patterns/SKILL.md
    shared/
      CLAUDE.md
```

## Hands-on example

If your practice project isn't a monorepo, apply the same ideas to its biggest folders (e.g. `server/` and `web/`), or try them on an open-source monorepo you know.

**1. Compare start locations.** From the root:

```bash
cd ~/code/your-project && claude
```

```text
/context all
```

Exit, then start from one package or main folder (`cd packages/api && claude`) and run `/context all` again. Compare the **Memory files** lists.

**2. Add a package-level `CLAUDE.md`.** Write three lines that only matter in that package (its test command, a trap, a convention). Start Claude in the package and confirm both the root and package files load.

**3. Block generated code.** Find any checked-in generated, vendored or build output, and add `Read` deny rules for it to the root `.claude/settings.json`. Ask Claude to read a file there and confirm it's blocked.

**4. Grant access to a sibling for one session.**

```bash
claude --add-dir ../shared
```

Ask a question that needs both packages, e.g. *"which types from shared does the API use for users?"*

**5. Install code intelligence** for your main language (if available) and ask *"find all references to `<a function>`"*. Notice whether Claude uses the language server instead of reading files.

## Use cases

| Situation | Setup |
| --- | --- |
| A bug inside one package | Start in the package directory |
| A change that crosses API and web | Start at the root; plan mode; one session |
| Generated clients checked into the repo | `Read` deny rules for the generated paths |
| Frontend rules confusing backend sessions | Package-level `CLAUDE.md` + `claudeMdExcludes` for people who never work there |
| Two features in parallel in a huge repo | Worktrees with `sparsePaths` and `symlinkDirectories` |
| Many teams, shared conventions | Plugins from an internal marketplace (Phase 6) |

## Common mistakes

- **One giant root `CLAUDE.md` for every team** → every session loads everyone's rules. **Fix:** a short root file plus per-package files owned by each team.
- **Always starting at the root** → all subfolder `CLAUDE.md` files may load as Claude wanders. **Fix:** start in the package for package-scoped work.
- **Letting Claude read generated code** → huge context costs, and it may edit files that get overwritten. **Fix:** deny rules + a root `CLAUDE.md` line pointing to the codegen command.
- **Expecting `additionalDirectories` to load the sibling's `CLAUDE.md`** → it grants file access only. **Fix:** `--add-dir` with `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`, or start at the root.
- **Expecting package settings to inherit root settings** → `.claude/settings.json` isn't inherited like `CLAUDE.md`. **Fix:** put shared deny rules in each place sessions start from (the docs repeat them in the root and the package).

## Senior-engineer tips

- **Treat the Claude Code setup as shared infrastructure.** In a monorepo, someone (often a platform team) should own the root `CLAUDE.md`, shared rules and plugins, like they own CI.
- **Review `CLAUDE.md` changes in PRs and revisit after model upgrades.** The docs note that a rule written for an old limitation *"can be deleted once the limitation is gone."*
- **Measure with `/context`.** The best evidence that your layering works is a small, relevant Memory files list in a package session.
- **Prefer language servers to reading.** In typed codebases, code intelligence is one of the biggest wins for both accuracy and cost.
- **Plan cross-package changes as one unit.** Splitting a coordinated change across sessions loses the shared picture. Use one session with a plan, or a spec that each worktree follows.

## Try it yourself

- [ ] Compare `/context all` from the root and from one package. *(done when: you can explain the difference in Memory files)*
- [ ] Add one package-level `CLAUDE.md` and one set of `Read` deny rules for generated or vendored code. *(done when: both are committed and verified)*
- [ ] Use `--add-dir` once for a cross-package question. *(done when: Claude answered using both packages)*
- [ ] Install a code intelligence plugin for your main language, if one exists. *(done when: Claude uses it to find references)*

## Check your understanding

1. When should you start Claude at the repo root, and when in a package?
2. What does the docs' two-level `CLAUDE.md` split look like, and who maintains each file?
3. Why use `Read(./**/dist/**/*)` rather than `Read(./**/dist/**)`?
4. What's the difference between `additionalDirectories` and `--add-dir`?
5. What do `worktree.sparsePaths` and `symlinkDirectories` do?

<details>
<summary>Answers</summary>

1. Root for tasks that span packages (access to everything; subfolder `CLAUDE.md` files load on demand). A package directory for focused work (that subtree, plus its own and parents' `CLAUDE.md` files).
2. A root `CLAUDE.md` for repo-wide rules and a per-package `CLAUDE.md` for stack-specific conventions, both committed; each directory's owner maintains its file.
3. The `/**/*` ending covers everything inside the directory but not the directory itself, so commands like `ls dist` still work.
4. `additionalDirectories` grants file access only. `--add-dir` (or `/add-dir`) also loads skills from that directory. `CLAUDE.md` and rules from either load only with `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.
5. `sparsePaths` checks out only the listed directories in new worktrees; `symlinkDirectories` symlinks directories like `node_modules` back to the main checkout instead of copying them.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Start at root / in a package | Cross-package work / focused work |
| Root + per-package `CLAUDE.md` | Layered instructions, owned per directory |
| `claudeMdExcludes` | Skip irrelevant `CLAUDE.md` files |
| `Read(./**/dist/**/*)` etc. | Keep Claude out of generated and vendored code |
| `/plugin install <lang>-lsp@claude-plugins-official` | Code intelligence |
| `claude --add-dir ../shared` | Access a sibling package for a session |
| `permissions.additionalDirectories` | Persistent file access to siblings |
| `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` | Also load their `CLAUDE.md` and rules |
| `packages/<pkg>/.claude/skills/` | Per-package skills |
| `worktree.sparsePaths`, `symlinkDirectories` | Lean worktrees for parallel work |
| `/context all` | Check which memory files loaded |

## Sources

**Official docs:**

- [Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases.md): where to start Claude, layered `CLAUDE.md`, `claudeMdExcludes`, deny rules for generated code, code intelligence, sparse worktrees, cross-package access, per-directory skills, centralising conventions, cross-package changes
- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): loading order, `--add-dir` and `CLAUDE.md`
- [Configure permissions](https://code.claude.com/docs/en/permissions.md): what Read deny rules cover

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Prompting habits and the prompt library](../07-prompting-habits/README.md) · [⬆ Phase 4](../README.md) · [Phase 5: Code review, pull requests and security ➡](../../05-review-prs-and-security/README.md)
