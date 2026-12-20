"""Run from backend with a separate training environment. Pass the collected directory."""

from pathlib import Path
import json, sys, random, hashlib
import numpy as np
from PIL import Image
import torch
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import region_cnn as cnn

torch.set_num_threads(3)
torch.manual_seed(37)
torch.use_deterministic_algorithms(True)
root = Path(sys.argv[1])
rows = []
for file in sorted(root.glob("*.json")):
    meta = json.loads(file.read_text())
    try:
        xs = [
            cnn.prepare(Image.open(root / (file.stem + "_" + k + ".png")), k)
            for k in cnn.KINDS
        ]
    except ValueError:
        continue
    # Same region number must never appear in two partitions.
    n = int(hashlib.sha256(meta["region"].encode()).hexdigest()[:8], 16) % 10
    split = "test" if n < 2 else "validation" if n == 2 else "train"
    rows.append((file.stem, xs, cnn.LABELS.index(meta["label"]), split))
print("Pairs:", len(rows), flush=True)
x = torch.tensor(np.array([r[1] for r in rows]))
y = torch.tensor([r[2] for r in rows])
train, val, test = [
    torch.tensor([i for i, r in enumerate(rows) if r[3] == split])
    for split in ["train", "validation", "test"]
]
for ids in [train, val, test]:
    print(y[ids].bincount())


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            *[
                op
                for a, b in [(1, 8), (8, 12), (12, 20)]
                for op in [nn.Conv2d(a, b, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)]
            ]
        )
        self.head = nn.Linear(40 + features.shape[1], 2)

    def forward(self, z, f):
        h = self.layers(z)
        return self.head(torch.cat([h.mean((2, 3)), h.amax((2, 3)), f], 1))


results = {}
preds = []
for j, kind in enumerate(cnn.KINDS):
    raw = np.stack([cnn.morphology(z.numpy()) for z in x[:, j]])
    mu = raw[train.numpy()].mean(0)
    sigma = raw[train.numpy()].std(0).clip(0.01)
    features = torch.tensor(np.clip((raw - mu) / sigma, -3, 3))
    model = Net()
    opt = torch.optim.AdamW(model.parameters(), lr=0.003)
    loss = nn.CrossEntropyLoss(weight=1 / y[train].bincount().float())
    best = float("inf")
    for epoch in range(45):
        model.train()
        for batch in train[torch.randperm(len(train))].split(32):
            z = x[batch, j : j + 1].clone()
            for dim in (2, 3):
                mask = torch.rand(len(z)) < 0.5
                z[mask] = z[mask].flip(dim)
            if j == 1:
                z[torch.rand(len(z)) < 0.5] *= -1
            z *= torch.rand(len(z), 1, 1, 1) * 0.3 + 0.85
            opt.zero_grad()
            l = loss(model(z, features[batch]), y[batch])
            l.backward()
            opt.step()
        with torch.no_grad():
            model.eval()
            score = loss(model(x[val, j : j + 1], features[val]), y[val]).item()
            if score < best:
                best = score
                state = {k: v.clone() for k, v in model.state_dict().items()}
                last = epoch
    model.load_state_dict(state)
    w = {
        "mu": mu,
        "sigma": sigma,
        "head": state["head.weight"].numpy(),
        "bias": state["head.bias"].numpy(),
        "labels": np.array(cnn.LABELS),
    }
    for i in range(3):
        w["w" + str(i)] = state[f"layers.{i * 3}.weight"].numpy()
        w["b" + str(i)] = state[f"layers.{i * 3}.bias"].numpy()
    scores = model(x[test, j : j + 1], features[test]).detach().softmax(1).numpy()
    np.testing.assert_allclose(
        scores, np.stack([cnn.forward(x[i, j].numpy(), w) for i in test]), atol=1e-5
    )
    np.savez_compressed(cnn.ROOT / (kind + ".npz"), **w)
    pred = scores.argmax(1)
    matrix = [
        [int(((y[test].numpy() == a) & (pred == b)).sum()) for b in range(2)]
        for a in range(2)
    ]
    results[kind] = dict(
        best_epoch=last + 1,
        validation_loss=best,
        confusion=matrix,
        accuracy=float((pred == y[test].numpy()).mean()),
    )
    preds.append(scores)
    print(kind, results[kind], flush=True)
held = []
for n, i in enumerate(test):
    pair = {
        k: dict(
            status="success",
            score=float(ps[n].max()),
            label=cnn.LABELS[int(ps[n].argmax())],
        )
        for k, ps in zip(cnn.KINDS, preds)
    }
    held.append(
        dict(id=rows[i][0], truth=cnn.LABELS[int(y[i])], **pair, **cnn.decide(pair))
    )
results["holdout"] = held
results["splits"] = {r[0]: r[3] for r in rows}
(cnn.ROOT / "evaluation.json").write_text(json.dumps(results, indent=2))
