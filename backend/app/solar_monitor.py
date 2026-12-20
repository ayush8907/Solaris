"""GOES SUVI image provenance and time-aligned NOAA observations."""

import asyncio, hashlib, re, time
from datetime import datetime, timezone
import httpx
from . import feeds as f, engine as e

directory = f.base + "images/animations/suvi/primary/131/"
catalog = f.base + "json/goes/primary/xray-flares-7-day.json"
pattern = r"or_suvi-l2-ci131_g\d+_s\d{8}T\d{6}Z_e\d{8}T\d{6}Z_v[\d-]+\.png"
frames = {}
events = []
checked = {}
errors = {}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def endtime(name):
    return (
        datetime.strptime(name.split("_e")[1][:15], "%Y%m%dT%H%M%S")
        .replace(tzinfo=timezone.utc)
        .isoformat()
    )


def latest():
    row = max(frames.values(), key=lambda r: r["time"], default=None)
    if not row:
        return None
    age = time.time() - datetime.fromisoformat(row["time"]).timestamp()
    return {**row, "fresh": 0 <= age < 1200 and "image" not in errors}


def event_at(ts):
    return next(
        (
            r
            for r in events
            if r["start"] <= ts <= (r["end"] or checked.get("events", ""))
        ),
        None,
    )


def summary():
    return dict(
        image=latest(),
        last=events[0] if events else None,
        checked=checked,
        errors=errors,
        catalog=catalog,
    )


async def poll():
    async with httpx.AsyncClient(timeout=18, follow_redirects=True) as c:

        async def get(url):
            r = await c.get(url)
            r.raise_for_status()
            return r

        async def image():
            names = set(re.findall(pattern, (await get(directory)).text))
            name = max(names, key=endtime)
            ts = f.stamp(endtime(name))
            if not any(r["name"] == name for r in frames.values()):
                raw = (await get(directory + name)).content
                f.validate(raw)
                key = digest(raw)
                path = f.cache / (key + ".png")
                path.write_bytes(raw)
                frames[key] = dict(
                    name=name, time=ts, url=directory + name, path="/cache/" + path.name
                )
                if len(frames) > 360:
                    old = next(iter(frames))
                    frames.pop(old)
                    (f.cache / (old + ".png")).unlink(missing_ok=True)

        async def flares():
            data = (await get(catalog)).json()
            rows = [
                dict(
                    start=f.stamp(a["begin_time"]),
                    end=f.stamp(a["end_time"]) if a.get("end_time") else None,
                    peak=f.stamp(a["max_time"]) if a.get("max_time") else None,
                    grade=a.get("max_class") or a.get("begin_class"),
                )
                for a in data
            ]
            events[:] = sorted(rows, key=lambda x: x["start"], reverse=True)

        async def attempt(k, func):
            try:
                await func()
                checked[k] = e.now()
                errors.pop(k, None)
            except Exception as exc:
                errors[k] = type(exc).__name__

        await asyncio.gather(attempt("image", image), attempt("events", flares))


async def worker():
    while True:
        await poll()
        await asyncio.sleep(60)


def match(db, raw, at, cfg):
    f.validate(raw)
    known = frames.get(digest(raw))
    if known:
        at = known["time"]
    if not at:
        return {"requires_time": True}
    dt = datetime.fromisoformat(at)
    if not dt.tzinfo:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt.timestamp() > time.time():
        raise ValueError()
    ts = dt.astimezone(timezone.utc).isoformat()
    data = {}
    with db.begin() as c:
        c.exec_driver_sql(
            "CREATE TABLE IF NOT EXISTS samples(metric TEXT,ts TEXT,value REAL,PRIMARY KEY(metric,ts))"
        )
        for k in e.units:
            row = c.exec_driver_sql(
                "SELECT ts,value FROM samples WHERE metric=? AND ts<=? ORDER BY ts DESC LIMIT 1",
                (k, ts),
            ).first()
            if not row:
                continue
            delta = dt.timestamp() - datetime.fromisoformat(row[0]).timestamp()
            if delta <= {"Kp": 21600, "Protons": 900}.get(k, 600):
                data[k] = dict(value=row[1], observed=row[0], status="Recorded")
    risk = e.assess(data, cfg)
    if risk["score"] is None:
        risk["reason"] = (
            "Insufficient NOAA coverage at this time. A score requires Kp, X-ray and proton measurements."
        )
    return dict(
        time=ts,
        verified=bool(known),
        data=data,
        risk=risk,
        event=event_at(ts),
        catalog_checked=checked.get("events"),
    )
