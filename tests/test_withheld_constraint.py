import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit_withheld_constraint.py"


@unittest.skipUnless(importlib.util.find_spec("rdflib"), "requires rdflib")
class WithheldConstraint(unittest.TestCase):
    def check(self, field="", status="gap", iri="", triple="", variable="urn:test:v", include=True):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            metadata = root / "metadata"
            (metadata / "semantic").mkdir(parents=True)
            (metadata / "column_dictionary.csv").write_text(
                f"table_id,column_name,column_role,term_iri,constraint_iri\nt,value,measurement,urn:test:v,{field}\n")
            (metadata / "semantic/measurement-decompositions.csv").write_text(
                "table_id,column_name,measurement_concept_iri,component_role,component_status,component_iri\n"
                + (f"t,value,urn:test:v,constraint,{status},{iri}\n" if include else ""))
            profile = root / "profile.ttl"
            profile.write_text(f"@prefix ia: <https://w3id.org/iadopt/ont/> .\n<{variable}> a ia:Variable .\n"+triple)
            return subprocess.run([sys.executable, str(SCRIPT), str(root), str(profile), "t", "value"], text=True, capture_output=True)

    def test_explicit_gap(self):
        self.assertEqual(self.check().returncode, 0)

    def test_a_single_stale_representation_still_fails(self):
        for changes in ({"field": "urn:test:age"}, {"status": "matched", "iri":"urn:test:age"},
                        {"triple":"<urn:test:v> ia:hasConstraint <urn:test:age> ."}, {"include":False}):
            with self.subTest(changes=changes):
                result = self.check(**changes)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(json.loads(result.stdout)["findings"])

    def test_unrelated_rdf_graph_cannot_satisfy_negative_control(self):
        self.assertEqual(self.check(variable="urn:test:other").returncode, 2)
