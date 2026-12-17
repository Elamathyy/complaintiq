"""Compare nearest neighbours across a date boundary using product/issue proxies."""

from pathlib import Path
import json
import pandas as pd
import numpy as np
import joblib
from src.portable import save
from src.embed import encoder


def measure(scores, base, query):
    top = np.argsort(-scores, axis=1)[:, :3]
    result = {}
    for field in ["product", "issue"]:
        hits = base[field].to_numpy()[top] == query[field].to_numpy()[:, None]
        result[field] = dict(
            top1=float(hits[:, 0].mean()),
            hit3=float(hits.any(axis=1).mean()),
            precision3=float(hits.mean()),
        )
    return result


def build():
    d = pd.read_csv("data/clean.csv").sort_values("date_received")
    cutoff = d.iloc[int(0.8 * len(d))].date_received
    base = d[d.date_received < cutoff].sample(1000, random_state=42)
    query = d[d.date_received >= cutoff].sample(150, random_state=43)
    texts = pd.concat([base, query]).narrative.str[:600].tolist()
    model = encoder()
    vec = model.encode(texts, batch_size=24, normalize_embeddings=True)
    n = len(base)
    x = joblib.load("models/classifier.joblib")[0].transform(texts)
    save(x[:n], base)
    report = {
        "cutoff": cutoff,
        "indexed": n,
        "queries": len(query),
        "MiniLM": measure(vec[n:] @ vec[:n].T, base, query),
        "TF-IDF": measure((x[n:] @ x[:n].T).toarray(), base, query),
    }
    Path("retrieval.json").write_text(json.dumps(report, indent=2))
    print(report)
    base.to_csv("data/indexed.csv", index=False)
    np.save("data/vectors.npy", vec[:n])


if __name__ == "__main__":
    build()
