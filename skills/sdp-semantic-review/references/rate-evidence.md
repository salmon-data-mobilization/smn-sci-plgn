# Audit a proposed denominator

For a nonnegative count or amount per unit of exposure, write down the numerator object, denominator role and units for the research question. Read the source definitions independently. A reservoir surface area and the area actually surveyed can both use hectares. Preserve the distinction even if every value is numeric.

Run `python3 scripts/audit_rate.py TABLE.csv SOURCE.txt CLAIM.json` from the plugin root (Python 3.11+). Use the exact UTF-8 CSV view at the grain of the proposed calculation. When you extract a passage from another format, keep the original source identifier and extraction locator beside that text. This local read-only check emits the input hashes and counts of eligible records. A zero numerator remains usable. Missing, nonfinite and nonpositive denominator values are excluded. The row categories use the first applicable reason, with numerator errors counted before denominator errors.

The claim below is a fictional input. Replace the digest with the SHA-256 of the actual evidence bytes. Each supplied passage must appear verbatim in that evidence file.

```json
{
  "question": "How many fish were observed per square metre actually surveyed?",
  "required": {
    "numerator": {"role": "observed-fish-count", "unit": "fish"},
    "denominator": {"role": "surveyed-footprint", "unit": "m2"}
  },
  "evidence_sha256": "<SHA-256>",
  "missing_tokens": ["NA"],
  "numerator": {"column": "count", "role": "observed-fish-count", "unit": "fish", "passage": "count is fish observed"},
  "denominator": {"column": "area", "role": "lake-surface", "unit": "m2", "passage": "area is lake surface in square metres"}
}
```

Use JSON `null` when the source has no supported field for a component. The example withholds every rate because the area roles differ. An eligible row requires matching role and unit strings and a finite nonnegative numerator paired with a finite positive denominator. Record any documented conversion separately before auditing its output. Exit codes are 0 for at least one eligible pair, 1 for none, and 2 for invalid inputs. Check scope, unit conversions, sampling design and the interpretation of each cited passage independently. A shared role label supplied on both sides can still be scientifically wrong.
