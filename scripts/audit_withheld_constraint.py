"""Verify that an entirely withheld constraint stays withheld in three exported representations."""
import argparse
import csv
import json
from pathlib import Path

from rdflib import Graph, Namespace, RDF, URIRef

IADOPT = Namespace("https://w3id.org/iadopt/ont/")


def field_rows(path, table, column):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [r for r in csv.DictReader(stream) if r["table_id"] == table and r["column_name"] == column]


def audit(package, profile, table, column):
    metadata = package / "metadata"
    fields = field_rows(metadata / "column_dictionary.csv", table, column)
    if len(fields) != 1 or not fields[0]["term_iri"] or fields[0]["column_role"] != "measurement":
        raise ValueError("Expected exactly one mapped measurement with a variable IRI")
    field = fields[0]
    variable = URIRef(field["term_iri"])
    graph = Graph().parse(profile, format="turtle")
    if (variable, RDF.type, IADOPT.Variable) not in graph:
        raise ValueError("The package measurement IRI does not identify an I-ADOPT variable in this profile")
    rows = field_rows(metadata / "semantic/measurement-decompositions.csv", table, column)
    constraints = [r for r in rows if r["component_role"] == "constraint"]
    findings = []
    if field["constraint_iri"]:
        findings.append("The native dictionary asserts a constraint IRI")
    if not constraints:
        findings.append("The native decomposition has no explicit constraint gap")
    for item in constraints:
        if item["measurement_concept_iri"] != str(variable) or item["component_status"] != "gap" or item["component_iri"]:
            findings.append("A native constraint component differs from the expected gap on this variable")
    objects = sorted(str(value) for value in graph.objects(variable, IADOPT.hasConstraint))
    if objects:
        findings.append("The RDF variable asserts an I-ADOPT constraint")
    return {"table": table, "column": column, "variable": str(variable), "asserted_rdf_constraints": objects, "findings": findings}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sdp", type=Path)
    p.add_argument("turtle", type=Path)
    p.add_argument("table")
    p.add_argument("column")
    a = p.parse_args()
    try:
        result = audit(a.sdp, a.turtle, a.table, a.column)
    except (KeyError, OSError, ValueError, SyntaxError, csv.Error) as error:
        p.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2))
    return int(bool(result["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())
