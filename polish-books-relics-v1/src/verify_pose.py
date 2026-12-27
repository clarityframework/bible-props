"""Check the source wrist and finger centres after mounting the forearm."""

import os, sys
from pathlib import Path
import numpy as np
from mesh import ROOT, unit
from readback import decode

sys.path.append(os.environ["HAND"])
from export import scene
from kin import palm

m = scene("write")
with np.load(Path(os.environ["HAND"]) / "motion/write.npz", allow_pickle=False) as d:
    p = d["p"][34]
    r = d["r"][34]
axis = r[35] @ palm(1, m.m.b)[1]
v = axis.T @ unit(p[35] - p[34])
side = np.degrees(abs(np.arcsin(v[1])))
flex = np.degrees(abs(np.arctan2(v[0], v[2])))
print("wrist deviation, flexion", side, flex)
assert side <= 25 and flex <= 60
pts = p[36:56].reshape(5, 4, 3)


def bends(x):
    q = unit(np.diff(x, axis=1))
    return np.degrees(np.arccos(np.clip(np.sum(q[:, 1:] * q[:, :-1], axis=-1), -1, 1)))


print("source digit turns, degrees", bends(pts).round(3))
for job in ("book", "tablet", "seal"):
    nodes = decode(ROOT / "models" / (job + ".glb"), library=True)[0]
    rings = []
    for i in range(36, 56):
        q = nodes[f"Actor_L_Body_{i}"]["Body"][0][:, :3].reshape(-1, 28, 3)
        a = q[7 if i % 4 == 0 else 0]
        rings.append((a[:14] + a[14:]).mean(0) * 0.5)
    mounted = np.array(rings).reshape(5, 4, 3)
    offset = np.linalg.norm(np.diff(mounted, axis=1), axis=2) - np.linalg.norm(
        np.diff(pts, axis=1), axis=2
    )
    err = np.max(np.abs(offset)) * 1000
    print(job, "mm", round(err, 4), "turn degrees", bends(mounted).round(3))
    assert (
        err < 0.7
        and bends(mounted).max() < 60
        and np.max(abs(bends(mounted) - bends(pts))) < 4
    )
