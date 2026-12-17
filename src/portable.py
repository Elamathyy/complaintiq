"""Compact lexical search for hosts without a transformer runtime."""

from functools import lru_cache
from pathlib import Path
import json
from scipy.sparse import load_npz, save_npz
import numpy as np


@lru_cache
def index():
    return load_npz("artifacts/cases.npz"), json.loads(
        Path("artifacts/cases.json").read_text()
    )


def search(text, vectorizer):
    matrix, cases = index()
    scores = (matrix @ vectorizer.transform([text[:600]]).T).toarray().ravel()
    return [
        dict(**cases[i], score=float(scores[i]))
        for i in np.argsort(-scores)[:3]
        if scores[i] > 0
    ]


def save(matrix, base):
    save_npz("artifacts/cases.npz", matrix)
    base[["complaint_id", "product", "issue"]].rename(
        columns={"complaint_id": "id", "issue": "text"}
    ).to_json("artifacts/cases.json", orient="records")
