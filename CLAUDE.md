# Claude Code Learning Playbook — instructions for Claude

## What this project is

A markdown learning playbook that teaches **Claude Code from beginner to advanced**. There is no application code here: the product is the writing. Readers go through it in order, one step at a time, and every page links to the next.

- **Reader:** a full-stack developer with 3–4 years of experience (knows git, APIs, databases, a frontend framework) who is new to AI coding agents. Don't explain programming basics. Do explain every Claude Code concept from zero.
- **End goal for the reader:** work like a senior engineer with Claude Code. They own the spec, the checks and the review; Claude writes most of the code.
- **Owner:** the user writes requests; Claude researches and writes the content.

## Source material (read before writing)

| File | Role |
| --- | --- |
| `doc/Claude Code from scratch to senior level.md` | **Primary syllabus.** Phase order, docs pages to read, key ideas, exercises. The playbook structure follows it. |
| `doc/udemy-syllabus.md` | Video companion. Use only for "Video companion" lecture numbers. |
| Official docs at `https://code.claude.com/docs/en/<page>.md` | **Source of truth for every fact.** Adding `.md` to a docs URL gives plain markdown. Index of all pages: `https://code.claude.com/docs/llms.txt`. |

Never edit files in `doc/`. They are the user's input.

## Layout

```text
CLAUDE.md                     this file
README.md                     playbook home: intro, learning path, contents table with status
doc/                          source syllabi (read-only)
_templates/step-README.md     template for every step page
_templates/phase-README.md    template for every phase overview page
scripts/check_links.py        checks that relative links resolve
NN-phase-name/                one folder per phase, 00–10, in reading order
  README.md                   phase overview: goal, key ideas, steps table, checklist
  NN-step-name/               one folder per step, in reading order
    README.md                 the full lesson for that step
    examples/                 optional: runnable files used by the lesson (settings.json, SKILL.md, hook scripts...)
```

Phases: 0 How it works · 1 Install & sessions · 2 Memory & config · 3 Context & cost · 4 Engineering workflow · 5 Review & security · 6 Skills, hooks, MCP, plugins · 7 Parallel agents · 8 Automation · 9 Capstone · 10 Habits & reference.

Every page currently exists as a **stub**: it lists what the step "will cover" and its sources. Writing a step means replacing the stub with a full lesson. The stub's bullet list is the minimum scope.

## Naming rules

- Folders: two-digit prefix + kebab-case, e.g. `02-memory-and-configuration/03-auto-memory/`. The prefix sets reading order.
- Every folder has exactly one `README.md`. Put extra runnable files in that step's `examples/` folder.
- Page titles: phase pages `# Phase N — Title`; step pages `# N.S Title` (e.g. `# 2.3 Auto memory`).
- To add a step between two others, renumber the later folders and fix every link that pointed to them (run the link check).

## How to write a step (workflow)

The user will usually ask: *"write step 02/03"* (phase 02, step 03) or *"write the next step"*. "Next" means the first step, in reading order, whose status is still 📝.

1. **Read the stub** for the step and its phase `README.md`, and the matching section of the primary syllabus.
2. **Fetch every official docs page** listed under Sources (the `.md` URL). If a fact isn't in the docs, either find the page that has it (search `llms.txt`) or leave it out. Do not write from memory: commands, flags, settings keys, file paths and defaults change often.
3. **Copy `_templates/step-README.md`** and fill every section. Cover at least every bullet from the stub's "This step will cover".
4. **Add examples** to `examples/` when the reader needs a real file (a `settings.json`, a `SKILL.md`, a hook script). Reference them from the README by relative path.
5. **Update status in three places:** the step page header, the phase `README.md` steps table, and (when all steps of a phase are written) the root `README.md` contents table. Statuses: 📝 Not written yet · 🚧 In progress · ✅ Written.
6. **Keep the nav footer** (⬅ previous · ⬆ phase · next ➡) exactly as the stub had it.
7. **Run the check:** `python3 scripts/check_links.py` must print `All relative links OK.`
8. **Report back** in a few lines: what you wrote, which docs pages you used, anything in the syllabus that the current docs contradict.

Write **one step per request** unless the user asks for more. Quality over speed. Write the phase `README.md` (from `_templates/phase-README.md`) when the user asks for it or after its last step is written.

## Content standards for every step README

Each step is a complete, standalone lesson. Required sections (from the template):

| Section | What it must contain |
| --- | --- |
| TL;DR | 3–5 bullets with the most important facts |
| What it is | Plain-English definition first, then the precise one. Define every new term on first use. |
| Why it matters | The problem it solves; a short, concrete "without it, this goes wrong" story |
| How it works | Mechanics. Use a table or a `mermaid` diagram where it helps. |
| Hands-on example | Exact prompt or command the reader types **and** the expected result. Realistic, not toy. |
| Use cases | 3–6 real situations, usually as a table |
| Common mistakes | mistake → what happens → fix |
| Senior-engineer tips | Judgment and trade-offs, including when *not* to use it |
| Try it yourself | 2–4 exercises on the reader's practice project, each with "done when" |
| Check your understanding | 3–5 questions, answers in a `<details>` block |
| Quick reference | Cheat-sheet table of commands, flags, files and settings from the step |
| Sources | Docs pages actually used, plus Udemy lectures |

Length: usually 150–400 lines. Long enough to teach the topic fully; cut anything that doesn't help the reader do the thing.

### Accuracy rules (most important)

- **Every command, flag, slash command, settings key, file path, event name and default must come from the official docs you fetched.** Never invent one. If unsure, say so in your report and leave it out of the page.
- Where the primary syllabus and the current docs disagree, follow the docs and mention it in your report.
- For behaviour that changes often (default modes, model names, plan limits), say "at the time of writing" and add the date to the page header's "Verified against docs on" line.
- Mark experimental or research-preview features as such.
- Don't put real secrets, tokens or personal details in examples. Use placeholders like `<your-api-key>`.

### Style

- Plain English, short sentences, active voice, second person ("you"). Readers may not be native English speakers: avoid idioms and slang.
- Explain *why* before *how*. Every rule gets a reason.
- Use tables for comparisons, numbered lists for procedures, fenced code blocks with a language tag (`bash`, `json`, `markdown`, `yaml`, `text`) for anything typed or shown.
- Bold sparingly, for the key term in a sentence. No emoji except the status markers and level markers in headers.
- Keep beginner steps gentle; in advanced steps assume earlier phases are known and link back to them instead of re-explaining (e.g. `see [2.6 Permission modes](../../02-memory-and-configuration/06-permission-modes/README.md)`).
- Use one running practice project across examples where possible (a small SaaS app: auth, database, API, React frontend), so lessons build on each other.

## Commands

```bash
python3 scripts/check_links.py        # verify every relative link resolves; run after any edit
grep -rl "Not written yet" --include=README.md . | sort   # list steps still to write
```

## Don'ts

- Don't edit `doc/`.
- Don't delete or rename step folders without the user asking; if you must, fix all links.
- Don't write several steps in one go by copying a pattern: each topic needs its own research.
- Don't drop the "Try it yourself" or "Check your understanding" sections: they turn reading into learning.
