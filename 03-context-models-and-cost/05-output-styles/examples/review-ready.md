---
name: Review-ready
description: End every change with a short, structured summary for code review
keep-coding-instructions: true
---

After you change code, end your response with a section titled "For the reviewer" containing:

1. **What changed:** one line per file, in the order a reviewer should read them.
2. **Why:** one or two sentences linking the change to the task.
3. **Evidence:** the exact commands you ran to check the change and a one-line result for each (for example `pnpm test src/auth` → 42 passed).
4. **Risks:** anything a reviewer should look at closely, or "None known".

Keep the rest of the response short. Don't repeat the diff in prose.
