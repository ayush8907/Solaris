import asyncio, csv, io, json, os, time
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, WebSocket, UploadFile, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine
from . import engine as e, feeds as f, solar_monitor as monitor, region_cnn as cnn

db = create_engine("sqlite:///" + str(f.root / "mission.db"))
with db.begin() as c:
    c.exec_driver_sql(
        "CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,kind TEXT,context TEXT,ts TEXT,body TEXT)"
    )
    c.exec_driver_sql("CREATE INDEX IF NOT EXISTS by_kind ON records(kind,context,id)")


def save(c, k, value, ctx):
    c.exec_driver_sql(
        "INSERT INTO records(kind,context,ts,body) VALUES (?,?,?,?)",
        (k, ctx, e.now(), json.dumps(value)),
    )


def history(k, ctx=None, n=200):
    with db.connect() as c:
        return [
            dict(json.loads(b), timestamp=t, id=i, context=m)
            for i, t, m, b in c.exec_driver_sql(
                "SELECT id,ts,context,body FROM records WHERE kind=? AND (? IS NULL OR context=?) ORDER BY id DESC LIMIT ?",
                (k, ctx, ctx, n),
            )
        ]


def last(k, ctx, default):
    rows = history(k, ctx, 1)
    return (
        {a: b for a, b in rows[0].items() if a not in ("timestamp", "context", "id")}
        if rows
        else default
    )


cfg = last("settings", "LIVE", e.defaults.copy())
live = last("data", "LIVE", {})
health = last("health", "LIVE", {})
states = {"LIVE": last("state", "LIVE", e.initial()), "SIMULATION": e.initial()}
sim = dict(name="", index=0, paused=False)
synthetic = {}
archive = []
replay = "Historical observations"


def next_frame():
    if sim["name"] != replay:
        return e.frame(sim["name"], sim["index"])
    row = archive[min(sim["index"], len(archive) - 1)]
    if sim["index"] >= len(archive) - 1:
        sim["paused"] = True
    return {
        k: dict(
            value=v,
            observed=row.get("observed", {}).get(k, row["timestamp"]),
            status="Replay",
            source="Recorded NOAA snapshot",
        )
        for k, v in row["values"].items()
        if k in e.units
    }


busy = set()
results = last("models", "LIVE", {})


def context():
    return "SIMULATION" if sim["name"] else "LIVE"


def observations():
    if sim["name"]:
        return synthetic
    for k, r in live.items():
        age = (
            time.time()
            - datetime.fromisoformat(r["observed"] or r["fetched"]).timestamp()
        )
        r["status"] = (
            "Stale"
            if age > ({"Kp": 21600, "Protons": 1800, "Alerts": 86400}.get(k, 900))
            else ("Cached" if health.get(k, {}).get("error", True) else "Live")
        )
    return live


def snapshot():
    ctx = context()
    data = observations()
    return dict(
        context=ctx,
        monitor=monitor.summary() if ctx == "LIVE" else None,
        sim=sim,
        state=states[ctx],
        data=data,
        risk=e.assess(data, cfg),
        settings=cfg,
        models=f.status,
        regions={k: cnn.models[k][1] if k in cnn.models else None for k in cnn.KINDS},
        results={} if sim["name"] else results,
        health=health,
        units=e.units,
        scenarios=[*e.scenarios, replay],
        events=history("event", ctx, 30),
        busy=list(busy),
        utc=e.now(),
    )


def update(action="", manual=None, tick=False):
    ctx = context()
    s = states[ctx]
    old = s["mode"]
    data = observations()
    r = e.assess(data, cfg)
    if manual:
        e.change(s, manual)
        s["auto"] = False
    elif tick:
        e.step(s, r, cfg)
    e.telemetry(s)
    if tick and sim["name"] == "Model disagreement":
        action = "Synthetic disagreement · Alpha vs Beta" if sim["index"] == 1 else ""
    prev = last("risk", ctx, {})
    changed = prev.get("risk") != r
    with db.begin() as c:
        if changed or action or old != s["mode"]:
            save(
                c,
                "event",
                dict(
                    description=action or r["reason"],
                    previous=old,
                    current=s["mode"],
                    execution="Manual" if action and not tick else "Automatic",
                    severity=r["level"],
                    score=r["score"],
                    scenario=sim["name"],
                    evidence={k: v["value"] for k, v in data.items() if k in e.units},
                ),
                ctx,
            )
        observed = {k: v["observed"] for k, v in data.items() if k in e.units}
        if (
            changed
            or tick
            and sim["name"]
            or action
            or observed != prev.get("observed")
        ):
            save(
                c,
                "risk",
                dict(
                    risk=r,
                    observed=observed,
                    rule="weather-v1",
                    settings=cfg,
                    values={k: v["value"] for k, v in data.items() if k in e.units},
                    scenario=sim["name"],
                ),
                ctx,
            )
        if action or changed or old != s["mode"] or int(time.time()) % 60 < 2:
            save(c, "state", s, ctx)


