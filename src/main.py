from functools import lru_cache
from pathlib import Path
import json
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ConfigDict
from src.llm import summarize

app = FastAPI(title="ComplaintIQ", version="1.0")


class Complaint(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(min_length=20, max_length=5000)


@lru_cache
def classifier():
    return joblib.load("models/classifier.joblib")


@app.get("/")
def home():
    return FileResponse("dashboard/index.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "classifier": Path("models/classifier.joblib").exists(),
        "semantic_search": Path("data/vectors.npy").exists(),
        "lexical_search": Path("artifacts/cases.npz").exists(),
    }


@app.get("/analytics")
def analytics():
    return FileResponse("analytics.json")


@app.get("/metrics")
def metrics():
    return json.loads(Path("results.json").read_text())


@app.post("/predict")
def predict(c: Complaint):
    try:
        model = classifier()
    except FileNotFoundError:
        raise HTTPException(503, "Train the classifier first")
    scores = model.predict_proba([c.text])[0]
    top = scores.argsort()[::-1][:3]
    return dict(
        product=model.classes_[top[0]],
        confidence=float(scores[top[0]]),
        needs_review=bool(scores[top[0]] < 0.6),
        ranking=[{"label": model.classes_[i], "score": float(scores[i])} for i in top],
    )


@app.post("/similar")
def find(c: Complaint, lexical: bool = False):
    if lexical or not Path("data/vectors.npy").exists():
        if not Path("artifacts/cases.npz").exists():
            raise HTTPException(503, "Search index unavailable")
        from src.portable import search

        return search(c.text, classifier()[0])
    from src.search import similar

    return similar(c.text)


@app.post("/summarize")
def summary(c: Complaint, external: bool = False):
    try:
        return summarize(c.text, external)
    except RuntimeError:
        raise HTTPException(503, "Optional Groq provider is not configured")
    except Exception:
        raise HTTPException(502, "Summary provider unavailable")
