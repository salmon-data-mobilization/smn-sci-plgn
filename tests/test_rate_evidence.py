import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

AUDIT = Path(__file__).resolve().parents[1] / "scripts/audit_rate.py"


class RateEvidenceTests(unittest.TestCase):
    def run_case(self, denominator_role="sampled", *, unit="m2", absent=False, change_evidence=False):
        with tempfile.TemporaryDirectory() as working:
            base = Path(working)
            table, text, claim = [base / n for n in ("table.csv", "methods.txt", "claim.json")]
            table.write_text("n,a\n0,2\n4,1\n2,0\n5,NA\nNaN,3\n2,Infinity\n", encoding="utf-8")
            text.write_text("n counts fish; a represents documented area", encoding="utf-8")
            digest = hashlib.sha256(text.read_bytes()).hexdigest()
            spec = {"question": "Fish per sampled square metre",
                    "evidence_sha256": digest, "missing_tokens": ["NA"],
                    "required": {"numerator": {"role": "count", "unit": "fish"},
                                 "denominator": {"role": "sampled", "unit": "m2"}},
                    "numerator": {"column": "n", "role": "count", "unit": "fish", "passage": "n counts fish"},
                    "denominator": None if absent else {"column": "a", "role": denominator_role, "unit": unit, "passage": "documented area"}}
            if change_evidence:
                text.write_text("new edition", encoding="utf-8")
            claim.write_text(json.dumps(spec), encoding="utf-8")
            return subprocess.run([sys.executable, str(AUDIT), str(table), str(text), str(claim)], text=True, capture_output=True)

    def test_supported_positive_and_zero_with_invalid_controls(self):
        result = self.run_case()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["row_counts"], {
            "rows": 6, "eligible_rows": 2, "zero_numerators": 1,
            "withheld_by_mapping": 0, "invalid_denominator": 3, "invalid_numerator": 1})

    def test_wrong_role_unit_and_absent_denominator_all_withhold(self):
        for args in [{"denominator_role": "lake"}, {"unit": "ha"}, {"absent": True}]:
            with self.subTest(args=args):
                result = self.run_case(**args)
                self.assertEqual(result.returncode, 1)
                data = json.loads(result.stdout)
                self.assertTrue(data["mapping_objections"])
                self.assertEqual(data["row_counts"]["withheld_by_mapping"], 6)

    def test_changed_source_is_an_input_error(self):
        self.assertEqual(self.run_case(change_evidence=True).returncode, 2)
