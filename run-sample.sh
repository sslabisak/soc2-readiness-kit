#!/usr/bin/env bash
# Rebuilds everything in sample-output/ from sample-data/. Run from the repository root.
set -euo pipefail

REVIEW=sample-output/access-review-2026-Q3
DROP=sample-data/evidence-drop/2026-Q3

echo "1. Access review on the October 5 exports"
python3 scripts/access_review.py --data sample-data/2026-10-05 --period 2026-Q3 \
    --as-of 2026-10-05 --out "$REVIEW"

echo "2. Follow-up on the October 19 exports (exits 1 when a decision is overdue)"
python3 scripts/followup.py --review "$REVIEW" --data sample-data/2026-10-19 --as-of 2026-10-19 || true

echo "3. File the review and the follow-up as evidence"
cp "$REVIEW/review-record.md"      "$DROP/AC-03__access-review-record__2026-10-05.md"
cp "$REVIEW/remediation-status.md" "$DROP/AC-03__access-review-follow-up__2026-10-19.md"

echo "4. Log evidence in the manifest and verify the hashes"
rm -f sample-output/evidence/manifest.csv
python3 scripts/collect_evidence.py collect --drop "$DROP" --period 2026-Q3 \
    --controls controls/control-matrix.csv --manifest sample-output/evidence/manifest.csv \
    --now 2026-10-19T17:00:00Z
python3 scripts/collect_evidence.py verify --manifest sample-output/evidence/manifest.csv

echo "5. Readiness scorecard (exits 1 when evidence is missing)"
python3 scripts/control_status.py --period 2026-Q3 --controls controls/control-matrix.csv \
    --criteria controls/criteria-in-scope.csv --manifest sample-output/evidence/manifest.csv \
    --out sample-output/scorecard-2026-Q3.md || true
