# 2.2 Imports, scoped rules and local files

> **Phase 2 · Memory and configuration** · Step 2 of 8
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **`@` imports** pull another file into your `CLAUDE.md`: `See @README.md for the project overview`. Imports organize content but **don't reduce** context cost.
- **`.claude/rules/*.md`** splits instructions into topic files. Add `paths:` frontmatter and a rule loads **only when Claude touches matching files**, which keeps `CLAUDE.md` short and context small.
- **`CLAUDE.local.md`** holds your private notes for one project. Add it to `.gitignore`. For notes that should follow you across git worktrees, import a file from your home folder instead.
- **`AGENTS.md`** (the cross-tool instructions file) is read **in place of** `CLAUDE.md` when no `CLAUDE.md` exists. If both exist, only `CLAUDE.md` loads unless it imports `@AGENTS.md`.
- All of these are still model-followed guidance, like `CLAUDE.md` itself.

## What it is

**In plain English:** a single `CLAUDE.md` works well for a small project. As a project grows, you need a way to organize instructions: reuse an existing doc, give the frontend and backend their own rules, keep personal notes out of git, and share one file with other AI tools. This step covers the four tools for that.

| Tool | What it does | Loads |
| --- | --- | --- |
| `@path` import | Includes another file's content in a `CLAUDE.md` | With the file that imports it |
| `.claude/rules/*.md` (no `paths:`) | A topic file of always-on instructions | At launch, same priority as `.claude/CLAUDE.md` |
| `.claude/rules/*.md` with `paths:` | A topic file for certain files only | When Claude reads, writes or edits a matching file |
| `CLAUDE.local.md` | Private instructions for this project | At launch, after `CLAUDE.md` at the same level |
| `AGENTS.md` | Instructions written for any AI coding agent | In place of `CLAUDE.md` when there's no `CLAUDE.md` |

## Why it matters

Imagine a full-stack repo with one `CLAUDE.md` covering React conventions, API rules, database migration rules, testing rules and your personal sandbox URL. It's 350 lines. Every session pays for all of it, even a one-line CSS fix. The important lines are buried, so Claude follows them less often. And your sandbox URL is now in git for everyone.

Split it up and each piece goes where it belongs:
- The **core facts** stay in a short `CLAUDE.md`.
- The **API rules** load only when Claude works in `src/api/`.
- The **migration rules** load only when it touches `migrations/`.
- **Your sandbox URL** goes in `CLAUDE.local.md`, outside git.

The docs: *"Use rules to keep CLAUDE.md focused. Rules with `paths` frontmatter only load when Claude works with matching files, saving context."*

## How it works

### `@` imports

Write `@` followed by a path anywhere in a `CLAUDE.md`. From the docs:

```markdown
See @README.md for project overview and @package.json for available npm commands for this project.

# Additional Instructions
- git workflow @docs/git-instructions.md
```

| Rule | Detail |
| --- | --- |
| Paths | Relative or absolute. Relative paths resolve **from the file that contains the import**, not your working directory. Home paths work: `@~/.claude/my-notes.md`. |
| Nesting | Imported files can import others, up to **four hops** deep |
| Spaces in paths | Escape with a backslash: `@Design\ Docs/api-conventions.md` |
| Mention without importing | Put it in backticks: `` `@README.md` `` stays literal. Imports inside code spans and code blocks are skipped. |
| Outside the project | The first time, Claude Code shows an **approval dialog** listing external imports. If you decline, they stay disabled. |
| Cost | Imported content is loaded into context; imports don't make it cheaper |

**When to import:** to reuse a doc that already exists for humans (a README, a contributing guide) instead of copying it. Don't import big docs "just in case", because you pay for every line on every request.

### `.claude/rules/`: topic files

Put markdown files in `.claude/rules/`. Subfolders work too, because *"all `.md` files are discovered recursively"*:

```text
your-project/
├── .claude/
│   ├── CLAUDE.md           # Main project instructions
│   └── rules/
│       ├── code-style.md   # Code style guidelines
│       ├── testing.md      # Testing conventions
│       └── security.md     # Security requirements
```

