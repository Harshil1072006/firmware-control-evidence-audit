import json
from pathlib import Path
import subprocess
import sys
import unittest

from main import audit

ROOT = Path(__file__).resolve().parent
DEMO = json.loads((ROOT / "examples" / "demo.json").read_text(encoding="utf-8"))


class AuditTests(unittest.TestCase):
    def test_cli_run(self):
        args = [sys.executable, "main.py", "examples/demo.json"]
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), audit(DEMO))
        self.assertEqual(result.stderr, "")

    def by_name(self):
        return {r["control"]: r for r in audit(DEMO)["controls"]}

    def test_pass(self):
        self.assertEqual(self.by_name()["verified_boot"]["status"], "pass")

    def test_mismatch_with_evidence(self):
        result = self.by_name()["debug_disabled"]
        self.assertEqual((result["status"], result["evidence"]), ("mismatch", ["mock-2"]))

    def test_missing_is_unknown(self):
        self.assertEqual(self.by_name()["rollback_guard"]["reason"], "no_evidence")

    def test_conflict_is_unknown(self):
        self.assertEqual(self.by_name()["updates_signed"]["reason"], "conflicting_evidence")


if __name__ == "__main__":
    unittest.main()
