import os, tempfile, io
from PIL import Image
from fastapi.testclient import TestClient
import pytest

os.environ["DATA_DIR"] = tempfile.mkdtemp()
from app import engine as e, feeds as f, main as m

client = TestClient(m.app)


@pytest.mark.parametrize(
    "name,target",
    [
        ("Quiet Sun", "NORMAL"),
        ("Moderate activity", "CAUTION"),
        ("Radiation hazard", "PROTECTION"),
        ("Severe flare", "SAFE_MODE"),
        ("Geomagnetic storm", "SAFE_MODE"),
        ("API failure", "NORMAL"),
    ],
)
def test_modes(name, target):
    s = e.initial()
    e.step(s, e.assess(e.frame(name, 0), e.defaults), e.defaults)
    assert s["mode"] == target


def test_recovery():
    s = e.initial()
    modes = []
    for i in range(9):
        e.step(s, e.assess(e.frame("Satellite recovery", i), e.defaults), e.defaults)
        modes.append(s["mode"])
    assert modes[0] == "SAFE_MODE" and "RECOVERY" in modes and modes[-1] == "NORMAL"


def test_hold():
    s = e.initial()
    e.change(s, "PROTECTION")
    for score in [39, 38, 36, 40, 37, 38, None]:
        e.step(s, dict(score=score, target="CAUTION"), e.defaults)
    assert s["mode"] == "PROTECTION"
    with pytest.raises(ValueError):
        e.change(s, "INVALID")


def test_stale():
    data = e.frame("Quiet Sun", 0)
    data["Protons"]["status"] = "Stale"
    assert e.assess(data, e.defaults)["score"] is None


def test_parse():
    with pytest.raises(ValueError):
        f.parse("Kp", [dict(time_tag=e.now(), Kp=10)])
    with pytest.raises(ValueError):
        f.parse("X-ray", [dict(time_tag=e.now(), flux=1, energy="short")])
    t = e.now()
    assert len(f.parse("Kp", [dict(time_tag=t, Kp=3)] * 2)) == 1


def test_upload():
    f.load()
    assert (
        client.post(
            "/api/predict/continuum", files={"file": ("x.jpg", b"bad")}
        ).status_code
        == 422
    )
    b = io.BytesIO()
    Image.new("RGB", (32, 32)).save(b, "PNG")
    out = client.post(
        "/api/predict/combined", files={k: ("x.png", b.getvalue()) for k in f.solar}
    ).json()
    assert all("preview" in out[k] and "score" not in out[k] for k in f.solar)
    assert len(m.history("prediction", "UPLOAD")) == 2


def test_api():
    before = m.live.copy()

    def post(path, **body):
        return client.post("/api/" + path, json=body)

    assert (
        post("simulation/start", name="Radiation hazard").json()["state"]["mode"]
        == "PROTECTION"
    )
    assert post("simulation/pause").json()["sim"]["paused"]
    assert post("simulation/resume").status_code == 200
    assert (
        post("satellite/command", command="ENTER_SAFE_MODE").json()["state"]["auto"]
        == False
    )
    assert post("satellite/command", command="BAD").status_code == 422
    assert "SAFE_MODE" in client.get("/api/events/export?format=csv").text
    assert post("simulation/reset").json()["context"] == "LIVE"
    assert m.live == before


def test_settings():
    assert (
        client.put(
            "/api/settings", json={**e.defaults, "thresholds": [4, 5, 4, 7]}
        ).status_code
        == 422
    )


def test_cache(monkeypatch):
    monkeypatch.setattr(m, "live", {"Kp": dict(observed=e.now(), value=2)})
    monkeypatch.setattr(m, "health", {"Kp": dict(error="Timeout")})
    assert m.observations()["Kp"]["status"] == "Cached"
    assert m.snapshot()["risk"]["score"] is None


def test_history_replay():
    with m.db.begin() as c:
        m.save(
            c,
            "risk",
            dict(risk={"score": 10}, values=dict(zip(e.units, e.quiet))),
            "LIVE",
        )
    r = client.post("/api/simulation/start", json={"name": m.replay}).json()
    assert r["data"]["Kp"]["status"] == "Replay" and r["risk"]["level"] == "LOW"
    client.post("/api/simulation/reset", json={})


def test_foreign_origin():
    assert (
        client.post(
            "/api/satellite/reset", headers={"Origin": "https://example.com"}
        ).status_code
        == 403
    )


def test_image_weather(monkeypatch):
    from app import solar_monitor as sm

    buf = io.BytesIO()
    Image.new("RGB", (48, 48)).save(buf, "PNG")
    raw = buf.getvalue()
    assert sm.match(m.db, raw, "", e.defaults)["requires_time"]
    ts = "2025-01-01T00:00:00+00:00"
    monkeypatch.setattr(sm, "frames", {sm.digest(raw): {"time": ts}})
    assert sm.match(m.db, raw, "", e.defaults)["risk"]["score"] is None
    with m.db.begin() as c:
        c.exec_driver_sql(
            "INSERT INTO samples VALUES (?,?,?)",
            [(k, ts, v) for k, v in zip(e.units, e.quiet)],
        )
    response = client.post(
        "/api/solar/match", files={"file": ("image.png", raw)}
    ).json()
    assert response["verified"] and response["risk"]["level"] == "LOW"
    assert sm.match(m.db, raw, "", e.defaults)["time"] == ts
    monkeypatch.setattr(sm, "frames", {})
    assert sm.match(m.db, raw, "2025-01-01T04:00", e.defaults)["risk"]["score"] is None
    assert (
        client.post(
            "/api/solar/match", files={"file": ("image.png", b"bad")}
        ).status_code
        == 422
    )
