from fastapi.testclient import TestClient
from src.main import app
from src.llm import extract

client = TestClient(app)
case = {
    "text": "I noticed an unauthorized credit card purchase. The bank has not refunded me."
}


def test_health():
    assert client.get("/health").json()["classifier"]


def test_invalid():
    for text in ["hi", " " * 50, "x" * 5001]:
        assert client.post("/predict", json={"text": text}).status_code == 422


def test_routing():
    x = client.post("/predict", json=case).json()
    assert 0 <= x["confidence"] <= 1
    assert x["ranking"][0]["label"] == x["product"]
    assert x["needs_review"] == (x["confidence"] < 0.6)


def test_summary():
    assert client.post("/summarize", json=case).json()["summary"] == case["text"]
    assert (
        extract("First. Extra detail. Please refund the payment.")
        == "First. Please refund the payment."
    )


def test_files():
    assert "ComplaintIQ" in client.get("/").text
    assert sum(row["total"] for row in client.get("/analytics").json()) > 0
    m = client.get("/metrics").json()
    assert m["macro_f1"] > m["baseline"]


def test_search():
    result = client.post("/similar", json=case)
    health = client.get("/health").json()
    if health["semantic_search"] or health["lexical_search"]:
        assert len(result.json()) == 3
        assert result.json()[0]["score"] >= result.json()[1]["score"]
    else:
        assert result.status_code == 503

def test_portable_search():
    hits = client.post("/similar?lexical=true", json=case).json()
    assert len(hits)==3 and hits[0]["score"] >= hits[-1]["score"] > 0
    assert set(hits[0])=={"text","id","product","score"}

def test_calendar_consistency():
    import csv
    from collections import Counter
    with open("coverage.csv") as file:
        expected={r["month"]:int(r["sample"]) for r in csv.DictReader(file)}
    counts=Counter()
    for row in client.get("/analytics").json():
        counts[row["month"]]+=row["total"]
    m=client.get("/metrics").json()
    assert sorted(expected) == [f"{y}-{m:02d}" for y in (2024,2025) for m in range(1,13)] and min(expected.values())>=100
    assert counts==expected and sum(counts.values())==m["training"]+m["testing"]
