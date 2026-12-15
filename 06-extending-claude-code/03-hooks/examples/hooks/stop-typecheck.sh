#!/bin/bash
# stop-typecheck.sh: Stop hook.
# Runs the typecheck when Claude tries to finish. If it fails, exit 2 keeps Claude
# working and sends the errors (stderr) back to Claude.

INPUT=$(cat)

# If Claude is already continuing because of a Stop hook, let it stop.
# This is the docs' guard against a loop on errors that never get fixed.
if [ "$(echo "$INPUT" | jq -r '.stop_hook_active')" = "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR" || exit 0

if ! OUTPUT=$(pnpm tsc --noEmit 2>&1); then
  echo "Typecheck failed. Fix these errors before you finish:" >&2
  echo "$OUTPUT" | head -40 >&2
  exit 2
fi

exit 0
