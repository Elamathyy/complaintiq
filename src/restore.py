from pathlib import Path
import hashlib
import json


def restore():
    source = Path("artifacts")
    spec = json.loads((source / "manifest.json").read_text())
    payload = b"".join(
        (source / f"model.{i:03}").read_bytes() for i in range(spec["parts"])
    )
    if hashlib.sha256(payload).hexdigest() != spec["sha256"]:
        raise ValueError("Invalid model checksum")
    Path("models").mkdir(exist_ok=True)
    Path("models/classifier.joblib").write_bytes(payload)


if __name__ == "__main__":
    restore()
