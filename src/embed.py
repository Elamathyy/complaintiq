import pandas as pd
import numpy as np
import os
from pathlib import Path
from functools import lru_cache


@lru_cache
def encoder():
    os.environ.setdefault("HF_HOME", str(Path("models/cache").resolve()))
    import transformers.utils.import_utils as imports

    # Only the text encoder is needed, including on systems with unrelated vision packages.
    imports._torchvision_available = False
    import torch

    torch.set_num_threads(3)
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        "models/minilm"
        if Path("models/minilm/model.safetensors").exists()
        else "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu",
    )


def build():
    d = pd.read_csv("data/clean.csv")
    d = d.sample(min(len(d), int(os.getenv("INDEX_SIZE", "20000"))), random_state=42)
    vec = encoder().encode(
        d.narrative.str[:600].tolist(),
        normalize_embeddings=True,
        batch_size=24,
        show_progress_bar=False,
    )
    d.to_csv("data/indexed.csv", index=False)
    np.save("data/vectors.npy", vec)
    print(vec.shape)


if __name__ == "__main__":
    build()
