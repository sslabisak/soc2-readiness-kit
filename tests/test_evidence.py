"""Tests for the evidence manifest and the scorecard."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import collect_evidence as ce  # noqa: E402
import control_status as cs  # noqa: E402


class Workspace:
    """A temporary drop folder, control list, and manifest."""

    def __init__(self, tmp):
        self.root = Path(tmp)
        self.drop = self.root / "drop"
        self.drop.mkdir()
        self.controls = self.root / "controls.csv"
        self.controls.write_text("control_id\nAC-03\nOP-03\n")
        self.manifest = self.root / "manifest.csv"

    def collect(self):
        return ce.main(["collect", "--drop", str(self.drop), "--period", "2026-Q3", "--controls", str(self.controls),
                        "--manifest", str(self.manifest), "--now", "2026-10-19T17:00:00Z"])

    def verify(self):
        return ce.main(["verify", "--manifest", str(self.manifest)])

    def rows(self):
        with self.manifest.open() as handle:
            return list(csv.DictReader(handle))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)
        self.good = self.ws.drop / "AC-03__access-review-record__2026-10-05.md"
        self.good.write_text("review")

    def tearDown(self):
        self.tmp.cleanup()

    def test_well_named_file_is_logged_with_its_hash(self):
        self.assertEqual(self.ws.collect(), 0)
        row = self.ws.rows()[0]
        self.assertEqual((row["control_id"], row["evidence_date"]), ("AC-03", "2026-10-05"))
        self.assertEqual(row["sha256"], ce.sha256(self.good))

    def test_badly_named_or_unknown_files_are_rejected(self):
        (self.ws.drop / "screenshot.png").write_text("x")
        (self.ws.drop / "ZZ-99__mystery__2026-10-05.md").write_text("x")
        (self.ws.drop / "OP-03__restore-test__2026-13-45.md").write_text("x")
        self.assertEqual(self.ws.collect(), 1)
        self.assertEqual(len(self.ws.rows()), 1)

    def test_collecting_twice_adds_nothing(self):
        self.ws.collect()
        self.ws.collect()
        self.assertEqual(len(self.ws.rows()), 1)

    def test_verify_catches_a_changed_or_missing_file(self):
        self.ws.collect()
        self.assertEqual(self.ws.verify(), 0)
        self.good.write_text("edited after the fact")
        self.assertEqual(self.ws.verify(), 1)
        self.good.unlink()
        self.assertEqual(self.ws.verify(), 1)


class ScorecardTests(unittest.TestCase):
    CONTROLS = [
        {"control_id": "AC-03", "status": "Operating", "evidence_due": "Every quarter", "soc2_criteria": "CC6.2; CC6.3"},
        {"control_id": "GV-01", "status": "Operating", "evidence_due": "Q3", "soc2_criteria": "CC5.3"},
        {"control_id": "OP-04", "status": "Operating", "evidence_due": "Q4", "soc2_criteria": "CC9.1"},
        {"control_id": "AC-05", "status": "In progress", "evidence_due": "Every quarter", "soc2_criteria": "CC6.1"},
    ]
    CONTROLS = [{"domain": "", "owner": "", "frequency": "", "evidence": "", **c} for c in CONTROLS]
    CRITERIA = [{"criterion": c, "in_scope": "yes"} for c in ["CC5.3", "CC6.1", "CC6.2", "CC6.3", "CC9.1", "CC7.1"]]

    def test_evidence_is_expected_only_from_operating_controls_that_are_due(self):
        expected = [c["control_id"] for c in self.CONTROLS if cs.evidence_expected(c, "2026-Q3")]
        self.assertEqual(expected, ["AC-03", "GV-01"])

    def test_scorecard_reports_missing_evidence_and_unmapped_criteria(self):
        manifest = [{"control_id": "AC-03", "period": "2026-Q3"}, {"control_id": "GV-01", "period": "2026-Q2"}]
        result = cs.build(self.CONTROLS, self.CRITERIA, manifest, "2026-Q3")
        self.assertEqual([r["control_id"] for r in result["missing"]], ["GV-01"])
        self.assertEqual(result["unmapped"], ["CC7.1"])

    def test_sample_matrix_covers_every_criterion_in_scope(self):
        result = cs.build(cs.read_csv(ROOT / "controls" / "control-matrix.csv"),
                          cs.read_csv(ROOT / "controls" / "criteria-in-scope.csv"), [], "2026-Q3")
        self.assertEqual(result["unmapped"], [])
        self.assertEqual(result["out_of_scope_refs"], [])


if __name__ == "__main__":
    unittest.main()
