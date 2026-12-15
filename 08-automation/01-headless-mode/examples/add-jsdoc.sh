#!/usr/bin/env bash
# add-jsdoc.sh: run one headless Claude Code call per file, with caps and an OK/FAIL reply.
#
# Usage:
#   ./add-jsdoc.sh files.txt          # files.txt holds one path per line
#
# Start with 3 files. Read the diffs. Fix the prompt. Then run the rest.
# Requires: claude, jq, git. Run it from the project root, on a branch.

set -u

LIST="${1:?usage: add-jsdoc.sh <file with one path per line>}"
LOG_DIR=".claude-runs"
mkdir -p "$LOG_DIR"

ok=0
fail=0

while IFS= read -r file || [ -n "$file" ]; do
  [ -z "$file" ] && continue
  log="$LOG_DIR/$(echo "$file" | tr '/' '_').json"

  claude -p "Add JSDoc comments to every exported function in $file.
Don't change any code, only add comments.
When you're done, reply with exactly OK on the last line, or FAIL if you couldn't do it." \
    --allowedTools "Read,Edit" \
    --permission-mode dontAsk \
    --max-turns 20 \
    --max-budget-usd 1.00 \
    --output-format json < /dev/null > "$log"   # < /dev/null: claude -p reads stdin, which would eat the file list
  status=$?

  last_line=$(jq -r '.result // ""' "$log" 2>/dev/null | tail -n 1)
  cost=$(jq -r '.total_cost_usd // "?"' "$log" 2>/dev/null)

  if [ "$status" -eq 0 ] && [ "$last_line" = "OK" ]; then
    ok=$((ok + 1))
    echo "OK    $file  (\$$cost)"
  else
    fail=$((fail + 1))
    echo "FAIL  $file  (exit $status, see $log)"
  fi
done < "$LIST"

echo "---"
echo "$ok OK, $fail FAIL. Review the changes with: git diff"
[ "$fail" -eq 0 ]
