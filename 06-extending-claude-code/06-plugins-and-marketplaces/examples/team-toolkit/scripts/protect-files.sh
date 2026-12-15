#!/bin/bash
# protect-files.sh: PreToolUse hook for Edit|Write.
# Blocks edits to protected paths. Adapted from the docs' "Block edits to protected files" example.

INPUT=$(cat)

# Exit 2 if jq can't read the input.
# A missing file_path becomes an empty string, so the script doesn't block the call.
FILE_PATH=$(echo "$INPUT" | jq -er '.tool_input.file_path // ""') || { echo "Blocked: can't read hook input" >&2; exit 2; }

# Normalize Windows backslash separators so the patterns below match
FILE_PATH="${FILE_PATH//\\//}"

# Edit this list for your project. Matching is a plain substring check.
PROTECTED_PATTERNS=(".env" "pnpm-lock.yaml" ".git/" "prisma/migrations/")

for pattern in "${PROTECTED_PATTERNS[@]}"; do
  if [[ "$FILE_PATH" == *"$pattern"* ]]; then
    echo "Blocked: $FILE_PATH matches protected pattern '$pattern'" >&2
    exit 2
  fi
done

exit 0
