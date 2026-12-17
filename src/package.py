"""Package locally trained weights for transport."""

from pathlib import Path
import json
import hashlib

source = Path("models/classifier.joblib").read_bytes()
out = Path("artifacts")
out.mkdir(exist_ok=True)
size = 300000
for i, start in enumerate(range(0, len(source), size)):
    (out / f"model.{i:03}").write_bytes(source[start : start + size])
(out / "manifest.json").write_text(
    json.dumps(dict(parts=i + 1, sha256=hashlib.sha256(source).hexdigest()))
)
