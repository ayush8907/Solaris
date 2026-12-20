import os, tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp()
from app import region_cnn as cnn, main as m
from fastapi.testclient import TestClient
from pathlib import Path
import json
import pytest


@pytest.mark.parametrize(
    "one,two,score,action",
    [
        ("Alpha", "Alpha", 0.70, "Normal monitoring"),
        ("Beta", "Beta", 0.9, "Protection advisory"),
        ("Alpha", "Beta", 0.9, "Caution"),
        ("Beta", "Alpha", 0.8, "Caution"),
        ("Beta", "Beta", 0.69, "Insufficient evidence"),
    ],
)
def test_advisory(one, two, score, action):
    assert (
        cnn.decide(
            {
                k: dict(status="success", label=l, score=score)
                for k, l in zip(cnn.KINDS, [one, two])
            }
        )["action"]
        == action
    )


def test_real_upload():
    cnn.load()
    root = Path("../frontend/public/regions")
    examples = json.loads((root / "index.json").read_text())
    evaluation = json.loads((cnn.ROOT / "evaluation.json").read_text())
    client = TestClient(m.app)
    for item in examples:
        files = {
            k: ("arbitrary.png", (root / (item["id"] + "_" + k + ".png")).read_bytes())
            for k in cnn.KINDS
        }
        before = m.states["LIVE"].copy()
        r = client.post("/api/regions/classify", files=files)
        assert r.status_code == 200, r.text
        expected = next(v for v in evaluation["holdout"] if v["id"] == item["id"])
        for k in cnn.KINDS:
            assert abs(r.json()[k]["score"] - expected[k]["score"]) < 0.00001
            assert r.json()[k]["label"] == expected[k]["label"]
        assert r.json()["action"] == expected["action"]
        assert m.states["LIVE"] == before
    assert (
        client.post(
            "/api/regions/classify", files={k: files["continuum"] for k in cnn.KINDS}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/regions/classify", files={"continuum": files["continuum"]}
        ).status_code
        == 422
    )
    assert "preview" not in client.get("/api/regions/history").json()[0]["continuum"]
    assert (
        client.post(
            "/api/regions/classify", files={k: ("bad.png", b"bad") for k in cnn.KINDS}
        ).status_code
        == 422
    )


def test_region_split():
    ev = json.loads((cnn.ROOT / "evaluation.json").read_text())
    seen = {}
    for stem, split in ev["splits"].items():
        assert seen.setdefault(stem.split("_")[1], split) == split
