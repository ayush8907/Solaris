from datetime import datetime, timezone
from math import log10


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


modes = ["NORMAL", "CAUTION", "PROTECTION", "SAFE_MODE", "RECOVERY"]
defaults = dict(
    thresholds=[20, 40, 60, 80], weather=60, solar=300, sensitivity=1.0, speed=1
)
units = {
    "Kp": "index",
    "X-ray": "W/m²",
    "Protons": "pfu",
    "Wind": "km/s",
    "Density": "cm⁻³",
    "Bz": "nT",
}
quiet = [1, 1e-7, 0.1, 350, 4, 1]
scenarios = {
    "Quiet Sun": quiet,
    "Moderate activity": [3, 1e-6, 0.3, 430, 6, -2],
    "Severe flare": [3, 0.0005, 1, 460, 7, -4],
    "Geomagnetic storm": [8, 1e-6, 3, 780, 20, -21],
    "Radiation hazard": [2, 1e-6, 30, 400, 4, 0],
    "API failure": [],
    "Model disagreement": quiet,
    "Satellite recovery": quiet,
}


def frame(name, i):
    values = scenarios[name]
    if name == "Satellite recovery" and i < 3:
        values = scenarios["Severe flare"]
    return {
        k: dict(value=v, observed=now(), source="Synthetic", status="Synthetic")
        for k, v in zip(units, values)
    }


def assess(data, cfg):
    def get(k):
        row = data.get(k, {})
        if row.get("status") in ("Live", "Synthetic", "Replay", "Recorded"):
            return row["value"]

    kp, x, p, w, d, b = map(get, units)
    hazards = {
        "Flare": None
        if x is None
        else max(0, min(100, round(25 * (log10(max(x, 1e-10)) + 7)))),
        "Radiation": None
        if p is None
        else max(0, min(100, round(20 * (log10(max(p, 0.001)) + 1)))),
        "Geomagnetic": None
        if kp is None
        else min(
            100,
            round(
                kp * 10
                + max(0, (w or 0) - 500) / 50
                + max(0, -(b or 0) - 5)
                + max(0, (d or 0) - 15) / 5
            ),
        ),
    }
    if None in hazards.values():
        return dict(
            level="DATA_UNAVAILABLE",
            score=None,
            target="DATA_UNAVAILABLE",
            hazards=hazards,
            reason="Fresh Kp, X-ray and proton measurements required. Holding last mode.",
        )
    key = max(hazards, key=hazards.get)
    score = min(100, round(hazards[key] * cfg["sensitivity"]))
    n = sum(score >= a for a in cfg["thresholds"])
    return dict(
        level=["LOW", "MODERATE", "HIGH", "SEVERE", "CRITICAL"][n],
        score=score,
        target=modes[min(n, 3)],
        hazards=hazards,
        reason=f"{key} dominates at {hazards[key]}/100 × {cfg['sensitivity']} sensitivity. Weather-only estimate. Missing wind inputs excluded.",
    )


def initial():
    return dict(mode="NORMAL", auto=True, stable=0, charge=94.0, temp=23.0)


def change(s, target):
    if target not in modes:
        raise ValueError()
    s.update(mode=target, stable=0)


def step(s, r, cfg):
    if not s["auto"] or r["score"] is None:
        s["stable"] = 0
        return
    current = s["mode"]
    target = r["target"]
    if current == "RECOVERY":
        if target != "NORMAL" or s["stable"] >= 2:
            change(s, target)
        else:
            s["stable"] += 1
    elif modes.index(target) > modes.index(current):
        change(s, target)
    elif (
        current != target
        and r["score"] <= cfg["thresholds"][modes.index(current) - 1] - 3
    ):
        s["stable"] += 1
        if s["stable"] >= 3:
            change(s, "RECOVERY" if target == "NORMAL" else target)
    else:
        s["stable"] = 0


def telemetry(s):
    i = modes.index(s["mode"])
    s.update(
        power=[182, 190, 115, 62, 140][i],
        payload=["Active", "Standby ready", "Limited", "Disabled", "Diagnostics"][i],
        link="Essential" if i == 3 else "Online",
        panels="Folded" if i == 3 else "Deployed",
        monitor=["Standard", "Enhanced", "Diagnostic", "Emergency", "Diagnostic"][i],
    )
    s["temp"] = round(s["temp"] + ([24, 26, 20, 16, 22][i] - s["temp"]) * 0.1, 2)
    s["charge"] = round(max(0, min(100, s["charge"] + (0.03 if i != 3 else -0.05))), 2)
