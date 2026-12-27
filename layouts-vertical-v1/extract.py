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


old = np.load(src / "pieces.npz", allow_pickle=False)
for k in ["linen", "wool", "brother", "sail", "date", "jar", "rock", "well"]:
    for field in ["_v", "_f"]:
        parts[k + field] = old[k + field]

store(
    "entry",
    pick(
        "gate.glb",
        [
            "Stud",
            "Battered tower",
            "Strings",
            "Tower crown",
            "Tower port",
            "Tower courses",
            "Tower corner",
            "Wall",
            "Battlement",
            "Merlon",
            "Threshold pier",
            "Gate leaves",
            "Strap",
            "Barrel entry",
            "Outer key blocks",
            "Spandrel",
            "Wall walk",
            "Parapet sill",
            "Entry crown",
        ],
    ),
    [-402, 473.5, 19],
)
store("column", pick("court.glb", ["Courtyard column-000"]), [-397.21, -249.18, 7.15])
store("wheel", pick("tomb.glb", ["Wheel.013"]), [0.15, -0.25, -0.1], 90)
store("olive", pick("tomb.glb", ["olive.027"]), [1.79, 3.41, 0])
store("lamp", pick("scribe.glb", ["Oil lamp"]), [0.815, 0.74, 0.77])
store("flame", pick("scribe.glb", ["Light"]), [0.815, 0.74, 0.77])
store("spool", pick("scribe.glb", ["Roll", "Cut edge"]), [-0.06, 0.75, 0.77])
store(
    "inkpot",
    pick("scribe.glb", ["Ceramics", "Vessel interior", "Reed", "Pen", "Nib"]),
    [0.8, 0.45, 0.77],
)
store("table", pick("scribe.glb", ["Tabletop", "Table legs", "Ring"]), [0, 0.48, 0])


def left_tower():
    for v, f in pick("bridge.glb", ["bridge.drum_tower"]):
        f = f[(v[f, 0].max(1) < 0)]
        if not len(f):
            continue
        a, b = np.unique(f.ravel(), return_inverse=True)
        yield v[a], b.reshape(-1, 3)


store("tower", left_tower(), [-5.49, 27.61, 0])
np.savez_compressed("kit/pieces.npz", **parts)
