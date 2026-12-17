from pathlib import Path
import pandas as pd
import sys

COLS = dict(
    zip(
        [
            "Complaint ID",
            "Date received",
            "Product",
            "Issue",
            "Company",
            "State",
            "Timely response?",
            "Consumer complaint narrative",
        ],
        "complaint_id date_received product issue company state timely narrative".split(),
    )
)


def clean(path, minimum=500):
    chunks = []
    for x in pd.read_csv(path, usecols=list(COLS), chunksize=50000, dtype=str):
        x = x.rename(columns=COLS)
        x.date_received = pd.to_datetime(
            x.date_received, format="mixed", errors="coerce"
        )
        x = x.dropna(subset=["complaint_id", "product", "narrative"])
        x.narrative = x.narrative.str.replace(r"\s+", " ", regex=True).str.strip()
        x = x[(x.date_received >= "2024-01-01") & (x.narrative.str.len() >= 20)]
        chunks.append(x.sample(min(len(x), 100000), random_state=42))
    d = pd.concat(chunks).drop_duplicates("complaint_id").drop_duplicates("narrative")
    d = d.sample(min(len(d), 100000), random_state=42)
    print(d["product"].value_counts(), flush=True)
    d = d[d.groupby("product").product.transform("size") >= minimum]
    if d["product"].nunique() < 2:
        raise ValueError("Too few eligible classes for training")
    return d.sort_values("date_received")


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    d = clean(
        sys.argv[1] if len(sys.argv) > 1 else "data/sample.csv",
        int(sys.argv[2]) if len(sys.argv) > 2 else 500,
    )
    print(len(d), d.date_received.min(), d.date_received.max())
    d.to_csv("data/clean.csv", index=False)
