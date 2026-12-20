import asyncio, os, hashlib, io, base64, time
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image
import numpy as np
import httpx
from .engine import now

root = Path(os.getenv("DATA_DIR", "data"))
cache = root / "cache"
cache.mkdir(parents=True, exist_ok=True)
base = "https://services.swpc.noaa.gov/"
weather = dict(
    Kp="products/noaa-planetary-k-index.json",
    Wind="json/rtsw/rtsw_wind_1m.json",
    Bz="json/rtsw/rtsw_mag_1m.json",
    Alerts="products/alerts.json",
    Scales="products/noaa-scales.json",
)
for k, p in [("X-ray", "xrays"), ("Protons", "integral-protons")]:
    weather[k] = "json/goes/primary/" + p + "-1-day.json"
solar = {
    k: "https://sdo.gsfc.nasa.gov/assets/img/latest/latest_1024_" + v + ".jpg"
    for k, v in [("continuum", "HMIIC"), ("magnetogram", "HMIB")]
}
fields = {
    "Kp": ("Kp", 0, 9),
    "Wind": ("proton_speed", 1, 4000),
    "Density": ("proton_density", 0, 1000),
    "Bz": ("bz_gsm", -500, 500),
    "X-ray": ("flux", 0, 1),
    "Protons": ("flux", 0, 1e9),
}


def stamp(t):
    dt = datetime.fromisoformat(t)
    if not dt.tzinfo:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt.timestamp() > time.time() + 300:
        raise ValueError()
    return dt.astimezone(timezone.utc).isoformat()


def parse(k, j):
    if k == "Alerts":
        if not isinstance(j, list):
            raise ValueError()
        return [
            (stamp(a["issue_datetime"]), a["message"][:3000])
            for a in j[:12]
            if isinstance(a["message"], str)
        ]
    if k == "Scales":
        a = j["0"]
        return [
            (
                stamp(a["DateStamp"] + "T" + a["TimeStamp"]),
                "   ".join(c + str(int(a[c]["Scale"])) for c in "GSR"),
            )
        ]
    field, lo, hi = fields[k]
    result = {}
    for a in j:
        try:
            if k in ("Wind", "Density", "Bz") and (
                not a["active"] or a.get("overall_quality", 0) != 0
            ):
                continue
            if k in ("Protons", "X-ray") and a["energy"] != (
                ">=10 MeV" if k == "Protons" else "0.1-0.8nm"
            ):
                continue
            v = float(a[field])
            if lo <= v <= hi:
                result[stamp(a["time_tag"])] = v
        except (KeyError, ValueError, TypeError):
            continue
    if not result:
        raise ValueError()
    return sorted(result.items(), reverse=True)[:180]


def validate(raw):
    try:
        im = Image.open(io.BytesIO(raw))
        if im.format not in ["PNG", "JPEG"] or im.width * im.height > 17000000:
            raise ValueError()
        return im.convert("RGB")
    except Exception:
        raise ValueError("Invalid image")


models = {}
status = {}


def load():
    for k in solar:
        path = Path("models") / (k + "_cnn1.h5")
        status[k] = "Unavailable · authorized weights required"
        if os.getenv("AUTHORIZED_MODELS") == "1" and path.exists():
            try:
                import tensorflow as tf

                m = tf.keras.models.load_model(path, compile=False)
                if (
                    m.input_shape != (None, 256, 256, 3)
                    or m.output_shape != (None, 2)
                    or m.layers[-1].activation.__name__ != "softmax"
                ):
                    raise ValueError()
                models[k] = m
                status[k] = (
                    "Ready · " + hashlib.sha256(path.read_bytes()).hexdigest()[:12]
                )
            except Exception:
                status[k] = "Load or signature failure"


def predict(k, raw):
    start = time.perf_counter()
    im = validate(raw).resize((256, 256), Image.Resampling.BILINEAR)
    out = io.BytesIO()
    im.save(out, "PNG")
    res = dict(
        model=k,
        version=status[k],
        status=status[k],
        created=now(),
        preview=base64.b64encode(out.getvalue()).decode(),
    )
    if k in models:
        try:
            y = np.asarray(
                models[k](np.asarray(im, dtype="float32")[None] / 255, training=False)
            )[0]
            if not (y.shape == (2,) and np.all(y >= 0) and np.isclose(y.sum(), 1)):
                raise ValueError()
            res.update(
                status="success",
                label=["Alpha", "Beta"][y.argmax()],
                score=float(y.max()),
                ms=round((time.perf_counter() - start) * 1000),
            )
        except Exception:
            res["status"] = "Invalid output or inference failure"
    return res


async def fetch(client, k, url):
    for i in range(3):
        try:
            r = await client.get(
                url, timeout=float(os.getenv("API_TIMEOUT_SECONDS", "20"))
            )
            r.raise_for_status()
            if k in solar:
                validate(r.content)
                name = hashlib.sha256(r.content).hexdigest() + ".jpg"
                if not (cache / name).exists():
                    (cache / name).write_bytes(r.content)
                return {k: [(None, name)]}
            j = r.json()
            return {
                key: parse(key, j) for key in ([k, "Density"] if k == "Wind" else [k])
            }
        except Exception as e:
            if i == 2:
                return type(e).__name__
            await asyncio.sleep(2**i)
