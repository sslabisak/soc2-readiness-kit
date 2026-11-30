#!/usr/bin/env python3
"""Quarterly user access review.

Reads the HR roster and one account export per system, applies six rules,
and writes three files an auditor can test:

  population.csv     every account reviewed (shows the review was complete)
  findings.csv       every exception, with the rule, severity, and control
  review-record.md   the record a reviewer signs, with input file hashes

Standard library only. Python 3.9 or later.

Example:
  python3 scripts/access_review.py --data sample-data/2026-10-05 \
      --period 2026-Q3 --as-of 2026-10-05 --out sample-output/access-review-2026-Q3
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

SEVERITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

# rule id -> (what it checks, severity, control it supports, recommended action)
RULES = {
    "TERMINATED_ACTIVE": (
        "An account is still active for a person whose employment or contract has ended.",
        "High", "HR-03", "Remove the account and review its activity since the end date."),
    "NO_ROSTER_MATCH": (
        "A human account does not match anyone on the HR roster.",
        "High", "AC-02", "Identify the owner or remove the account."),
    "ADMIN_NO_MFA": (
        "A privileged human account has no multi-factor authentication.",
        "High", "AC-01", "Enroll in multi-factor authentication or remove the privilege."),
    "NO_MFA": (
        "A human account has no multi-factor authentication.",
        "Medium", "AC-01", "Enroll in multi-factor authentication."),
    "PRIVILEGE_OUTSIDE_ROLE": (
        "A privileged role is held by someone whose department is not approved for it.",
        "Medium", "AC-04", "Remove the privilege, or approve it and update the role matrix."),
    "SERVICE_ACCOUNT_OWNER": (
        "A service account has no owner, or its owner has left.",
        "Medium", "AC-06", "Assign a current owner and rotate the credential."),
    "DORMANT": (
        "An account has had no activity within the dormancy window.",
        "Low", "AC-03", "Confirm the need with the manager or remove the account."),
}

TRUE_VALUES = {"true", "yes", "y", "1", "enabled", "enrolled"}
FALSE_VALUES = {"false", "no", "n", "0", "disabled", "not enrolled"}


@dataclass
class Person:
    employee_id: str
    name: str
    email: str
    department: str
    title: str
    employment_type: str
    end_date: date | None

    def ended_before(self, day: date) -> bool:
        return self.end_date is not None and self.end_date < day


@dataclass
class Account:
    system: str
    account: str
    email: str
    kind: str                 # "human" or "service"
    role: str
    privileged: bool
    mfa: bool | None          # None means the export does not report it
    last_activity: date | None
    owner_email: str


@dataclass
class Finding:
    rule: str
    system: str
    account: str
    person: str
    detail: str
    finding_id: str = ""
    severity: str = field(init=False)
    control: str = field(init=False)
    action: str = field(init=False)

    def __post_init__(self):
        _, self.severity, self.control, self.action = RULES[self.rule]

    @property
    def key(self) -> tuple[str, str, str]:
        """Identifies the same exception across two runs."""
        return (self.rule, self.system, self.account)


# ---------- reading inputs ----------

def parse_date(value: str) -> date | None:
    value = (value or "").strip()
    return date.fromisoformat(value[:10]) if value else None


def parse_flag(value: str) -> bool | None:
    value = (value or "").strip().lower()
    if value in TRUE_VALUES:
        return True
    if value in FALSE_VALUES:
        return False
    return None


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_roster(path: Path) -> dict[str, Person]:
    roster = {}
    for row in read_csv(path):
        person = Person(
            employee_id=row["employee_id"].strip(),
            name=row["name"].strip(),
            email=row["email"].strip().lower(),
            department=row["department"].strip(),
            title=row["title"].strip(),
            employment_type=row["employment_type"].strip(),
            end_date=parse_date(row.get("end_date", "")),
        )
        roster[person.email] = person
    return roster


def load_role_matrix(path: Path) -> dict[tuple[str, str], set[str]]:
    matrix = {}
    for row in read_csv(path):
        departments = {d.strip() for d in row["allowed_departments"].split(";") if d.strip()}
        matrix[(row["system"].strip(), row["role"].strip())] = departments
    return matrix


def load_accounts(system: dict, data_dir: Path) -> list[Account]:
    """Read one system's export and keep only the accounts that can still sign in."""
    columns = system["columns"]
    active_values = {v.lower() for v in system.get("active_values", [])}
    privileged_roles = set(system.get("privileged_roles", []))

    def cell(row: dict, name: str) -> str:
        return (row.get(columns.get(name, ""), "") or "").strip()

    accounts = []
    for row in read_csv(data_dir / system["file"]):
        if active_values and cell(row, "status").lower() not in active_values:
            continue
        role = cell(row, "role")
        accounts.append(Account(
            system=system["name"],
            account=cell(row, "account"),
            email=cell(row, "email").lower(),
            kind="service" if cell(row, "type").lower() == "service" else "human",
            role=role,
            privileged=role in privileged_roles,
            mfa=parse_flag(cell(row, "mfa")) if "mfa" in columns else None,
            last_activity=parse_date(cell(row, "last_activity")),
            owner_email=cell(row, "owner").lower(),
        ))
    return accounts


