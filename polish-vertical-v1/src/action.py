"""Retiming original wheel keys and the fully lit interval of one taper."""

import json, struct
import numpy as np
from .burn import weights


def keys(source, rev):
    b = source.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    doc = json.loads(b[20 : 20 + n])
    buf = memoryview(b)[28 + n :]

    def arr(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(buf[v.get("byteOffset", 0) :][: v["byteLength"]], "<f").reshape(
            a["count"], -1
        )

    out = {}
    seq = next(a for a in doc["animations"] if a["name"] == "Dawn")
    sample = np.linspace(0, 4, 120)
    if rev >= 3:
        # The source holds the last pose for one frame. Ease out over 24 frames.
        i = 95
        u = np.arange(25) / 24
        a = sample[i]
        sample[i:] = a + (95 / 24 - a) * u * u * (3 - 2 * u) + (4 - a) * u * (1 - u) ** 2
    for ch in seq["channels"]:
        s = seq["samplers"][ch["sampler"]]
        t = arr(s["input"]).ravel()
        x = arr(s["output"])
        out[ch["target"]["path"]] = np.array([np.interp(sample, t, r) for r in x.T]).T
    out["rotation"] /= np.linalg.norm(out["rotation"], axis=1)[:, None]
    return {k: v.tolist() for k, v in out.items()}


def flicker(p, rev):
    t = np.linspace(1.73, 3.16, 120)
    bend = np.array([weights(i)[2] for i in t])
    a = 0.037 * np.sin(t * 11.4) - 0.41 * bend
    stretch = np.array([np.ones(120), 1 - 0.33 * bend, np.ones(120)]).T
    if rev >= 3:
        a = a * 1.76
        stretch[:, 1] = 1 - 0.57 * bend
    spin = np.array([np.zeros(120), np.zeros(120), np.sin(a / 2), np.cos(a / 2)]).T
    return dict(
        scale=stretch.tolist(),
        rotation=spin.tolist(),
        translation=np.tile([p[0], p[2], -p[1]], (120, 1)).tolist(),
    )


def animate(doc, acc, motion):
    i = next(i for i, q in enumerate(doc["nodes"]) if q["name"].startswith(("Wheel.", "Flame.")))
    sampler = []
    channel = []
    t = acc(np.arange(120) / 24, 5126, True, True)
    for k, x in motion.items():
        doc["nodes"][i][k] = x[0]
        if np.ptp(np.array(x), axis=0).max() < 1e-10:
            continue
        channel.append(dict(sampler=len(sampler), target=dict(node=i, path=k)))
        sampler.append(dict(input=t, output=acc(np.array(x), 5126, False, True)))
    doc["animations"] = [
        dict(
            name="Dawn" if doc["nodes"][i]["name"].startswith("Wheel") else "Wick",
            samplers=sampler,
            channels=channel,
        )
    ]
