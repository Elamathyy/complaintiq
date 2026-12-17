"""Build a stable bottom-k sample of distinct narratives from every mirror shard."""

from pathlib import Path
from collections import Counter
import hashlib
import os
import time
import urllib.request
import pandas as pd
import pyarrow.parquet as pq

ROOT = "https://huggingface.co/datasets/Mouwiya/cfpb-consumer-complaints/resolve/main/data/"
SHARDS = range(67)
# Parquet footers for these exact files put every row on or before 2022-04-19.
HISTORICAL = {'complaints-00055.parquet': 'a222e0384685d3902c22fa6a64ee4a98d1e311d92597dabaee70b64f785bcb4e', 'complaints-00057.parquet': '8917b1994b383a44b8f0fe1d44f65ffdb182caef553b1a4d962d81b5367231c2', 'complaints-00058.parquet': '5983fac2a43b0b0e922fd1ff0b3b722997ea9756d14f942fabd6830ddcf50bd9', 'complaints-00062.parquet': 'e6c49dc9f9f4a249b9025984cf9188a5335d0d8e06b3f3abac0264cff3d773da'}
COLUMNS = [
    "complaint_id",
    "date_received",
    "product",
    "issue",
    "company",
    "state",
    "timely_response",
    "consumer_complaint_narrative",
]
START, END = "2024-01", "2025-12"


def validate(d, start=START, end=END, minimum=100):
    months = pd.period_range(start, end, freq="M").astype(str)
    counts = d.date_received.str[:7].value_counts().reindex(months, fill_value=0)
    if (counts < minimum).any():
        raise ValueError(f"Insufficient coverage: {counts[counts < minimum].to_dict()}")
    if d.complaint_id.duplicated().any() or d.narrative.duplicated().any():
        raise ValueError("Duplicate complaint or narrative")
    return counts


def build():
    Path("data").mkdir(exist_ok=True)
    manifest = Path("checksums.txt")
    expected = (
        dict(line.split() for line in manifest.read_text().splitlines())
        if manifest.exists()
        else {}
    )
    hashes = {}
    pool = pd.DataFrame()
    source = Counter()
    credit = Counter()
    for n in SHARDS:
        name = f"complaints-{n:05}.parquet"
        if START > "2022-04" and name in HISTORICAL and expected.get(name) == HISTORICAL[name]:
            hashes[name] = expected[name]
            continue
        f = Path("data") / ("part.parquet" if n == 0 else f"part{n:05}.parquet")
        if os.getenv("WAIT_FOR_SHARDS"):
            for _ in range(600):
                if f.exists():
                    break
                time.sleep(2)
        if not f.exists():
            urllib.request.urlretrieve(ROOT + name, f)
        hashes[name] = hashlib.sha256(f.read_bytes()).hexdigest()
        if name in expected and expected[name] != hashes[name]:
            raise ValueError("Checksum mismatch " + name)
        for batch in pq.ParquetFile(f).iter_batches(batch_size=25000, columns=COLUMNS):
            x = (
                batch.to_pandas()
                .dropna(
                    subset=["consumer_complaint_narrative", "product", "complaint_id"]
                )
                .copy()
            )
            if x.empty:
                continue
            x.columns = [
                "complaint_id",
                "date_received",
                "product",
                "issue",
                "company",
                "state",
                "timely",
                "narrative",
            ]
            x.date_received = x.date_received.astype(str).str[:10]
            x = x[x.date_received.str[:7].between(START, END)].copy()
            if x.empty:
                continue
            x.narrative = x.narrative.map(lambda t: " ".join(t.split()))
            x = x[x.narrative.str.len() >= 20].copy()
            source.update(x.date_received.str[:7])
            credit.update(x.loc[x['product'].str.startswith('Credit reporting'), 'date_received'].str[:7])
            x["priority"] = x.narrative.map(
                lambda t: hashlib.blake2b(
                    t.encode(), digest_size=16, person=b"complaintiq42"
                ).hexdigest()
            )
            if len(pool) == 100000:
                x = x[x.priority < pool.priority.iloc[-1]]
            if x.empty:
                continue
            pool = (
                pd.concat([pool, x], ignore_index=True)
                .drop_duplicates("priority")
                .drop_duplicates("complaint_id")
                .sort_values("priority")
                .head(100000)
            )
        print(n, len(pool), len(source), flush=True)
    d = (
        pool[pool.groupby("product").product.transform("size") >= 500]
        .drop(columns="priority")
        .sort_values(["date_received", "complaint_id"])
    )
    counts = validate(d)
    pd.DataFrame(
        {"eligible_before_dedup": pd.Series(source), "sample": counts, "mirror_credit_eligible": pd.Series(credit), "sample_credit": d.loc[d["product"].str.startswith("Credit reporting"),"date_received"].str[:7].value_counts()}
    ).sort_index().to_csv("coverage.csv", index_label="month")
    manifest.write_text("".join(f"{k} {v}\n" for k, v in hashes.items()))
    d.to_csv("data/rebuilt.csv", index=False)
    Path("data/rebuilt.csv").replace("data/clean.csv")
    print(counts, d["product"].value_counts(), flush=True)


if __name__ == "__main__":
    build()
