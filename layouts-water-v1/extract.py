"""Prepare small, replaceable studies from local GLBs. See 資料.md for versions."""

import sys
from pathlib import Path
import json
import numpy as np
from scipy.spatial import cKDTree
import fast_simplification as fast
from src.geometry import decode, spin

src = Path(sys.argv[1])
parts = {}


def store(key, bits, origin=(0, 0, 0), yaw=0, cap=100000):
    vs = []
    fs = []
    off = 0
    for v, f in bits:
        vs.append(v)
        fs.append(f + off)
        off += len(v)
    v = np.vstack(vs).astype("f")
    f = np.vstack(fs).astype("i")
    v[:, :3] = (v[:, :3] - origin) @ spin(yaw)
    v[:, 3:6] = v[:, 3:6] @ spin(yaw)
    if len(f) > cap:
        # Keep normals and colour from the nearest source sample.
        _, i, t = np.unique(np.round(v[:, :3], 5), return_index=True, return_inverse=True, axis=0)
        tri = t[f]
        tri = tri[(np.diff(np.sort(tri, axis=1), axis=1) > 0).all(1)]
        x, f = fast.simplify(v[i, :3].astype(float), tri.astype("i"), target_count=cap, agg=5)
        new = v[cKDTree(v[:, :3]).query(x)[1]].copy()
        new[:, :3] = np.clip(x, v[:, :3].min(0), v[:, :3].max(0))
        v = new
    if key in ("linen", "wool", "brother"):
        v[:, 2] -= v[:, 2].min()
    parts[key + "_v"] = v.astype("f")
    parts[key + "_f"] = f.astype("i")
    print(key, len(f), v[:, :3].min(0).round(3), v[:, :3].max(0).round(3), flush=True)


def pick(file, only):
    return [(v, f) for n, m, v, f in decode(src / file, only=only)]


for k, g in [("jar", "04"), ("bundle", "27")]:
    store(k, pick(g + ".glb", None))


def planked(file, names):
    out = []
    for name, mat, v, f in decode(src / file, only=names):
        if name not in (
            "lining",
            "wale",
            "mast",
            "stay",
            "keel",
            "shrouds",
            "stem",
            "pins",
            "yard",
            "sheet",
            "lifts",
            "edge",
            "sail",
        ):
            out.append((v, f))
            continue
        # The inner skin has no thickness. Add a 13mm exterior with joined rims.
        _, idx, remap = np.unique(np.round(v[:, :3], 6), axis=0, return_index=True, return_inverse=True)
        f = remap[f]
        v = v[idx]
        n = len(v)
        outer = v.copy()
        outer[:, :3] -= v[:, 3:6] * (0.013 if name == "lining" else 0.00135)
        outer[:, 3:6] *= -1
        edge = np.concatenate((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]))
        _, i, count = np.unique(np.sort(edge, axis=1), axis=0, return_index=True, return_counts=True)
        a, b = edge[i[count % 2 == 1]].T
        out.append(
            (
                np.vstack((v, outer)),
                np.vstack((f, f[:, ::-1] + n, np.c_[b, a, b + n], np.c_[a, a + n, b + n])),
            )
        )
    return out


store(
    "small",
    planked(
        "lake.glb",
        [
            "lining",
            "wale",
            "keel",
            "stem",
            "deck",
            "thwarts",
            "transom",
            "pins",
            "stowed-oars",
            "oar-blade",
            "creel",
        ],
    ),
)
store(
    "sail",
    planked(
        "trader.glb",
        [
            "lining",
            "wale",
            "keel",
            "stem",
            "mast",
            "deck",
            "shrouds",
            "stay",
            "yard",
            "sail",
            "edge",
            "horse-stem",
            "lifts",
            "sheet",
            "deadeyes",
            "brails",
            "reef-points",
        ],
    ),
)
store("well", pick("spring.glb", ["empty-well"]), [3.849, 7.735, 0], cap=3600)
store("date", pick("spring.glb", ["botany-palm-1"]), [-12.05, 20.66, 0])
store("reeds", pick("spring.glb", ["botany-reed-1"]), [-2.875, 12.86, 0])
store("bridge", pick("bridge.glb", ["bridge.spans", "Paving"]), [0, 13, 0], -90, cap=10400)
store("rock", pick("hand.glb", ["hand"]), cap=360)
for name, k in [("tomb", "wool"), ("storm", "linen"), ("candle", "brother")]:
    d = json.loads((src / (name + ".json")).read_text())
    p = d["foot"]
    yaw = next(a["yaw_deg"] for a in d["items"] if a["name"].startswith("robe."))
    units = list(decode(src / (name + ".glb")))
    # +X is the wearer's facing direction.
    store(k, [(v, f) for n, m, v, f in units if n.startswith(("Body.", "robe."))], p, 90 - yaw, cap=2320)
np.savez_compressed("kit/pieces.npz", **parts)
