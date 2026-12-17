"""Generate local-only, blind review sheets. Explicit --groq sends the selected texts."""

from pathlib import Path
import csv
import sys
from src.llm import summarize


def build(external=False):
    root = Path("data")
    source = root / "previous" / "clean.csv"
    if not source.exists():
        source = root / "source.csv"
    with open("evaluation.csv", encoding="utf-8-sig") as f:
        ids = [row["complaint_id"] for row in csv.DictReader(f)]
    with source.open(encoding="utf8") as f:
        cases = {
            (row.get("complaint_id") or row.get("Complaint ID")): " ".join(
                (
                    row.get("narrative") or row.get("Consumer complaint narrative")
                ).split()
            )
            for row in csv.DictReader(f)
            if (row.get("complaint_id") or row.get("Complaint ID")) in ids
        }
    if len(cases) != 25:
        raise ValueError("Original 25 cases required for matched audit")
    with (root / ("groq_review.csv" if external else "local_review.csv")).open(
        "w", encoding="utf8", newline=""
    ) as f:
        w = csv.writer(f)
        w.writerow(
            ["id", "source", "summary", "supported", "omission", "invented", "notes"]
        )
        for key in ids:
            text = cases[key]
            w.writerow(
                [key, text, summarize(text, external)["summary"], "", "", "", ""]
            )


if __name__ == "__main__":
    build("--groq" in sys.argv)