async def refresh(group):
    if group in busy:
        return
    busy.add(group)
    try:
        async with f.httpx.AsyncClient(follow_redirects=True) as client:

            async def one(k, url):
                values = await f.fetch(client, k, url)
                ts = e.now()
                if isinstance(values, str):
                    for key in [k, "Density"] if k == "Wind" else [k]:
                        health.setdefault(key, {}).update(error=values, attempt=ts)
                else:
                    for key, rows in values.items():
                        health[key] = dict(success=ts, attempt=ts, error=None)
                        observed, value = rows[0] if rows else (ts, "No bulletins")
                        if key == "Alerts":
                            value = [dict(time=a, text=b) for a, b in rows]
                        if key in f.fields:
                            with db.begin() as c:
                                c.exec_driver_sql(
                                    "CREATE TABLE IF NOT EXISTS samples(metric TEXT,ts TEXT,value REAL,PRIMARY KEY(metric,ts))"
                                )
                                c.exec_driver_sql(
                                    "INSERT OR IGNORE INTO samples VALUES (?,?,?)",
                                    [(key, a, b) for a, b in rows],
                                )
                        if key in f.solar and (
                            live.get(key, {}).get("value") != value
                            or key not in results
                            or results[key]["version"] != f.status[key]
                        ):
                            pred = await asyncio.to_thread(
                                f.predict, key, (f.cache / value).read_bytes()
                            )
                            pred.pop("preview")
                            pred["image"] = value
                            results[key] = pred
                            with db.begin() as c:
                                save(c, "prediction", pred, "LIVE")
                                save(c, "models", results, "LIVE")
                        live[key] = dict(
                            value=value, source=url, observed=observed, fetched=ts
                        )
                with db.begin() as c:
                    save(c, "health", health, "LIVE")

            await asyncio.gather(
                *(
                    one(k, url if group == "solar" else f.base + url)
                    for k, url in (f.solar if group == "solar" else f.weather).items()
                )
            )
            with db.begin() as c:
                save(c, "data", live, "LIVE")
            if group == "solar":
                keep = {live.get(k, {}).get("value") for k in f.solar}
                for file in f.cache.glob("*.jpg"):
                    if (
                        len(file.stem) == 64
                        and file.name not in keep
                        and file.stat().st_mtime < time.time() - 7 * 86400
                    ):
                        file.unlink(missing_ok=True)
    finally:
        busy.discard(group)


async def loop():
    due = {"solar": 0, "weather": 0}
    next_tick = 0
    while True:
        t = time.monotonic()
        for g in due:
            if t >= due[g]:
                asyncio.create_task(refresh(g))
                due[g] = t + cfg[g]
        if t >= next_tick:
            if not sim["name"] or not sim["paused"]:
                if sim["name"]:
                    sim["index"] += 1
                    synthetic.clear()
                    synthetic.update(next_frame())
                update(tick=True)
            next_tick = t + 2 / (cfg["speed"] if sim["name"] else 1)
        await asyncio.sleep(0.2)


@asynccontextmanager
async def lifespan(app):
    for h in health.values():
        h["error"] = "Pending refresh"
    f.load()
    cnn.load()
    update("Session started")
    solar_task = asyncio.create_task(monitor.worker())
    task = asyncio.create_task(loop())
    yield
    task.cancel()
    solar_task.cancel()


app = FastAPI(lifespan=lifespan)
app.mount("/cache", StaticFiles(directory=f.cache))


