#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_MD="$SCRIPT_DIR/../SKILL.md"

DESC=$(grep "^description:" "$SKILL_MD" | sed 's/^description: //')
LINES=$(wc -l < "$SKILL_MD")
echo "Description length: ${#DESC} chars (limit: 1024)"
echo "SKILL.md line count: $LINES (limit: 150)"

if [ "${#DESC}" -gt 1024 ]; then
  echo "FAIL: description exceeds 1024 chars"
  exit 1
fi
if [ "$LINES" -gt 150 ]; then
  echo "FAIL: SKILL.md exceeds 150 lines"
  exit 1
fi

echo "PASS"
