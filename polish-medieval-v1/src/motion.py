"""One walking cycle and a directional light. Metres in a right-handed Z-up frame."""

import numpy as np
from math import pi, sin, cos, sqrt

SPEED = 0.5896
BEAT = 16 / 24
STEP = BEAT * SPEED
LEAD = STEP * 0.5


def sunlight(t):
    a = (t - 2.5) * 0.019
    v = np.array([1.0, 0.165 + a, 0.584 + 0.52 * a])
    return v / np.linalg.norm(v)


def sunrot(t):
    x, y, z = sunlight(t)
    q = np.array([-z, x, 0, 1 - y])
    return (q / np.linalg.norm(q)).tolist()


def root(t):
    a = t / BEAT
    return np.array([-0.017 * sin(pi * a), t * SPEED, 0.016 * sin(pi * a) ** 2])


def foot(t, left):
    k = t / BEAT - int(left)
    n = np.floor(k / 2)
    s = np.clip((k - 2 * n - 0.056) / 0.888, 0, 1)
    u = s * s * s * (10 + s * (-15 + 6 * s))
    return np.array([0, 2 * STEP * (n + u), 0.059 * sin(pi * s) ** 2])


def reach(name, t):
    if name == "Point_000" or any(
        q in name
        for q in ("WalkerWax", "Candlestick", "WalkerFlame", "Walker_Right", "GripR")
    ):
        a = 0.042
    elif "Walker_Left" in name or "GripL" in name:
        a = -0.074
    else:
        a = 0.0
    if name.endswith(("Shoulder_joint", "Hip")):
        a = 0.0
    return np.array([0, a * cos(pi * t / BEAT), 0])


def delta(name, t):
    if "Walker" not in name and name != "Point_000":
        return np.zeros(3)
    if name.endswith(("BootR", "LegR", "BootL", "LegL", "Ankle", "Toe")):
        return foot(t, "Left" in name or name[-1] == "L")
    if name.endswith("Knee"):
        return (foot(t, "Left" in name) + root(t)) * 0.5
    return root(t) + reach(name, t)


def animate(doc, put, accessor, freeze):
    names = [n["name"] for n in doc["nodes"]]
    walk = "Hips_Walker" in names
    glass = "RoseGlass" in names
    if not (walk or glass):
        return
    if glass:
        if "KHR_lights_punctual" not in doc["extensionsUsed"]:
            doc["extensionsUsed"].append("KHR_lights_punctual")
        lights = doc.setdefault("extensions", {}).setdefault(
            "KHR_lights_punctual", dict(lights=[])
        )["lights"]
        idx = len(lights)
        lights.append(
            dict(
                name="South", type="directional", intensity=3.55, color=[1, 0.933, 0.82]
            )
        )
        doc["scenes"][0]["nodes"].append(
            put(
                "nodes",
                dict(
                    name="Sun",
                    rotation=sunrot(0),
                    extensions={"KHR_lights_punctual": dict(light=idx)},
                ),
            )
        )
    t = np.arange(121) / 24 if freeze is None else [freeze]
    if freeze is None:
        times = accessor(np.float32(t).reshape(-1, 1), True, True)
    streams = []
    channels = []
    for idx, n in enumerate(doc["nodes"]):
        k = n["name"]
        if k == "Sun":
            path = "rotation"
            seq = np.float32([sunrot(u) for u in t])
        elif walk and ("Walker" in k or k == "Point_000"):
            path = "translation"
            z = np.array([delta(k, u) for u in t])
            seq = np.float32(
                z[:, [0, 2, 1]] * [1, 1, -1] + n.get("translation", [0, 0, 0])
            )
        else:
            continue
        n[path] = seq[0].tolist()
        if freeze is None:
            channels.append(
                dict(sampler=len(streams), target=dict(node=idx, path=path))
            )
            streams.append(
                dict(
                    input=times,
                    output=accessor(seq, False, True),
                    interpolation="LINEAR",
                )
            )
    if freeze is None:
        doc["animations"] = [
            dict(
                name="Evening" if walk else "Daylight",
                channels=channels,
                samplers=streams,
            )
        ]
