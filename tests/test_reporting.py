"""Cross-check exported counts against the same rows served by the dashboard."""
import csv
import json
from collections import Counter
from pathlib import Path

PRODUCT = "Credit reporting or other personal consumer reports"


def read(name):
    with open(name, encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_quarterly_exports():
    rows = json.loads(Path("analytics.json").read_text())
    for name, keys in [("product", ["product"]), ("issue", ["product", "issue"])]:
        table = read(f"quarterly_{name}.csv")
        for year, col in [(2024, "q4_24"), (2025, "q4_25")]:
            expected = Counter()
            for row in rows:
                if f"{year}-10" <= row["month"] <= f"{year}-12":
                    expected[tuple(row[k] or "" for k in keys)] += row["total"]
            actual = Counter({tuple(r[k] for k in keys): int(r[col]) for r in table})
            assert actual == expected
        for r in table:
            assert int(r["change"]) == int(r["q4_25"]) - int(r["q4_24"])


def test_credit_audit():
    counts = Counter()
    for row in json.loads(Path("analytics.json").read_text()):
        if row["product"] == PRODUCT:
            counts[row["month"]] += row["total"]
    audit = read("credit_audit.csv")
    assert len(audit) == len(counts) == 24
    for row in audit:
        n = counts[row["month"]]
        assert int(row["sample_credit"]) == n > 0
        assert int(row["mirror_credit_eligible"]) >= n
        assert 0 < int(row["matched_id_date_product"]) <= min(n, int(row["official_credit_all"]))
