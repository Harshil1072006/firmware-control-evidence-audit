import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from main import audit

ROOT = Path(__file__).resolve().parent
DEMO = json.loads((ROOT / "examples" / "extended.json").read_text(encoding="utf-8"))


class ExtendedTests(unittest.TestCase):
    def test_extended_cli_is_deterministic(self):
        args = [sys.executable, "main.py", "examples/extended.json"]
        first = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=True)
        second = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(json.loads(first.stdout), audit(DEMO))

    def by_name(self):
        return {row["control"]: row for row in audit(DEMO)["controls"]}

    def test_quorum_from_unique_issuers(self):
        self.assertEqual(self.by_name()["verified_boot"]["status"], "pass")
        self.assertEqual(self.by_name()["rollback_guard"]["independent_issuers"], 1)
        self.assertEqual(self.by_name()["rollback_guard"]["status"], "unknown")

    def test_wrong_subject_and_claimed_signature_not_admissible(self):
        row = self.by_name()["verified_boot"]
        self.assertEqual(row["excluded"], [{"id": "vb-z", "reasons": ["subject_mismatch", "verification_not_reported_as_verified"]}])

    def test_conflicting_admissible_controls_stay_unknown(self):
        row = self.by_name()["updates_signed"]
        self.assertEqual((row["status"], row["reason"]), ("unknown", "conflict"))

    def test_quorum_supports_mismatch(self):
        row = self.by_name()["debug_disabled"]
        self.assertEqual((row["status"], row["reason"]), ("mismatch", "quorum_met"))

