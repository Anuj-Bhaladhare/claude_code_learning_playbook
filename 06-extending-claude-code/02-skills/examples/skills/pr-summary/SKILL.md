---
name: pr-summary
description: Summarize the changes in the current pull request
context: fork
agent: Explore
allowed-tools: Bash(gh *)
---

## Pull request context

- PR diff: !`gh pr diff`
- PR comments: !`gh pr view --comments`
- Changed files: !`gh pr diff --name-only`

## Your task

Summarize this pull request in at most 10 lines:

1. What it changes, and why (from the description and comments).
2. The riskiest file, and one sentence on why.
3. Any open reviewer question that isn't answered yet.
