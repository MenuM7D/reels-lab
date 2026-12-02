#!/usr/bin/env bash
# One-command skills setup check: every skills/ folder has SKILL.md and a LICENSE, and is documented in THIRD_PARTY.md.
# Usage: skills/setup.sh   (exit 1 and print what is missing)
set -u
cd "$(dirname "$0")/.."
fail=0
for d in skills/*/; do
  n=$(basename "$d")
  [ -f "$d/SKILL.md" ] || { echo "MISSING $n/SKILL.md"; fail=1; }
  ls "$d" | grep -qi '^LICENSE' || { echo "MISSING $n LICENSE"; fail=1; }
  grep -q "## $n" skills/THIRD_PARTY.md || { echo "MISSING $n in skills/THIRD_PARTY.md"; fail=1; }
done
[ "$fail" = 0 ] && echo "skills OK: $(ls -d skills/*/ | wc -l | tr -d ' ') skills installed and documented"
exit $fail
