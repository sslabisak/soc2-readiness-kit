#!/usr/bin/env python3
"""Readiness scorecard for one quarter.

Answers two questions before the auditor asks them:

  1. Does every criterion in scope have at least one control mapped to it?
  2. Does every operating control have evidence on file for this quarter?

Example:
  python3 scripts/control_status.py --period 2026-Q3 \
      --controls controls/control-matrix.csv --criteria controls/criteria-in-scope.csv \
      --manifest sample-output/evidence/manifest.csv --out sample-output/scorecard-2026-Q3.md
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def split(cell: str) -> list[str]:
    return [part.strip() for part in cell.split(";") if part.strip()]


def evidence_expected(control: dict, period: str) -> bool:
    """Evidence is expected from an operating control every quarter, or in its named quarter."""
    if control["status"] != "Operating":
        return False
    due = control["evidence_due"]
    return due == "Every quarter" or due == period[-2:]


def build(controls: list[dict], criteria: list[dict], manifest: list[dict], period: str) -> dict:
    in_scope = [row["criterion"] for row in criteria if row["in_scope"].lower() == "yes"]
    mapped = {}
    for control in controls:
        for criterion in split(control["soc2_criteria"]):
            mapped.setdefault(criterion, []).append(control["control_id"])

    files = {}
    for row in manifest:
        if row["period"] == period:
            files.setdefault(row["control_id"], []).append(row)

    rows = []
    for control in controls:
        count = len(files.get(control["control_id"], []))
        if not evidence_expected(control, period):
            state = "Not due this quarter" if control["status"] == "Operating" else control["status"]
        else:
            state = "Evidence on file" if count else "Evidence missing"
        rows.append({**control, "files": count, "state": state})

    return {
        "rows": rows,
        "unmapped": [c for c in in_scope if c not in mapped],
        "out_of_scope_refs": sorted(set(mapped) - set(in_scope)),
        "in_scope": in_scope,
        "expected": [r for r in rows if r["state"].startswith("Evidence")],
        "missing": [r for r in rows if r["state"] == "Evidence missing"],
    }


def render(result: dict, period: str) -> str:
    rows, expected, missing = result["rows"], result["expected"], result["missing"]
    lines = [
        f"# Readiness Scorecard: {period}",
        "",
        f"- **Controls:** {len(rows)} "
        f"({sum(r['status'] == 'Operating' for r in rows)} operating, "
        f"{sum(r['status'] == 'In progress' for r in rows)} in progress, "
        f"{sum(r['status'] == 'Planned' for r in rows)} planned)",
        f"- **Criteria in scope:** {len(result['in_scope'])}; "
        f"with no control mapped: {len(result['unmapped'])}",
        f"- **Evidence:** {len(expected) - len(missing)} of {len(expected)} operating controls "
        f"have evidence on file for {period}",
        "",
    ]
    if result["unmapped"]:
        lines += ["## Criteria with no control", "", ", ".join(result["unmapped"]), ""]
    if result["out_of_scope_refs"]:
        lines += ["## Criteria referenced but not in scope", "", ", ".join(result["out_of_scope_refs"]), ""]

    lines += ["## Needs attention", ""]
    attention = missing + [r for r in rows if r["status"] != "Operating"]
    if attention:
        lines += ["| Control | Owner | State | What is expected |", "|---|---|---|---|"]
        lines += [f"| {r['control_id']} | {r['owner']} | {r['state']} | {r['evidence']} |" for r in attention]
    else:
        lines.append("Nothing.")

    lines += ["", "## All controls", "", "| Control | Domain | Owner | Frequency | Files | State |",
              "|---|---|---|---|---|---|"]
    lines += [f"| {r['control_id']} | {r['domain']} | {r['owner']} | {r['frequency']} | {r['files']} | {r['state']} |"
              for r in rows]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the readiness scorecard for one quarter.")
    parser.add_argument("--period", required=True, help="such as 2026-Q3")
    parser.add_argument("--controls", required=True, type=Path)
    parser.add_argument("--criteria", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)

    result = build(read_csv(args.controls), read_csv(args.criteria), read_csv(args.manifest), args.period)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(result, args.period), encoding="utf-8")

    expected, missing = result["expected"], result["missing"]
    print(f"{args.period}: {len(expected) - len(missing)} of {len(expected)} operating controls have evidence; "
          f"{len(result['unmapped'])} criteria unmapped.")
    for row in missing:
        print(f"MISSING  {row['control_id']}  {row['evidence']}")
    return 1 if missing or result["unmapped"] else 0


if __name__ == "__main__":
    sys.exit(main())
