# 6.5 Code intelligence plugins

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~9 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **code intelligence plugin** connects Claude Code to your language's **language server** (the same engine behind "go to definition" and red squiggles in your editor) through **LSP**, the Language Server Protocol.
- Claude gets two things: **diagnostics after every edit** (type errors, missing imports) and a read-only **`LSP` tool** to look up definitions, references and types. Without it, the `LSP` tool is inactive and Claude finds symbols by searching text and reading files.
- Install = **the language server binary** (for TypeScript: `npm install -g typescript-language-server typescript`) **+ the plugin** (`/plugin install typescript-lsp@claude-plugins-official`).
- Confirm it works by asking Claude to cause and fix a type error. Look for `Found N new diagnostic issues in M files`.
- Context cost is low, and it often goes *down* overall: *"Symbol lookups often replace broad file reads."* Language servers don't start in **cloud sessions**.

## What it is

In plain words: your editor knows that `getUser` is defined in `src/auth/users.ts`, and it knows immediately when you pass a `string` where a `number` belongs. Claude Code doesn't, out of the box. It finds `getUser` by searching for the text and reading files, and it learns about type errors only when you or a hook run the typecheck.

A code intelligence plugin gives Claude what your editor has. The docs' feature table: *"Language-server navigation and diagnostics"*, for *"Typed languages, large codebases where grep is slow or imprecise"*.

Terms:

- **Language server:** a program that understands one language's code: types, definitions, references. `typescript-language-server`, `pyright-langserver` and `gopls` are examples.
- **LSP:** the standard protocol editors (and now Claude Code) use to talk to language servers.
- **Diagnostics:** the errors and warnings a language server reports for a file.

## Why it matters

Two things go wrong without it.

**Wasted reads.** Ask *"where is `calculateInvoiceTotal` used?"* in a large codebase. Claude searches for the string, gets 40 matches (including comments, tests and a similarly named function), and reads many of those files to sort them out. Every read costs context ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)). A language server answers "these 6 call sites" directly.

**Late errors.** Claude edits five files, says it's done, and your `Stop` hook's typecheck ([6.3](../03-hooks/README.md)) fails on the first file. Claude now has to go back through all five. With diagnostics after each edit, Claude sees the type error right after the edit that caused it, and fixes it while the change is fresh.

This is the trigger from [6.1](../01-choosing-an-extension/README.md): *"Claude reads many files to find where a symbol is defined or used"* → install a code intelligence plugin.

## How it works

```mermaid
flowchart LR
    E[Claude edits a .ts file] --> LS[typescript-language-server]
    LS -->|diagnostics| C[Claude sees: Found 2 new<br/>diagnostic issues]
    Q[Claude needs a symbol] -->|LSP tool| LS
    LS -->|definition, references, type| Q
```

- The plugin tells Claude Code which binary to start for which file extensions. The server **starts the first time Claude edits a matching file**.
- After each edit or write, Claude Code passes the new diagnostics to Claude. Press **`Ctrl+O`** to read them yourself.
- The **`LSP` tool is read-only**. It looks things up; it doesn't rename or refactor. Claude still makes changes with its normal edit tools.

### Available plugins

All are in the official marketplace, `claude-plugins-official`.

| Language | Plugin | Binary you install |
| --- | --- | --- |
| TypeScript and JavaScript | `typescript-lsp` | `typescript-language-server` (npm) |
| Python | `pyright-lsp` | `pyright-langserver`, from the `pyright` package |
| Go | `gopls-lsp` | `gopls` (`go install`) |
| Rust | `rust-analyzer-lsp` | `rust-analyzer` (rustup component) |
| Java | `jdtls-lsp` | `jdtls` (Eclipse JDT.LS) |
| C# | `csharp-lsp` | `csharp-ls` (.NET tool) |
| C/C++ | `clangd-lsp` | `clangd` |
| Kotlin | `kotlin-lsp` | `kotlin-lsp` |
| PHP | `php-lsp` | `intelephense` (npm) |
| Ruby | `ruby-lsp` | `ruby-lsp` (gem) |
| Swift | `swift-lsp` | `sourcekit-lsp` (Swift toolchain) |
| Lua | `lua-lsp` | `lua-language-server` |
| Liquid | `liquid-lsp` | `shopify` (Shopify CLI; maintained by Shopify) |

For a language not on the list, you can write your own plugin with an `.lsp.json` file that names the server command and file extensions ([6.6](../06-plugins-and-marketplaces/README.md)).

### The recommendation dialog

If a language server binary is already on your `PATH` but its plugin isn't installed, Claude Code may show **LSP plugin recommendation** with **Yes, install**, **Not now**, **Never for this plugin** and **Disable all LSP recommendations**. It shows at most once per session. After five ignored dialogs, recommendations stop.

## Hands-on example

For a TypeScript practice project. For another language, swap the binary and plugin from the table.

**1. Install the language server** (in your shell):

```bash
npm install -g typescript-language-server typescript
which typescript-language-server
```

`which` must print a path. If it doesn't, the plugin can't start the server.

**2. Install the plugin.** Start `claude` and type:

```text
/plugin install typescript-lsp@claude-plugins-official
```

If you see `Marketplace "claude-plugins-official" not found`, see the plugins troubleshooting page linked from [6.6](../06-plugins-and-marketplaces/README.md). If the summary says `Run /reload-plugins to apply.`, do that.

**3. Confirm diagnostics work:**

