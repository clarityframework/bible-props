"""Optional re-extraction. Argument is the seated-cloth-v1 component folder."""

import sys, os, json
from pathlib import Path
from scipy.spatial import cKDTree
import fast_simplification as fs
import numpy as np

dest = Path("sources/figures").resolve()
src = Path(sys.argv[1]).resolve()
os.chdir(src)
sys.path.insert(0, str(src))
from tracks import play
from dress import outfit

for i, setting in enumerate(
    [("elder", "lean"), ("man", "regular"), ("man", "broad"), ("elder", "regular")]
):
    parts = play(1, 0) if i == 0 else outfit("first", "chair", *setting)[0]
    seat = [m for m in parts if m.group == "seat"][0].p
    h = float(seat[:, 1].max())
    origin = -float((seat[:, 2].min() + seat[:, 2].max()) / 2)
    out = {}
    for m in parts:
        if m.group == "seat":
            continue
        group = {"skin": "body", "cloth": "robe", "mantle": "mantle", "hair": m.name.lower()}[m.group]
        p = m.p.copy()
        f = m.f.copy()
        count = min({"skin": 5600, "cloth": 4350, "mantle": 1870, "hair": 1340}[m.group], len(f))
        q, g = fs.simplify(p, f, target_count=count)
        c = m.c[cKDTree(p).query(q)[1]]
        # Settle the sitting bones at 44 cm. Preserve the original vertical distances above the seat.
        q[:, 1] += (0.44 - h) * np.minimum(1, q[:, 1] / h)
        q[:, 2] += origin
        q = q[:, [0, 2, 1]] * [1, -1, 1]
        group = "hair2" if group == "locks" else group
        print(i, group, h, len(g), q.min(0).round(3), q.max(0).round(3), c.mean(0).round(3))
        out[group + "_p"] = q.astype("f")
        out[group + "_f"] = g.astype("i")
        out[group + "_c"] = c.astype("f")
    np.savez_compressed(dest / f"seat{i}.npz", **out)
