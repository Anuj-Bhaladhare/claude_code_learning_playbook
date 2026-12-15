# team-toolkit

An example Claude Code plugin from step 6.6 of the playbook. It packages the team setup built in steps 6.2 and 6.3, so any repository can install it in one command.

| Component | What it does |
| --- | --- |
| `/team-toolkit:api-conventions` | Skill: the team's REST API conventions. Claude loads it when you work on endpoints. |
| `/team-toolkit:release-notes <tag>` | Skill: drafts release notes from commits since a tag. Only you can run it. |
| `PreToolUse` hook | Blocks edits to `.env`, `pnpm-lock.yaml`, `.git/` and `prisma/migrations/`. |
| `PostToolUse` hook | Formats every edited file with Prettier. |

## Install

```text
/plugin install team-toolkit --marketplace <owner>/<repo>
```

Replace `<owner>/<repo>` with the repository that holds this marketplace. Requirements: `jq` and `npx` on your `PATH`.

Test the plugin's behavior with `claude plugin eval .` (see `evals/`).
