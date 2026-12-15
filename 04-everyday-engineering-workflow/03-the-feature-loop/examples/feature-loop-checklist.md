# Feature loop checklist

Feature: ______________________   Branch: ______________________   Date: __________

## 1. Branch
- [ ] `git switch -c <branch>` from an up-to-date main
- [ ] Session named after the branch: `claude -n <branch>`

## 2. Spec (skip for trivial changes)
- [ ] Interview prompt run; `SPEC.md` written and read by me
- [ ] Open questions answered; "done when" is a list of checkable items
- [ ] `/clear` (or a new session) before building

## 3. Plan
- [ ] Plan mode (`Shift+Tab` → `⏸ plan mode on`, or `/plan <task>`)
- [ ] I pushed back at least once: files, approach, risks, what's out of scope
- [ ] Plan approved

## 4. Test first
- [ ] Failing test(s) written for the behaviour in the spec
- [ ] I saw them fail, with the command and output

## 5. Implement against the check
- [ ] "Make it pass; run the suite and typecheck; show me the output"
- [ ] For long runs: `/goal <pass/fail condition>`
- [ ] Final command output seen: tests ✅ typecheck ✅ lint ✅

## 6. Verify the real app
- [ ] `/verify` (or run the app myself) and looked at the result
- [ ] Empty, error and edge states checked

## 7. Review and ship (Phase 5)
- [ ] Read the full diff myself
- [ ] Independent review: `/code-review`, or a subagent against `SPEC.md` with "skip style"
- [ ] PR opened; I merge, not Claude

## Notes
- Corrections needed and why (cause 1–4 from step 0.5):
- One line to add to `CLAUDE.md`, a skill or a hook:
