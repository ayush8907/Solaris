"""Evaluate a frozen list of independent NOAA regions."""

import sys, json, collections
from pathlib import Path
from PIL import Image

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base))
from app import region_cnn as cnn

root = Path(sys.argv[1])
cnn.load()
manifest = base / "training/evaluation_manifest.json"
seen = {
    v["region"]
    for v in json.loads((base / "training/manifest.json").read_text()).values()
}
if manifest.exists():
    catalog = json.loads(manifest.read_text())
else:
    catalog = {}
    for p in sorted(root.glob("2025*.json")):
        v = json.loads(p.read_text())
        if v["region"] in seen:
            continue
        seen.add(v["region"])
        catalog[p.stem] = v
    manifest.write_text(json.dumps(catalog, indent=2))
rows = []
for stem, v in catalog.items():
    pair = {}
    for k in cnn.KINDS:
        with Image.open(root / (stem + "_" + k + ".png")) as im:
            d = cnn.predict(im, k)
            pair[k] = {key: d[key] for key in ("version", "label", "score", "status")}
    rows.append(dict(id=stem, truth=v["label"], **pair, **cnn.decide(pair)))
metrics = {
    "n": len(rows),
    "truth": dict(collections.Counter(x["truth"] for x in rows)),
    "actions": dict(collections.Counter(x["action"] for x in rows)),
}
for k in cnn.KINDS:
    m = [
        [sum(x["truth"] == a and x[k]["label"] == b for x in rows) for b in cnn.LABELS]
        for a in cnn.LABELS
    ]
    metrics[k] = dict(
        confusion=m,
        accuracy=(m[0][0] + m[1][1]) / len(rows),
        balanced_accuracy=sum(row[i] / sum(row) for i, row in enumerate(m)) / 2,
    )
print(metrics)
(base / "models/evaluation_2025.json").write_text(
    json.dumps(dict(metrics=metrics, rows=rows), indent=2)
)