```text
In src/utils/format.ts, change one function so it returns a number where a
string is declared. Then fix it.
```

After the first edit, the transcript should include a line like:

```text
Found 1 new diagnostic issues in 1 files (ctrl+o to expand)
```

Claude should then fix the error without you running the typecheck. Press `Ctrl+O` to read the diagnostic.

**4. Compare symbol lookup.** Ask:

```text
Where is getUser defined, and which files call it? Use the LSP tool.
```

Claude should answer with exact locations from the language server instead of searching and reading many files. Run `/context` before and after to see the difference in what was read.

**If nothing happens:** run `/plugin` and open the **Errors** tab. A row like `Executable not found in $PATH: "typescript-language-server"` names the missing binary. Install it, then start a new session from a shell where `which` finds it.

## Use cases

| Situation | Why it helps |
| --- | --- |
| A large TypeScript, Go, Rust or Java codebase | Definitions and references without reading many files |
| Refactors that rename or move code | Claude finds every real reference, not every text match |
| Multi-file changes in a typed language | Type errors show up after each edit, not at the end |
| A monorepo where names repeat across packages | The language server knows which `User` type is meant |
| Working in an unfamiliar codebase | "What type is this?" answered directly |

## Common mistakes

- **Installing the plugin but not the binary.** → No diagnostics, and an `Executable not found in $PATH` error in `/plugin` → **Errors**. **Fix:** install the language server so `which <binary>` finds it.
- **Binary on `PATH` in one shell, not the one that started `claude`.** → Same error. **Fix:** start a new session from a shell where the binary is on `PATH` (check nvm, pyenv or similar).
- **Expecting it in cloud sessions.** → Plugin language servers don't start there. **Fix:** rely on your typecheck command and hooks in cloud work.
- **Dropping the typecheck hook because "the LSP catches errors".** → Diagnostics arrive after edits, but they aren't a full-project typecheck or your test suite, and they're not a gate Claude must pass. **Fix:** keep the `Stop` typecheck hook ([6.3](../03-hooks/README.md)) as the final gate.
- **Installing plugins for every language "just in case".** → More servers, more memory, more noise. **Fix:** install only the languages you edit.

## Senior-engineer tips

- **Install it on day one for typed projects.** It's the cheapest extension in this phase: small context cost, no instructions to maintain, and fewer wasted file reads.
- **Diagnostics are a fast check, not the final check.** The `Stop` hook with the full typecheck is still the guarantee; diagnostics make Claude fix problems earlier.
- **Watch resources on big repos.** A language server indexes your project. If your machine slows down or diagnostics look wrong (for example in a monorepo), the plugins troubleshooting page has a section on language servers that don't start, use too much memory or report wrong diagnostics.
- **Your editor and Claude now agree.** Using the same language server in both means "it's red in my editor" and "Claude sees an error" mean the same thing.
- **For dynamic languages** (plain JavaScript, Python without type hints) the benefit is smaller. Diagnostics improve as your type coverage grows.

## Try it yourself

- [ ] Install the code intelligence plugin and binary for your practice project's main language. *(done when: a deliberate type error produces a `Found N new diagnostic issues` line)*
- [ ] Ask the same "where is X used?" question in two sessions, one with the plugin disabled (`/plugin` → **Installed** → Space) and one with it enabled. *(done when: you've noted the difference in files read and tokens used from `/context`)*
- [ ] If your project has a second language (for example a Python worker), install its plugin too. *(done when: both languages show diagnostics after edits)*

## Check your understanding

1. What two things does Claude gain from a code intelligence plugin?
2. You installed `typescript-lsp` but see no diagnostics. What's the first place to look?
3. Can the `LSP` tool rename a symbol across the codebase?
4. Why can a code intelligence plugin *reduce* context use?
5. Should you remove your `Stop` typecheck hook after installing the plugin?

<details>
<summary>Answers</summary>

1. Diagnostics (type errors and warnings) after each edit, and the read-only `LSP` tool for definitions, references and types.
2. `/plugin` → **Errors** tab. Usually the binary isn't on `PATH` (`Executable not found in $PATH`).
3. No. The `LSP` tool is read-only. Claude changes code with its edit tools.
4. A symbol lookup replaces a broad text search plus many file reads.
5. No. Diagnostics help Claude fix errors early, but the hook is the deterministic gate: it runs the full typecheck every time Claude tries to finish.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `npm install -g typescript-language-server typescript` | TypeScript language server |
| `/plugin install typescript-lsp@claude-plugins-official` | Install the TypeScript plugin |
| `/plugin install pyright-lsp@claude-plugins-official` | Python (needs `pyright-langserver`) |
| `/reload-plugins` | Apply a new install in this session |
| `Found N new diagnostic issues in M files` | Diagnostics are working |
| `Ctrl+O` | Read the diagnostics |
| `/plugin` → **Errors** | Find `Executable not found in $PATH` |
| `LSP` tool | Read-only definitions, references, types |
| `.lsp.json` | Define your own language server in a plugin |

## Sources

**Official docs:**

- [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence.md): what Claude gains, the language table, installing, confirming diagnostics, the recommendation dialog, cloud sessions, adding a language
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): when to use code intelligence, how it loads and what it costs
- [Best practices](https://code.claude.com/docs/en/best-practices.md): code intelligence for typed languages

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ MCP servers](../04-mcp/README.md) · [⬆ Phase 6](../README.md) · [Plugins and marketplaces ➡](../06-plugins-and-marketplaces/README.md)