# ---------- the rules ----------

def review_account(acct: Account, roster: dict[str, Person], matrix: dict,
                   as_of: date, dormant_days: int) -> list[Finding]:
    """Apply every rule to one account and return its exceptions."""
    found = []

    def add(rule: str, person: str, detail: str):
        found.append(Finding(rule, acct.system, acct.account, person, detail))

    if acct.kind == "service":
        owner = roster.get(acct.owner_email)
        if not acct.owner_email:
            add("SERVICE_ACCOUNT_OWNER", "", "No owner is recorded.")
        elif owner is None:
            add("SERVICE_ACCOUNT_OWNER", acct.owner_email, "The recorded owner is not on the roster.")
        elif owner.ended_before(as_of):
            add("SERVICE_ACCOUNT_OWNER", owner.name, f"Owner left on {owner.end_date}.")
    else:
        person = roster.get(acct.email)
        if person is None:
            add("NO_ROSTER_MATCH", "", f"{acct.email or 'No email'} is not on the roster.")
            return found            # removal is the answer; other rules add nothing
        if person.ended_before(as_of):
            days = (as_of - person.end_date).days
            add("TERMINATED_ACTIVE", person.name,
                f"{person.employment_type.capitalize()} ended {person.end_date}; "
                f"account still active {days} days later. Role: {acct.role}.")
            return found
        if acct.mfa is False:
            rule = "ADMIN_NO_MFA" if acct.privileged else "NO_MFA"
            add(rule, person.name, f"Role: {acct.role}.")
        if acct.privileged:
            allowed = matrix.get((acct.system, acct.role), set())
            if person.department not in allowed:
                add("PRIVILEGE_OUTSIDE_ROLE", person.name,
                    f"{person.department} holds {acct.role}; approved: {', '.join(sorted(allowed)) or 'none'}.")

    cutoff = as_of - timedelta(days=dormant_days)
    if acct.last_activity is not None and acct.last_activity < cutoff:
        name = roster[acct.email].name if acct.email in roster else ""
        add("DORMANT", name, f"Last activity {acct.last_activity}, more than {dormant_days} days ago.")
    return found


def run_review(data_dir: Path, as_of: date) -> dict:
    """Load every input in a snapshot folder and apply the rules."""
    config = json.loads((data_dir / "systems.json").read_text(encoding="utf-8"))
    roster_path = data_dir / config["roster"]
    matrix_path = data_dir / config["role_matrix"]
    roster = load_roster(roster_path)
    matrix = load_role_matrix(matrix_path)

    accounts, findings = [], []
    for system in config["systems"]:
        system_accounts = load_accounts(system, data_dir)
        accounts.extend(system_accounts)
        for acct in system_accounts:
            findings.extend(review_account(acct, roster, matrix, as_of, config["dormant_days"]))

    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.system, f.account, f.rule))
    return {"config": config, "roster": roster, "accounts": accounts, "findings": findings,
            "inputs": [roster_path, matrix_path] + [data_dir / s["file"] for s in config["systems"]]}


# ---------- writing outputs ----------

def write_population(path: Path, accounts: list[Account], roster: dict[str, Person]):
    with path.open("w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["system", "account", "email", "person", "department", "account_type",
                      "role", "privileged", "mfa", "last_activity", "owner"])
        for a in accounts:
            person = roster.get(a.email)
            mfa = "not reported" if a.mfa is None else ("yes" if a.mfa else "no")
            out.writerow([a.system, a.account, a.email, person.name if person else "",
                          person.department if person else "", a.kind, a.role,
                          "yes" if a.privileged else "no", mfa, a.last_activity or "", a.owner_email])


def write_findings(path: Path, findings: list[Finding]):
    with path.open("w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["finding_id", "severity", "rule", "system", "account", "person",
                      "detail", "control", "recommended_action"])
        for f in findings:
            out.writerow([f.finding_id, f.severity, f.rule, f.system, f.account, f.person,
                          f.detail, f.control, f.action])


