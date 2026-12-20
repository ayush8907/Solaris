"""Small two-class active-region CNNs. Only the numeric weights are loaded at runtime."""

from pathlib import Path
import hashlib, time, io, base64
from PIL import Image, ImageFilter
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "models"
LABELS = ["Alpha", "Beta"]
KINDS = ["continuum", "magnetogram"]
MIN_SCORE = 0.70


def crop(im):
    """SolarMonitor's 564px HMI plots are centered at (312,274), below the printed label."""
    im = im.convert("RGB")
    if min(im.size) < 64 or not 0.66 <= im.width / im.height <= 1.8:
        raise ValueError("Use an active-region close-up at least 64 px per side.")
    thumb = np.asarray(im.resize((64, 64)))
    if (thumb[-1:] > 230).mean() > 0.95 and (thumb[:, :3] > 230).mean() > 0.90:
        im = im.resize((564, 564)).crop((192, 202, 432, 346))
    elif im.width / im.height < 1.3:
        w, h = im.size
        im = im.crop((0, round(0.2 * h), w, round(0.8 * h)))
    return im


def prepare(im, kind):
    a = crop(im)
    arr = np.asarray(a.resize((100, 60)), dtype=np.float32)
    if (arr.max(2) < 12).mean() > 0.15:
        raise ValueError(
            "Use a close-up of one active region, without a black sky border."
        )
    color = np.median(arr.max(2) - arr.min(2))
    if kind == "magnetogram" and color > 20:
        raise ValueError("Select a grayscale HMI magnetogram for this slot.")
    if (
        kind == "continuum"
        and color > 30
        and np.median(arr[:, :, 1]) < np.median(arr[:, :, 0]) * 0.7
    ):
        raise ValueError("Use a grayscale or yellow HMI continuum crop.")
    image = (
        a.convert("L")
        .resize((160, 96), Image.Resampling.BILINEAR)
        .filter(ImageFilter.MedianFilter(3))
    )
    z = np.asarray(image, dtype=np.float32)
    if z.std() < 1:
        raise ValueError("Insufficient image contrast.")
    if kind == "continuum":
        data = np.clip((np.median(z) - z) / max(1, np.median(z)) * 3 - 0.12, 0, 1)
    else:
        data = np.clip((z - 128) / 110, -1, 1)
    return data.reshape(48, 2, 80, 2).mean((1, 3)).astype("float32")


def morphology(a):
    # Invariant to flips and magnetic polarity reversal.
    yy, xx = np.indices(a.shape)
    feats = []
    for cut in (0.10, 0.35, 0.65):
        m = np.maximum(np.abs(a) - cut, 0)
        mass = m.sum() + 1.0e-6
        positive = np.where(a > 0, m, 0).sum()
        negative = np.where(a < 0, m, 0).sum()
        feats.extend([np.log1p(mass), min(positive, negative) / mass])
        for axis in (xx, yy):
            centroid = (axis * m).sum() / mass
            feats.append(np.sqrt(((axis - centroid) ** 2 * m).sum() / mass))
        y, x = np.unravel_index(m.argmax(), m.shape)
        for r in [6, 12, 20]:
            outside = m * ((xx - x) ** 2 + (yy - y) ** 2 > r * r)
            feats.extend([outside.max(), outside.sum() / mass])
    return np.asarray(feats, dtype=np.float32)


def forward(a, weights):
    x = a[None, :, :]
    for i in range(3):
        patches = np.lib.stride_tricks.sliding_window_view(
            np.pad(x, ((0, 0), (1, 1), (1, 1))), (3, 3), axis=(1, 2)
        )
        x = (
            np.einsum("chwij,ocij->ohw", patches, weights[f"w{i}"], optimize=True)
            + weights[f"b{i}"][:, None, None]
        )
        c, h, w = x.shape
        x = np.maximum(x.reshape(c, h // 2, 2, w // 2, 2).max((2, 4)), 0)
    x = np.concatenate([x.mean((1, 2)), x.max((1, 2))])
    if "mu" in weights:
        x = np.concatenate(
            [x, np.clip((morphology(a) - weights["mu"]) / weights["sigma"], -3, 3)]
        )
    logits = weights["head"] @ x + weights["bias"]
    exp = np.exp(logits - logits.max())
    return exp / exp.sum()


models = {}


def load():
    models.clear()
    for k in KINDS:
        path = ROOT / (k + ".npz")
        if not path.exists():
            continue
        try:
            with np.load(path, allow_pickle=False) as data:
                weights = dict(data)
            if weights["labels"].tolist() != LABELS:
                continue
            test = forward(np.zeros((48, 80), dtype="float32"), weights)
            if test.shape != (2,) or not np.isfinite(test).all():
                continue
            models[k] = (weights, hashlib.sha256(path.read_bytes()).hexdigest()[:12])
        except (ValueError, KeyError, OSError):
            continue


def predict(im, kind):
    t = time.perf_counter()
    data = prepare(im, kind)
    w, version = models[kind]
    y = forward(data, w)
    if not np.isfinite(y).all():
        raise ValueError("Invalid model output.")
    out = io.BytesIO()
    preview = (1 - data) if kind == "continuum" else (data + 1) / 2
    Image.fromarray((preview * 255).astype("uint8")).resize((320, 192)).save(out, "PNG")
    return dict(
        model=kind,
        version=version,
        label=LABELS[int(y.argmax())],
        score=float(y.max()),
        scores=dict(zip(LABELS, map(float, y))),
        ms=round((time.perf_counter() - t) * 1000, 2),
        status="success",
        preview=base64.b64encode(out.getvalue()).decode(),
    )


def decide(pair):
    if any(
        k not in pair
        or pair[k].get("status") != "success"
        or not MIN_SCORE <= pair[k].get("score", 0) <= 1
        or pair[k].get("label") not in LABELS
        for k in KINDS
    ):
        return dict(
            action="Insufficient evidence",
            reason="Both models must reach a 70% classification score.",
        )
    a, b = (pair[k]["label"] for k in KINDS)
    if a != b:
        return dict(
            action="Caution",
            reason="The models disagree. Review the region and check the image pairing.",
        )
    if a == "Alpha":
        return dict(
            action="Normal monitoring",
            reason="Both models favor a unipolar configuration.",
        )
    return dict(
        action="Protection advisory",
        reason="Both models favor a bipolar configuration. Check measured space weather before acting.",
    )