@app.middleware("http")
async def local_only(request, call_next):
    origin = request.headers.get("origin")
    if (
        request.method != "GET"
        and origin
        and origin
        not in {
            "http://" + host + ":" + port
            for host in ("localhost", "127.0.0.1")
            for port in ("5173", "8000", "8001", "8002")
        }
    ):
        return Response(status_code=403)
    return await call_next(request)


@app.websocket("/ws/mission")
async def ws(socket: WebSocket):
    origin = socket.headers.get("origin")
    if origin and origin not in {
        "http://" + host + ":" + port
        for host in ("localhost", "127.0.0.1")
        for port in ("5173", "8000", "8001", "8002")
    }:
        await socket.close(code=1008)
        return
    await socket.accept()
    try:
        while True:
            await socket.send_json(
                dict(
                    type="telemetry_update",
                    timestamp=e.now(),
                    data_mode=context(),
                    payload=snapshot(),
                )
            )
            await asyncio.sleep(1)
    except Exception:
        return


@app.get("/api/events/export")
def export(format: str = "json"):
    rows = history("event", context(), 50000)
    if format != "csv":
        return rows
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]) if rows else ["id"])
    w.writeheader()
    w.writerows(rows)
    return Response(buf.getvalue(), media_type="text/csv")


@app.get("/api/{path:path}")
async def read(path: str):
    ctx = context()
    if path == "regions/status":
        return {k: cnn.models[k][1] if k in cnn.models else None for k in cnn.KINDS}
    if path == "regions/history":
        return history("region_analysis", "UPLOAD", 30)
    if path == "health":
        return {"status": "ok"}
    if path == "events":
        return history("event", ctx, 1000)
    if path == "weather/history":
        with db.begin() as c:
            c.exec_driver_sql(
                "CREATE TABLE IF NOT EXISTS samples(metric TEXT,ts TEXT,value REAL,PRIMARY KEY(metric,ts))"
            )
            return (
                {
                    k: [
                        dict(time=t, value=v)
                        for t, v in c.exec_driver_sql(
                            "SELECT ts,value FROM samples WHERE metric=? ORDER BY ts DESC LIMIT 300",
                            (k,),
                        )
                    ][::-1]
                    for k in e.units
                }
                if ctx == "LIVE"
                else {}
            )
    if path in ["solar/history", "risk/history", "predict/history"]:
        return history(
            {
                "solar/history": "data",
                "risk/history": "risk",
                "predict/history": "prediction",
            }[path],
            None if path == "predict/history" else ctx,
        )
    a = snapshot()
    routes = {
        "system/status": a,
        "models/status": f.status,
        "weather/current": a["data"],
        "weather/alerts": a["data"].get("Alerts"),
        "risk/current": a["risk"],
        "satellite/status": a["state"],
        "satellite/telemetry": a["state"],
        "simulation/scenarios": a["scenarios"],
        "settings": cfg,
        **{"solar/" + k: a["data"].get(k) for k in f.solar},
    }
    if path not in routes:
        raise HTTPException(404)
    return routes[path]


class Settings(BaseModel):
    thresholds: list[int] = Field(min_length=4, max_length=4)
    weather: int = Field(ge=60, le=3600)
    solar: int = Field(ge=300, le=86400)
    sensitivity: float = Field(ge=0.5, le=2)
    speed: float = Field(ge=0.5, le=4)


@app.put("/api/settings")
async def settings(body: Settings):
    t = body.thresholds
    if sorted(set(t)) != t or min(t) < 4 or max(t) > 100:
        raise HTTPException(422, "Use four ascending thresholds from 4 to 100")
    cfg.update(body.model_dump())
    with db.begin() as c:
        save(c, "settings", cfg, "LIVE")
    update("Settings changed")
    return cfg


@app.post("/api/solar/match")
async def image_match(file: UploadFile, at: str = ""):
    limit = int(os.getenv("MAX_UPLOAD_BYTES", "8000000"))
    raw = await file.read(limit + 1)
    if len(raw) > limit:
        raise HTTPException(413, "File exceeds upload limit")
    try:
        return await asyncio.to_thread(monitor.match, db, raw, at, cfg.copy())
    except (ValueError, OverflowError):
        raise HTTPException(
            422, "Use a valid PNG or JPEG and a capture time in the past."
        )


