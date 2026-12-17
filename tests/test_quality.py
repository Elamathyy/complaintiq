import pandas as pd
import pytest
from src.prepare import validate
from src.llm import extract


def test_missing_month():
    d = pd.DataFrame(
        {
            "date_received": ["2024-01-01", "2024-03-01"],
            "complaint_id": [1, 2],
            "narrative": ["a", "b"],
        }
    )
    with pytest.raises(ValueError, match="2024-02"):
        validate(d, "2024-01", "2024-03", 1)
    d.loc[2] = ["2024-02-01", 3, "c"]
    with pytest.raises(ValueError, match="Insufficient"):
        validate(d, "2024-01", "2024-03", 2)
    assert validate(d, "2024-01", "2024-03", 1).sum() == 3
    d.loc[2, "narrative"] = "a"
    with pytest.raises(ValueError, match="Duplicate"):
        validate(d, "2024-01", "2024-03", 1)


def test_summary_evidence():
    assert "processed" in extract(
        "My card was blocked. They processed the charge anyway. No one answered."
    )
    assert "refund" in extract("I need help. A fee was charged. I request a refund.")