A rule **without** `paths:` loads at launch, like `CLAUDE.md`. A rule **with** `paths:` is **path-scoped**:

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API rules
- Validate every request body with the schemas in src/api/schemas/.
```

*"A path-scoped rule loads when Claude uses the Read, Write, or Edit tool on a matching file"* (or reads a single file with `cat` or `head`). A complete example is in [examples/rules/api.md](examples/rules/api.md).

**Glob patterns** (from the docs). Paths are relative to the folder that contains the rule's `.claude` folder:

| Pattern | Matches |
| --- | --- |
| `**/*.ts` | `.ts` files anywhere |
| `src/**/*` | All files under `src/` |
| `*.md` | `.md` files anywhere |
| `/*.md` | `.md` files directly in the base folder, not in subfolders |
| `src/components/*.tsx` | `.tsx` files directly in `src/components/` |
| `src/**/*.{ts,tsx}` | Brace expansion: `.ts` and `.tsx` under `src/` |

Details that catch people:
- `paths` is the **only** frontmatter field rules read; other fields are ignored.
- `paths` accepts a YAML list or a comma-separated string.
- If the YAML is invalid, the rule loads **as if it had no `paths`**, i.e. always. Run `claude --debug` to see the parse error.

**User-level rules** in `~/.claude/rules/` apply to every project on your machine. They load before project rules, and neither overrides the other.

**Sharing rules across projects:** `.claude/rules/` supports symlinks, e.g. `ln -s ~/company-standards/security.md .claude/rules/security.md`. A link to a target outside the project is treated like an external import.

### `CLAUDE.local.md`: private project notes

> "For private per-project preferences that shouldn't be checked into version control, create a `CLAUDE.local.md` at the project root. It loads alongside `CLAUDE.md` and is treated the same way."

- **Add it to `.gitignore` yourself.** The docs tell you to; Claude Code doesn't do it for you.
- It's read **after** `CLAUDE.md` at the same level, so your notes are the last thing Claude reads there.
- Good content: your local database port, test accounts, personal workflow notes. See [examples/CLAUDE.local.example.md](examples/CLAUDE.local.example.md).

**The worktree catch.** A gitignored `CLAUDE.local.md` *"only exists in the worktree where you created it."* If you use git worktrees (Phase 7), import a file from your home folder instead:

```markdown
# Individual Preferences
- @~/.claude/my-project-instructions.md
```

### `AGENTS.md`: sharing with other coding tools

Many AI coding tools read a file called `AGENTS.md`. Claude Code can too (it reads `AGENTS.md` directly on v2.1.277 or later). Which file loads depends on what exists in your working directory or above it:

| You have | Claude Code reads |
| --- | --- |
| `AGENTS.md`, and no `CLAUDE.md` or `CLAUDE.local.md` | Your `AGENTS.md` |
| `AGENTS.md` **and** a `CLAUDE.md` or `CLAUDE.local.md` | Your `CLAUDE.md` files only |
| A `CLAUDE.md` that imports `AGENTS.md` | Your `CLAUDE.md`, with `AGENTS.md` included through the import |

**Recommended pattern for mixed teams:** keep shared instructions in `AGENTS.md` and add a small `CLAUDE.md` for Claude-specific lines, as the docs show:

```markdown
@AGENTS.md

## Claude Code