@app.post("/api/regions/classify")
async def classify(continuum: UploadFile, magnetogram: UploadFile):
    if len(cnn.models) != 2:
        raise HTTPException(503, "Both region models are required.")
    limit = int(os.getenv("MAX_UPLOAD_BYTES", "8000000"))
    pair = {}
    for kind, upload in zip(cnn.KINDS, [continuum, magnetogram]):
        raw = await upload.read(limit + 1)
        if len(raw) > limit:
            raise HTTPException(413, "File exceeds the upload limit.")
        key = f.hashlib.sha256(raw).hexdigest()
        if kind == "magnetogram" and key == pair["continuum"]["checksum"]:
            raise HTTPException(422, "Select two distinct images of the same region.")
        try:
            im = await asyncio.to_thread(f.validate, raw)
            pair[kind] = await asyncio.to_thread(cnn.predict, im, kind)
            pair[kind]["checksum"] = key
        except ValueError as err:
            raise HTTPException(422, kind.capitalize() + " — " + str(err))
    result = dict(**pair, **cnn.decide(pair), created=e.now(), threshold=cnn.MIN_SCORE)
    with db.begin() as c:
        stored = result.copy()
        for k in cnn.KINDS:
            stored[k] = {x: v for x, v in pair[k].items() if x != "preview"}
            save(
                c,
                "prediction",
                dict(**stored[k], created=result["created"], scope="active region"),
                "UPLOAD",
            )
        save(c, "region_analysis", stored, "UPLOAD")
    return result


@app.post("/api/predict/{kind}")
async def infer(
    kind: str,
    file: UploadFile | None = None,
    continuum: UploadFile | None = None,
    magnetogram: UploadFile | None = None,
):
    if kind not in [*f.solar, "combined"]:
        raise HTTPException(404)
    output = {}
    for k in f.solar if kind == "combined" else [kind]:
        upload = (
            (continuum if k == "continuum" else magnetogram)
            if kind == "combined"
            else file
        )
        if not upload:
            raise HTTPException(422, "Image required")
        limit = int(os.getenv("MAX_UPLOAD_BYTES", "8000000"))
        raw = await upload.read(limit + 1)
        if len(raw) > limit:
            raise HTTPException(413, "Image too large")
        try:
            pred = await asyncio.to_thread(f.predict, k, raw)
        except ValueError:
            raise HTTPException(422, "Invalid PNG or JPEG")
        output[k] = pred
        with db.begin() as c:
            save(
                c,
                "prediction",
                {a: b for a, b in pred.items() if a != "preview"},
                "UPLOAD",
            )
    return output


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = ""
    command: str = ""
    enabled: bool = True
    target: str = "VIRTUAL_SATELLITE"
    execution_type: str = "MANUAL"


@app.post("/api/{path:path}")
async def operate(path: str, body: Command = Command()):
    if body.target != "VIRTUAL_SATELLITE":
        raise HTTPException(422)
    if path in ["solar/refresh", "weather/refresh"]:
        asyncio.create_task(refresh(path.split("/")[0]))
        return {"scheduled": True}
    s = states[context()]
    manual = None
    if path == "simulation/start":
        if body.name == replay:
            rows = [
                r for r in history("risk", "LIVE") if r["risk"]["score"] is not None
            ]
            if not rows:
                raise HTTPException(409, "No complete historical observations yet")
            archive[:] = rows[::-1]
        elif body.name not in e.scenarios:
            raise HTTPException(422)
        sim.update(name=body.name, index=0, paused=False)
        synthetic.clear()
        synthetic.update(next_frame())
        states["SIMULATION"] = e.initial()
    elif path == "simulation/reset":
        sim.update(name="", index=0, paused=False)
    elif path in ["simulation/pause", "simulation/resume"]:
        if not sim["name"]:
            raise HTTPException(409)
        sim["paused"] = path.endswith("pause")
    elif path == "satellite/command":
        manual = body.command.removeprefix("ENTER_")
        if manual not in e.modes:
            raise HTTPException(422)
    elif path == "satellite/reset":
        s.update(e.initial())
    elif path == "satellite/auto-mode":
        s.update(auto=body.enabled, stable=0)
    elif path != "risk/evaluate":
        raise HTTPException(404)
    update(path, manual, tick=path in ["risk/evaluate", "simulation/start"])
    return snapshot()


dist = f.Path("../frontend/dist")
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
