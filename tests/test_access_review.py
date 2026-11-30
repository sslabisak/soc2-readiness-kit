"""Tests for the access review rules. Run with: python3 -m unittest discover tests"""
import csv
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import access_review as ar  # noqa: E402
import followup  # noqa: E402

AS_OF = date(2026, 10, 5)


def write_csv(path, header, rows):
    with open(path, "w", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(header)
        out.writerows(rows)


def snapshot(folder, accounts):
    """A one-system snapshot with three people: active, departed, and in Sales."""
    write_csv(folder / "hr_roster.csv",
              ["employee_id", "name", "email", "department", "title", "employment_type", "start_date", "end_date"],
              [["E1", "Ada Active", "ada@x.example", "Engineering", "Engineer", "employee", "2024-01-01", ""],
               ["E2", "Lee Left", "lee@x.example", "Engineering", "Engineer", "employee", "2024-01-01", "2026-09-01"],
               ["E3", "Sam Sales", "sam@x.example", "Sales", "Account Executive", "employee", "2024-01-01", ""]])
    write_csv(folder / "role_matrix.csv", ["system", "role", "allowed_departments"],
              [["App", "admin", "Engineering"]])
    write_csv(folder / "app.csv",
              ["user", "email", "state", "role", "mfa", "last_seen", "kind", "owner"], accounts)
    (folder / "systems.json").write_text(json.dumps({
        "dormant_days": 90, "roster": "hr_roster.csv", "role_matrix": "role_matrix.csv",
        "systems": [{"name": "App", "file": "app.csv", "active_values": ["active"], "privileged_roles": ["admin"],
                     "columns": {"account": "user", "email": "email", "status": "state", "role": "role",
                                 "mfa": "mfa", "last_activity": "last_seen", "type": "kind", "owner": "owner"}}]}))


def rules_for(accounts):
    with tempfile.TemporaryDirectory() as tmp:
        snapshot(Path(tmp), accounts)
        return [(f.account, f.rule) for f in ar.run_review(Path(tmp), AS_OF)["findings"]]


class RuleTests(unittest.TestCase):
    def test_clean_account_has_no_exception(self):
        self.assertEqual(rules_for([["ada", "ada@x.example", "active", "admin", "true", "2026-10-01", "human", ""]]), [])

    def test_departed_person_with_active_account(self):
        found = rules_for([["lee", "lee@x.example", "active", "admin", "false", "2026-01-01", "human", ""]])
        # removal is the answer, so the other rules stay quiet for this account
        self.assertEqual(found, [("lee", "TERMINATED_ACTIVE")])

    def test_deactivated_account_is_not_reviewed(self):
        self.assertEqual(rules_for([["lee", "lee@x.example", "disabled", "user", "true", "2026-08-30", "human", ""]]), [])

    def test_account_with_no_roster_match(self):
        self.assertEqual(rules_for([["ghost", "ghost@other.example", "active", "user", "true", "2026-10-01", "human", ""]]),
                         [("ghost", "NO_ROSTER_MATCH")])

    def test_missing_mfa_is_high_for_admins_and_medium_for_others(self):
        found = rules_for([["ada", "ada@x.example", "active", "admin", "false", "2026-10-01", "human", ""],
                           ["sam", "sam@x.example", "active", "user", "no", "2026-10-01", "human", ""]])
        self.assertEqual(sorted(found), [("ada", "ADMIN_NO_MFA"), ("sam", "NO_MFA")])

    def test_privilege_outside_the_role_matrix(self):
        self.assertEqual(rules_for([["sam", "sam@x.example", "active", "admin", "true", "2026-10-01", "human", ""]]),
                         [("sam", "PRIVILEGE_OUTSIDE_ROLE")])

    def test_dormant_account(self):
        self.assertEqual(rules_for([["ada", "ada@x.example", "active", "user", "true", "2026-07-06", "human", ""]]),
                         [("ada", "DORMANT")])
        # exactly 90 days back is still inside the window
        self.assertEqual(rules_for([["ada", "ada@x.example", "active", "user", "true", "2026-07-07", "human", ""]]), [])

    def test_service_account_owner(self):
        found = rules_for([["svc-a", "", "active", "user", "", "2026-10-01", "service", ""],
                           ["svc-b", "", "active", "user", "", "2026-10-01", "service", "lee@x.example"],
                           ["svc-c", "", "active", "user", "", "2026-10-01", "service", "ada@x.example"]])
        self.assertEqual(sorted(found), [("svc-a", "SERVICE_ACCOUNT_OWNER"), ("svc-b", "SERVICE_ACCOUNT_OWNER")])

    def test_findings_are_sorted_most_severe_first(self):
        found = rules_for([["ada", "ada@x.example", "active", "user", "true", "2026-01-01", "human", ""],
                           ["lee", "lee@x.example", "active", "user", "true", "2026-10-01", "human", ""]])
        self.assertEqual([rule for _, rule in found], ["TERMINATED_ACTIVE", "DORMANT"])


class SampleDataTests(unittest.TestCase):
    def test_october_5_snapshot(self):
        result = ar.run_review(ROOT / "sample-data" / "2026-10-05", AS_OF)
        self.assertEqual(len(result["accounts"]), 64)
        severities = [f.severity for f in result["findings"]]
        self.assertEqual((severities.count("High"), severities.count("Medium"), severities.count("Low")), (5, 5, 2))

    def test_october_19_snapshot_leaves_one_exception(self):
        result = ar.run_review(ROOT / "sample-data" / "2026-10-19", date(2026, 10, 19))
        self.assertEqual([f.key for f in result["findings"]],
                         [("SERVICE_ACCOUNT_OWNER", "Cloud platform", "svc-metrics")])


class FollowupTests(unittest.TestCase):
    def test_status(self):
        today, past, future = date(2026, 10, 19), date(2026, 10, 16), date(2026, 10, 30)
        self.assertEqual(followup.status_for("Remove", False, past, today), "Closed")
        self.assertEqual(followup.status_for("Remove", True, past, today), "Overdue")
        self.assertEqual(followup.status_for("Change", True, future, today), "Open")
        self.assertEqual(followup.status_for("Keep", True, None, today), "Accepted")


if __name__ == "__main__":
    unittest.main()
