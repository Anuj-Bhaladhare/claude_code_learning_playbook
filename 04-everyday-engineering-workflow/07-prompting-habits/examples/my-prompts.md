# My prompt library

Prompts that worked on this project, adapted from the official Prompt library.
Replace `<…>` placeholders each time. When a prompt here is used for the third time, consider turning it into a skill (Phase 6).

## Orientation

- Overview: `give me an overview of this codebase: architecture, key directories, and how the pieces connect`
- Before deleting: `what would break if I deleted <symbol>?`
- Scope a change: `which files would I need to touch to <change>?`

## Bugs

- Reproduce first: `<symptom>. start in <path>. write a failing test that reproduces it, run it, and show me it fails. don't fix anything yet.`
- Root cause: `here is a build error. fix the root cause and verify the build succeeds` (paste the error first)

## Features

- Follow a pattern: `look at how <existing thing> is implemented to understand the pattern, then build <new thing> the same way`
- Tests first: `write tests for <feature> first, then implement it until they pass`

## Course correction

- Wrong approach: `that is not right: <constraint>. try a different approach`
- Too much: `that is too much. keep only the changes to <area> and undo your other edits`
- Make it stick: `you keep <mistake>. add a rule to CLAUDE.md so this stops happening`

## Review and wrap-up

- Before commit: `review my uncommitted changes and flag anything that looks risky before I commit`
- End of session: `summarize what we did this session and suggest what to add to CLAUDE.md`

## My own (added after they worked)

- 
