"""Compare sample IDs against the CFPB public CSV, using date received."""
import hashlib
from pathlib import Path
import urllib.request
import pandas as pd

URL = "https://files.consumerfinance.gov/ccdb/complaints.csv.zip"
PRODUCT = "Credit reporting or other personal consumer reports"


def verify():
    path = Path("data/official.zip")
    if not path.exists():
        urllib.request.urlretrieve(URL, path)
    with path.open("rb") as f:
        print("Official ZIP SHA256", hashlib.file_digest(f, "sha256").hexdigest())
    sample = pd.read_csv("data/clean.csv", usecols=["complaint_id", "date_received", "product"])
    sample = sample[sample["product"] == PRODUCT].set_index("complaint_id")
    month = sample.date_received.str[:7]
    table = pd.read_csv("coverage.csv", index_col="month")
    assert month.value_counts().sort_index().equals(table.sample_credit)
    table["official_credit_all"] = 0
    matches = set()
    for chunk in pd.read_csv(path, usecols=["Date received", "Product", "Complaint ID"], chunksize=200000):
        x = chunk[chunk.Product == PRODUCT].set_index("Complaint ID")["Date received"]
        counts = x.str[:7].value_counts()
        table["official_credit_all"] += counts.reindex(table.index, fill_value=0)
        both = x.index.intersection(sample.index)
        matches.update(both[x.loc[both].eq(sample.loc[both, "date_received"])])
    table["matched_id_date_product"] = month[month.index.isin(matches)].value_counts().reindex(table.index, fill_value=0)
    out = table[["official_credit_all", "mirror_credit_eligible", "sample_credit", "matched_id_date_product"]]
    out.to_csv("credit_audit.csv")
    print(out.to_string())


if __name__ == "__main__":
    verify()
