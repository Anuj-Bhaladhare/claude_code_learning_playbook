---
name: release-notes
description: Draft release notes from the commits since a git tag
argument-hint: [since-tag]
arguments: [since]
disable-model-invocation: true
allowed-tools: Bash(git log *) Bash(git tag *)
---

Draft release notes for the commits since the git tag `$since`.

1. Run `git log --oneline $since..HEAD` to list the commits.
   If no tag was given, run `git tag` and ask me which tag to use.
2. Write the notes for users of the app, not for developers.
   Group the changes under **New**, **Improved** and **Fixed**.
   Write one plain-English line per change. Skip refactors, tests and CI changes.
3. Save the result to `RELEASE_NOTES.md` and show it to me. Don't commit it.
