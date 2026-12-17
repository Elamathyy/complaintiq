import numpy as np
import pandas as pd
from functools import lru_cache


@lru_cache
def load():
    from src.embed import encoder

    return (
        encoder(),
        np.load("data/vectors.npy", mmap_mode="r"),
        pd.read_csv("data/indexed.csv"),
    )


def similar(text, k=3):
    model, vectors, df = load()
    scores = vectors @ model.encode(text[:600], normalize_embeddings=True)
    return [
        dict(
            id=int(df.iloc[i].complaint_id),
            score=float(scores[i]),
            product=df.iloc[i]["product"],
            text=df.iloc[i].narrative[:300],
        )
        for i in np.argsort(-scores)[:k]
    ]
