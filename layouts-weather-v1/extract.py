"""Collect the measured pieces from local files. No network access."""

import sys, json
from scipy.spatial import cKDTree
import fast_simplification as fast
from src.geometry import decode, spin
from pathlib import Path
import numpy as np

src = Path(sys.argv[1])
parts = {}
for file, keys in [
    ("water", ["small", "jar", "rock", "date", "reeds"]),
    ("portrait", ["column", "olive"]),
]:
    with np.load(src / (file + ".npz")) as f:
        for k in keys:
            for key in [k + "_v", k + "_f"]:
                parts[key] = f[key]


def take(key, file, name, origin):
    vs = []
    fs = []
    offset = 0
    for _, _, v, f in decode(src / file, only=[name]):
        vs.append(v)
        fs.append(f + offset)
        offset += len(v)
    v = np.vstack(vs)
    v[:, :3] -= origin
    parts[key + "_v"] = v.astype("f")
    parts[key + "_f"] = np.vstack(fs).astype("i")


take("bare", "snow.glb", "winter-bare-1", [-4.235, 3.9, -2.376])
take("fir", "snow.glb", "winter-fir-1", [-3.08, 8.69, -2.3])
take("pine", "via.glb", "umbrella-pine-2", [-7.266, 24.876, 0])
take("dry", "wild.glb", "botany-dry_grass-1", [-3.463, 19.109, 1.519])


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


for name, k in [("tomb", "wool"), ("storm", "linen")]:
    d = json.loads((src / (name + ".json")).read_text())
    p = d["foot"]
    yaw = next(a["yaw_deg"] for a in d["items"] if a["name"].startswith("robe."))
    units = list(decode(src / (name + ".glb")))
    # +X is the wearer's facing direction.
    store(k, [(v, f) for n, m, v, f in units if n.startswith(("Body.", "robe."))], p, 90 - yaw, cap=9720)
np.savez_compressed("kit/pieces.npz", **parts)
