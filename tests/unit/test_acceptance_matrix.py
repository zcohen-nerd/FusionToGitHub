"""The consolidated acceptance matrix (tests/acceptance): valid, rendered, and referenced IDs exist."""

import os
import re
import sys
import unittest

import _paths  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import acceptance  # noqa: E402

sys.path.remove(os.path.join(ROOT, "scripts"))


class AcceptanceMatrixTests(unittest.TestCase):
    def setUp(self):
        self.criteria = acceptance.read_csv(acceptance.CRITERIA)
        self.steps = acceptance.read_csv(acceptance.STEPS)
        self.ids = {row["id"] for row in self.criteria}

    def test_the_matrix_is_valid_and_its_renders_are_current(self):
        self.assertEqual(acceptance.problems(self.criteria, self.steps), [])
        self.assertEqual(acceptance.main(["check"]), 0)
        self.assertGreaterEqual(len(self.criteria), 100)

    def test_every_workflow_from_the_brief_has_criteria(self):
        covered = {row["workflow"] for row in self.criteria}
        self.assertEqual(covered, set(acceptance.WORKFLOWS))

    def test_nothing_simulated_is_recorded_as_passed_without_evidence(self):
        recorded = [row for row in self.criteria if row["status"] != "Not Run"]
        self.assertEqual([r["id"] for r in recorded if not r["evidence"]], [])
        for row in self.criteria:
            if row["status"] in ("Pass", "Fail"):
                self.assertTrue(row["evidence"], row["id"])

    def test_live_check_ids_cited_elsewhere_exist(self):
        cited = set()
        for rel in ("docs/RISK_REGISTER.md", "tests/fakes/README.md", "branding/README.md", "docs/RESTORE.md"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                for line in fh:
                    if re.search(r"live|checklist|check [A-Z]\d", line, re.IGNORECASE):
                        cited.update(re.findall(r"\b([ABCDFGHIJKLMNPRUVWX]\d{1,2})\b", line))
        missing = sorted(cited - self.ids)
        self.assertEqual(missing, [], "IDs cited as live checks but not in tests/acceptance/criteria.csv")

    def test_the_defect_register_is_valid(self):
        defects = acceptance.read_csv(acceptance.DEFECTS)
        self.assertEqual(acceptance.defect_problems(defects, self.criteria), [])

    def test_defect_rules(self):
        ok = {key: "" for key in acceptance.DEFECT_FIELDS}
        ok.update(id="DEF-001", title="Summary link opens the wrong folder", reported="2026-11-29",
                  stage="Exploratory", candidate="0.9.1", report="The link went to the root.",
                  severity="Minor", impact="Fix before 1.0", category="Defect", criteria="U8",
                  status="New")
        # The rules are tested on the criteria as written, without the
        # results of a live run: those name defects of the real register.
        criteria = [dict(row, defect="") for row in self.criteria]
        self.assertEqual(acceptance.defect_problems([ok], criteria), [])

        def problems_for(**changes):
            return acceptance.defect_problems([dict(ok, **changes)], criteria)

        self.assertTrue(any("reproduction steps" in p for p in problems_for(status="Confirmed")))
        fixed = problems_for(status="Fixed", steps="1. Push", fix="", regression_test="", fixed_in="")
        for key in ("fix", "regression_test", "fixed_in"):
            self.assertTrue(any(f"needs {key}" in p for p in fixed), key)
        self.assertTrue(any("retest" in p for p in problems_for(
            status="Verified", steps="1.", fix="abc123", regression_test="t", fixed_in="0.9.2")))
        self.assertTrue(any("feature freeze" in p for p in problems_for(
            category="Enhancement", status="Fixed", steps="1.", fix="a", regression_test="t", fixed_in="0.9.2")))
        self.assertTrue(any("reason in notes" in p for p in problems_for(status="Deferred")))
        self.assertTrue(any("unknown criterion" in p for p in problems_for(criteria="U8, Z99")))
        self.assertTrue(any("severity must be" in p for p in problems_for(severity="High")))
        self.assertTrue(any("DEF-nnn" in p for p in problems_for(id="BUG-1")))
        self.assertTrue(any("must be a date" in p for p in problems_for(reported="yesterday")))
        self.assertTrue(any("must be a date" in p for p in problems_for(reported="2026-13-45")))

        failing = [dict(self.criteria[0], status="Fail", evidence="shot.png", defect="DEF-002")]
        self.assertTrue(any("DEF-002 is not in defects.csv" in p
                            for p in acceptance.defect_problems([ok], failing)))

    def test_problems_are_reported(self):
        bad = dict(self.criteria[0], status="Done", id="")
        found = acceptance.problems([bad], self.steps)
        self.assertTrue(any("status must be" in p for p in found))
        self.assertTrue(any("missing or duplicate id" in p for p in found))


if __name__ == "__main__":
    unittest.main()
