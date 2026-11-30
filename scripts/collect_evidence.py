#!/usr/bin/env python3
"""Log evidence files in a manifest, and verify them later.

Evidence is only useful to an auditor if it can be tied to a control and a
date, and if nobody can quietly change it afterward. This script enforces a
file name rule, records a SHA-256 hash for each file, and can re-check those
hashes at any time.

File name rule:  <CONTROL-ID>__<short-description>__<YYYY-MM-DD>.<ext>
Example:         AC-03__access-review-record__2026-10-05.md

Collect:
  python3 scripts/collect_evidence.py collect --drop sample-data/evidence-drop/2026-Q3 \
      --period 2026-Q3 --controls controls/control-matrix.csv \
      --manifest sample-output/evidence/manifest.csv
Verify:
  python3 scripts/collect_evidence.py verify --manifest sample-output/evidence/manifest.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

NAME_RULE = re.compile(r"^(?P<control>[A-Z]{2}-\d{2})__(?P<what>[a-z0-9-]+)__(?P<day>\d{4}-\d{2}-\d{2})\.[A-Za-z0-9]+$")
FIELDS = ["control_id", "period", "evidence_date", "description", "path", "sha256", "bytes",
          "collected_at", "collector"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def collect(args) -> int:
    with args.controls.open(newline="", encoding="utf-8") as handle:
        known = {row["control_id"] for row in csv.DictReader(handle)}
    existing = read_manifest(args.manifest)
    already = {row["sha256"] for row in existing}
    stamp = args.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    added, rejected = [], []
    for path in sorted(p for p in args.drop.iterdir() if p.is_file()):
        match = NAME_RULE.match(path.name)
        if not match:
            rejected.append((path.name, "name does not follow the rule"))
            continue
        if match["control"] not in known:
            rejected.append((path.name, f"{match['control']} is not in the control matrix"))
            continue
        try:
            date.fromisoformat(match["day"])
        except ValueError:
            rejected.append((path.name, "date is not a real date"))
            continue
        digest = sha256(path)
        if digest in already:
            continue                      # same file logged before; the manifest is append-only
        added.append({
            "control_id": match["control"], "period": args.period, "evidence_date": match["day"],
            "description": match["what"].replace("-", " "), "path": path.as_posix(),
            "sha256": digest, "bytes": path.stat().st_size,
            "collected_at": stamp, "collector": args.collector,
        })

    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.manifest.open("w", newline="", encoding="utf-8") as handle:
        out = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        out.writeheader()
        out.writerows(existing + added)

    print(f"Logged {len(added)} new file{'' if len(added) == 1 else 's'}; manifest now holds {len(existing) + len(added)}.")
    for name, reason in rejected:
        print(f"REJECTED {name}: {reason}")
    return 1 if rejected else 0


def verify(args) -> int:
    problems = 0
    rows = read_manifest(args.manifest)
    for row in rows:
        path = Path(row["path"])
        if not path.exists():
            print(f"MISSING  {row['path']}")
            problems += 1
        elif sha256(path) != row["sha256"]:
            print(f"CHANGED  {row['path']}")
            problems += 1
    print(f"Checked {len(rows)} file{'' if len(rows) == 1 else 's'}: {problems} problem{'' if problems == 1 else 's'}.")
    return 1 if problems else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Log and verify audit evidence.")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("collect", help="log new files from a drop folder")
    add.add_argument("--drop", required=True, type=Path)
    add.add_argument("--period", required=True)
    add.add_argument("--controls", required=True, type=Path)
    add.add_argument("--manifest", required=True, type=Path)
    add.add_argument("--collector", default="Compliance Manager")
    add.add_argument("--now", help="timestamp to record, for repeatable runs")
    add.set_defaults(run=collect)

    check = commands.add_parser("verify", help="confirm logged files exist and are unchanged")
    check.add_argument("--manifest", required=True, type=Path)
    check.set_defaults(run=verify)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
