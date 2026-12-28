#!/usr/bin/env sh
# Pre-commit guard: the Phase 1 scorecard files match Traceability.
# A commit that includes Traceability or any scorecard file must carry the
# files scripts/generate_scorecard.py makes from that Traceability; a hand
# edit or a forgotten regenerate is refused (Basheer, 2026-12-14 and
# 2026-12-28; docs/Rule-Cut-Down-Implementation-Plan.md, rule 59). Checks the
# staged copies, so another session's unsaved changes never count.
#
# Called from .githooks/pre-commit.

GENERATOR=scripts/generate_scorecard.py
set -- docs/Signed-Requirements-to-PRD-Traceability.md \
  docs/Phase1-Delivery-Scorecard.md \
  .scratch/phase1-scorecard.html \
  .scratch/phase1-scorecard-by-status.html

cd "$(git rev-parse --show-toplevel)" || exit 1
if git diff --cached --quiet -- "$@"; then
  exit 0
fi

TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT

# The generator reads the files next to itself, so it checks the copies.
if git checkout-index --prefix="$TMP/" -- "$GENERATOR" "$@" &&
  python -X utf8 "$TMP/$GENERATOR" --check; then
  exit 0
fi
echo "Commit refused: the scorecard files in this commit don't match Traceability."
echo "Never hand-edit them. Run: python $GENERATOR"
echo "then stage Traceability and all three scorecard files, and commit again."
exit 1
