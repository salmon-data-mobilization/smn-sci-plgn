"""Audit a proposed nonnegative rate against source roles, units and paired CSV records."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path


def required_text(item, key):
    value = item[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty text for {key}")
    return value


def numeric(value, missing):
    if value in missing:
        return None
    try:
        number = Decimal(value)
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def audit(csv_path, evidence_path, claim):
    """The reviewer supplies scientific roles independently for the question and the source."""
    evidence_bytes = evidence_path.read_bytes()
    digest = hashlib.sha256(evidence_bytes).hexdigest()
    if digest != required_text(claim, "evidence_sha256"):
        raise ValueError("Evidence bytes differ from the declared digest")
    evidence = evidence_bytes.decode("utf-8-sig")
    with csv_path.open("rb") as stream:
        table_digest = hashlib.file_digest(stream, "sha256").hexdigest()
    missing = claim.get("missing_tokens", [])
    if not isinstance(missing, list) or any(not isinstance(x, str) for x in missing):
        raise ValueError("missing_tokens must be a list of literal strings")
    missing = {"", *missing}
    issues = []
    columns = []
    for name in ("numerator", "denominator"):
        spec = claim[name]
        requirement = claim["required"][name]
        for field in ("role", "unit"):
            required_text(requirement, field)
        if spec is None:
            issues.append(f"{name}: no supported source field")
            columns.append(None)
            continue
        columns.append(required_text(spec, "column"))
        if required_text(spec, "passage") not in evidence:
            raise ValueError(f"{name}: quoted source passage unavailable")
        for field in ("role", "unit"):
            if required_text(spec, field) != requirement[field]:
                issues.append(f"{name}: source {field} differs from required {field}")
    counts = Counter(rows=0, zero_numerators=0, eligible_rows=0,
                     withheld_by_mapping=0, invalid_numerator=0, invalid_denominator=0)
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        positions = []
        for column in columns:
            if column is not None and header.count(column) != 1:
                raise ValueError(f"Expected one CSV header named {column!r}")
            positions.append(header.index(column) if column is not None else None)
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"Malformed CSV record at line {reader.line_num}")
            counts["rows"] += 1
            num, den = (numeric(row[pos], missing) if pos is not None else None for pos in positions)
            if num == 0:
                counts["zero_numerators"] += 1
            if issues:
                counts["withheld_by_mapping"] += 1
            elif num is None or num < 0:
                counts["invalid_numerator"] += 1
            elif den is None or den <= 0:
                counts["invalid_denominator"] += 1
            else:
                counts["eligible_rows"] += 1
    return {"question": required_text(claim, "question"), "required": claim["required"],
            "numerator": claim["numerator"], "denominator": claim["denominator"],
            "csv_sha256": table_digest, "evidence_sha256": digest, "missing_tokens": sorted(missing),
            "mapping_objections": issues, "row_counts": dict(counts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("source_text", type=Path)
    parser.add_argument("claim", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.csv, args.source_text, json.loads(args.claim.read_text(encoding="utf-8")))
    except (KeyError, TypeError, ValueError, OSError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["row_counts"]["eligible_rows"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