Use plan mode for changes under `src/billing/`.
```

A symlink (`ln -s AGENTS.md CLAUDE.md`) also works, but the docs warn that *"the Edit and Write tools refuse to write through a symlink"*, and Windows users should use the import instead. You can change which files load in `/config` → **Project instructions**.

### Large repos and monorepos

- **Exclude other teams' files** with `claudeMdExcludes` in `.claude/settings.local.json`. It takes glob patterns matched against absolute paths, e.g. `"**/monorepo/CLAUDE.md"`.
- **Extra directories added with `--add-dir`** don't load their `CLAUDE.md` by default. To load them, run `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1 claude --add-dir ../shared-config`.

## Hands-on example

Use your practice project, with the `CLAUDE.md` from [2.1](../01-claude-md/README.md).

**1. Move area-specific lines into a scoped rule.** Find lines in `CLAUDE.md` that only matter for one folder (API, frontend, migrations). Create a rule for them:

```bash
mkdir -p .claude/rules
cp <path-to-playbook>/02-memory-and-configuration/02-imports-rules-and-local-files/examples/rules/api.md .claude/rules/api.md
```

Edit `paths:` to match your API folder, replace the example rules with yours, and delete those lines from `CLAUDE.md`.

**2. Check that it does NOT load at the start.** Start a new session:

```text
/context all
```

**What you should see:** `CLAUDE.md` under **Memory files**, but not `api.md`, because it's path-scoped.

**3. Trigger it.**

```text
Read the main file in my API folder and tell me which project rules apply to it.
```

**What you should see:** after Claude reads a matching file, the rule loads and Claude lists your API rules. Run `/context all` again to see it under Memory files.

**4. Add private notes.**

```bash
echo "CLAUDE.local.md" >> .gitignore
cp <path-to-playbook>/02-memory-and-configuration/02-imports-rules-and-local-files/examples/CLAUDE.local.example.md CLAUDE.local.md
git status   # CLAUDE.local.md must NOT appear as untracked
```

Replace the contents with your own local facts (your dev DB port, test user).

**5. Use an import.** If your project has a contributing guide, add one line to `CLAUDE.md` instead of copying its content:

```markdown
- Contribution workflow: @CONTRIBUTING.md
```

Commit `.claude/rules/`, `.gitignore` and `CLAUDE.md`.

## Use cases

| Situation | Tool |
| --- | --- |
| Frontend and backend have different conventions | Two path-scoped rules: `frontend.md` (`src/web/**`), `api.md` (`src/api/**`) |
| A good README already explains the project | `@README.md` import instead of copying |
| Your local DB runs on a non-default port | `CLAUDE.local.md` (gitignored) |
| You use git worktrees and want your notes everywhere | Import `@~/.claude/<project>-notes.md` |
| Your team also uses other AI tools | Shared `AGENTS.md` plus a `CLAUDE.md` that imports it |
| One company security standard for all repos | Symlink it into `.claude/rules/`, or a user-level rule |
| A monorepo where other teams' `CLAUDE.md` files distract | `claudeMdExcludes` in `.claude/settings.local.json` |

## Common mistakes

- **Importing big docs to "give Claude more context"** → every line costs context on every request. **Fix:** import only what Claude needs every session; let it read other docs when it needs them.
- **Broken YAML in a rule's frontmatter** → the rule silently loads always. **Fix:** quote glob patterns; check with `claude --debug`.
- **Forgetting to gitignore `CLAUDE.local.md`** → your private notes get committed. **Fix:** add it to `.gitignore` before creating it.
- **Having both `AGENTS.md` and `CLAUDE.md` and expecting both to load** → only `CLAUDE.md` loads. **Fix:** put `@AGENTS.md` at the top of `CLAUDE.md`.
- **Testing a path rule by checking `/context` at start** → it's not there yet, by design. **Fix:** have Claude read a matching file first.

## Senior-engineer tips

- **Default to `paths:`.** Most rules apply to part of the codebase. Scoping them keeps the always-on set small, which helps both cost and adherence.
- **One topic per rule file.** `testing.md`, `api.md` and `migrations.md` are easy to find, review and delete. A `misc.md` grows forever.
- **Keep a single source of truth.** If humans and Claude need the same facts, import the human doc. Duplicates drift apart.
- **Review rules in PRs like code.** A wrong rule misleads every session that touches those files.
- **Remember they're still guidance.** A path-scoped rule saying "never edit generated files" is a request. Enforce the real must-nevers with hooks (Phase 6).

## Try it yourself

- [ ] Add one `.claude/rules/` file scoped to your API folder (the syllabus exercise for this phase). *(done when: it loads only after Claude reads an API file)*
- [ ] Create a gitignored `CLAUDE.local.md` with two personal facts. *(done when: `git status` doesn't list it and `/memory` shows it)*
- [ ] Replace one copied block in `CLAUDE.md` with an `@` import. *(done when: the content appears in context and the line count of `CLAUDE.md` went down)*
- [ ] Measure: compare `wc -l CLAUDE.md` before and after moving lines into rules. *(done when: `CLAUDE.md` is shorter and every moved line lives in exactly one rule)*

## Check your understanding

1. Do `@` imports reduce how much context your instructions use?
2. When does a rule with `paths: ["src/api/**/*.ts"]` load?
3. What happens if a rule's YAML frontmatter is invalid?
4. You have both `AGENTS.md` and `CLAUDE.md`. Which loads, and how do you get both?
5. Why might `CLAUDE.local.md` be missing in a git worktree, and what's the alternative?

<details>
<summary>Answers</summary>

1. No. Imported files are expanded into context. Imports organize content; they don't make it cheaper.
2. When Claude uses Read, Write or Edit on a matching file (or reads a single matching file with `cat` or `head`), not at launch.
3. It loads as if it had no `paths`, so it's always loaded. `claude --debug` shows the parse error.
4. Only `CLAUDE.md`. Add `@AGENTS.md` to `CLAUDE.md` to include it.
5. It's gitignored, so it only exists in the worktree where you created it. Import a file from your home folder instead, e.g. `@~/.claude/my-project-instructions.md`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `@path/to/file` | Import a file into a `CLAUDE.md` (relative to the importing file; max 4 hops) |
| `` `@file` `` | Mention a path without importing it |
| `.claude/rules/*.md` | Project rule files (recursive) |
| `paths:` frontmatter | Load the rule only for matching files |
| `~/.claude/rules/` | Your rules for every project |
| `CLAUDE.local.md` | Private project notes (add to `.gitignore`) |
| `AGENTS.md` | Read when there's no `CLAUDE.md`; otherwise import it with `@AGENTS.md` |
| `/config` → Project instructions | Choose which instruction files load |
| `claudeMdExcludes` | Skip specific `CLAUDE.md` or rule files (glob patterns) |
| `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` | Load `CLAUDE.md` from `--add-dir` directories |
| `claude --debug` | Show rule frontmatter parse errors |

## Sources

**Official docs:**

- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): imports, `.claude/rules/`, path-specific rules, user-level rules, symlinks, `CLAUDE.local.md`, `AGENTS.md`, `claudeMdExcludes`, `--add-dir`
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): "Use rules to keep CLAUDE.md focused"
- [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory.md): `CLAUDE.local.md` is created manually and gitignored by you

**Video companion (Udemy):** lecture 82 (Context Management and claude.md Best Practices).

---

[⬅ CLAUDE.md: project memory](../01-claude-md/README.md) · [⬆ Phase 2](../README.md) · [Auto memory ➡](../03-auto-memory/README.md)