def write_record(path: Path, result: dict, period: str, as_of: date, preparer: str):
    config, accounts, findings, roster = (result[k] for k in ("config", "accounts", "findings", "roster"))
    lines = [
        f"# User Access Review: {period}",
        "",
        f"- **Review date:** {as_of}",
        f"- **Prepared by:** {preparer}",
        f"- **Systems reviewed:** {len(config['systems'])}",
        f"- **Accounts reviewed:** {len(accounts)}",
        f"- **Exceptions found:** {len(findings)} "
        f"({', '.join(str(sum(f.severity == s for f in findings)) + ' ' + s.lower() for s in SEVERITY_ORDER)})",
        f"- **Accounts with no exception:** {len(accounts) - len({(f.system, f.account) for f in findings})}",
        "",
        "## Systems",
        "",
        "| System | Accounts | Privileged | Service accounts | Exceptions |",
        "|---|---|---|---|---|",
    ]
    for system in config["systems"]:
        mine = [a for a in accounts if a.system == system["name"]]
        lines.append(f"| {system['name']} | {len(mine)} | {sum(a.privileged for a in mine)} | "
                     f"{sum(a.kind == 'service' for a in mine)} | "
                     f"{sum(f.system == system['name'] for f in findings)} |")
    notes = [f"- **{s['name']}:** {s['note']}" for s in config["systems"] if s.get("note")]
    if notes:
        lines += ["", *notes]

    ended = sum(1 for p in roster.values() if p.ended_before(as_of))
    lines += [
        "", "## Inputs", "",
        f"The roster lists {len(roster)} people, {ended} of whom had left before the review date. "
        "Each input file is identified by its SHA-256 hash, so anyone can confirm later that the "
        "review ran on these exact exports.", "",
        "| File | SHA-256 |", "|---|---|",
    ]
    lines += [f"| {p.name} | `{sha256(p)}` |" for p in result["inputs"]]

    lines += ["", "## Rules applied", "",
              f"Dormancy window: {config['dormant_days']} days.", "",
              "| Rule | What it checks | Severity | Control |", "|---|---|---|---|"]
    lines += [f"| {rule} | {text} | {severity} | {control} |"
              for rule, (text, severity, control, _) in RULES.items()]

    lines += ["", "## Exceptions", ""]
    if findings:
        lines += ["| ID | Severity | System | Account | Person | Detail | Recommended action |",
                  "|---|---|---|---|---|---|---|"]
        lines += [f"| {f.finding_id} | {f.severity} | {f.system} | {f.account} | {f.person or 'Unknown'} | "
                  f"{f.detail} | {f.action} |" for f in findings]
    else:
        lines.append("None.")

    lines += [
        "", "## Reviewer decisions", "",
        "The reviewer records one decision for each exception in `decisions.csv`: Remove, Change, "
        "or Keep with a written reason. Each Remove or Change carries a ticket and a due date. "
        "`followup.py` then checks a later export to confirm the change was made.", "",
        "| Reviewed by | Role | Date | Signature |", "|---|---|---|---|", "|  |  |  |  |", "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run a user access review.")
    parser.add_argument("--data", required=True, type=Path, help="folder with systems.json and the exports")
    parser.add_argument("--period", required=True, help="label for the review period, such as 2026-Q3")
    parser.add_argument("--as-of", required=True, type=date.fromisoformat, help="review date, YYYY-MM-DD")
    parser.add_argument("--out", required=True, type=Path, help="folder for the output files")
    parser.add_argument("--preparer", default="Compliance Manager")
    parser.add_argument("--fail-on", choices=["High", "Medium", "Low", "none"], default="none",
                        help="exit with status 1 if an exception at this severity or above exists")
    args = parser.parse_args(argv)

    result = run_review(args.data, args.as_of)
    prefix = "AR-" + args.period.replace("-", "")
    for number, finding in enumerate(result["findings"], start=1):
        finding.finding_id = f"{prefix}-{number:03d}"

    args.out.mkdir(parents=True, exist_ok=True)
    write_population(args.out / "population.csv", result["accounts"], result["roster"])
    write_findings(args.out / "findings.csv", result["findings"])
    write_record(args.out / "review-record.md", result, args.period, args.as_of, args.preparer)

    findings = result["findings"]
    counts = ", ".join(f"{sum(f.severity == s for f in findings)} {s.lower()}" for s in SEVERITY_ORDER)
    print(f"{args.period}: reviewed {len(result['accounts'])} accounts across "
          f"{len(result['config']['systems'])} systems; {len(findings)} exceptions ({counts}).")
    print(f"Wrote population.csv, findings.csv, and review-record.md to {args.out}")

    if args.fail_on != "none":
        limit = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER[f.severity] <= limit for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
