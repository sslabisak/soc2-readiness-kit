#!/usr/bin/env python3
"""Confirm that access review decisions were carried out.

An access review is only half a control. The other half is proof that each
account the reviewer said to remove was removed. This script reads the
reviewer's decisions, runs the same rules against a later set of exports,
and reports each exception as Closed, Open, Overdue, or Accepted.

Example:
  python3 scripts/followup.py --review sample-output/access-review-2026-Q3 \
      --data sample-data/2026-10-19 --as-of 2026-10-19
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from access_review import read_csv, run_review  # noqa: E402


def status_for(decision: str, still_present: bool, due: date | None, as_of: date) -> str:
    if decision.lower().startswith("keep"):
        return "Accepted"
    if not still_present:
        return "Closed"
    if due is not None and due < as_of:
        return "Overdue"
    return "Open"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check that access review decisions were carried out.")
    parser.add_argument("--review", required=True, type=Path,
                        help="folder holding findings.csv and decisions.csv from the review")
    parser.add_argument("--data", required=True, type=Path, help="folder with the later exports")
    parser.add_argument("--as-of", required=True, type=date.fromisoformat, help="date of the later exports")
    args = parser.parse_args(argv)

    findings = {row["finding_id"]: row for row in read_csv(args.review / "findings.csv")}
    decisions = {row["finding_id"]: row for row in read_csv(args.review / "decisions.csv")}
    undecided = sorted(set(findings) - set(decisions))
    if undecided:
        print("No decision recorded for: " + ", ".join(undecided))
        return 2

    present_now = {f.key for f in run_review(args.data, args.as_of)["findings"]}

    rows = []
    for finding_id, finding in findings.items():
        decision = decisions[finding_id]
        due = date.fromisoformat(decision["due_date"]) if decision.get("due_date") else None
        still = (finding["rule"], finding["system"], finding["account"]) in present_now
        rows.append({
            "finding_id": finding_id,
            "severity": finding["severity"],
            "system": finding["system"],
            "account": finding["account"],
            "decision": decision["decision"],
            "ticket": decision.get("ticket", ""),
            "due_date": decision.get("due_date", ""),
            "status": status_for(decision["decision"], still, due, args.as_of),
            "note": decision.get("reason", ""),
        })

    with (args.review / "remediation-status.csv").open("w", newline="", encoding="utf-8") as handle:
        out = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)

    counts = {s: sum(r["status"] == s for r in rows) for s in ["Closed", "Accepted", "Open", "Overdue"]}
    lines = [
        "# Access Review Follow-Up",
        "",
        f"- **Review folder:** {args.review.name}",
        f"- **Checked against exports dated:** {args.as_of}",
        f"- **Result:** {counts['Closed']} closed, {counts['Accepted']} accepted with a written reason, "
        f"{counts['Open']} open, {counts['Overdue']} overdue",
        "",
        "| ID | Severity | System | Account | Decision | Ticket | Due | Status | Reason or note |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    lines += [f"| {r['finding_id']} | {r['severity']} | {r['system']} | {r['account']} | {r['decision']} | "
              f"{r['ticket']} | {r['due_date']} | **{r['status']}** | {r['note']} |" for r in rows]
    lines += ["", "Closed means the exception no longer appears when the same rules run on the later exports.", ""]
    (args.review / "remediation-status.md").write_text("\n".join(lines), encoding="utf-8")

    print(", ".join(f"{n} {s.lower()}" for s, n in counts.items()))
    return 1 if counts["Overdue"] else 0


if __name__ == "__main__":
    sys.exit(main())
