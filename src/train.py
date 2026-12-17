from pathlib import Path
import pandas as pd
import joblib
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.pipeline import make_pipeline


def train(d):
    d = d.sort_values("date_received")
    cutoff = d.iloc[int(0.8 * len(d))].date_received
    a = d[d.date_received < cutoff]
    b = d[d.date_received >= cutoff]
    if a["product"].nunique() < 2:
        raise ValueError("Need earlier history across products")
    model = make_pipeline(
        TfidfVectorizer(
            max_features=50000,
            min_df=3,
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
        ),
        LogisticRegression(class_weight="balanced", max_iter=500),
    )
    model.fit(a.narrative, a["product"])
    pred = model.predict(b.narrative)
    y = b["product"]
    report = classification_report(y, pred, output_dict=True, zero_division=0)
    result = dict(
        cutoff=str(cutoff),
        training=len(a),
        testing=len(b),
        baseline=f1_score(y, [a["product"].mode()[0]] * len(b), average="macro"),
        macro_f1=report["macro avg"]["f1-score"],
        report=report,
    )
    errors = b.assign(predicted=pred)[pred != y]
    errors.sample(min(30, len(errors)), random_state=42).to_csv(
        "data/errors.csv", index=False
    )
    print({k: v for k, v in result.items() if k != "report"})
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/classifier.joblib", compress=3)
    Path("results.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    train(pd.read_csv("data/clean.csv"))
