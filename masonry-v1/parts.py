"""Read ready-to-place panels in metres. The nominal front is y=0, left foot at origin."""

from pathlib import Path
from recipes import configs
from readback import load
import numpy as np


def ground(x, y):
    return 0.0


def wall(name="basalt_rubble", lod="near"):
    if name not in configs or lod not in ("near", "far"):
        raise ValueError(name)
    c = configs[name]
    p = Path(__file__).resolve().parent / "models" / (name + ("_far" if lod == "far" else "") + ".glb")
    _, mesh = load(p)
    xyz = np.vstack([v[:, :3] for v, _ in mesh])
    return dict(
        file=p,
        mesh=mesh,
        ground=ground,
        size_m=np.ptp(xyz, axis=0).round(6).tolist(),
        stand=[[0.68, -0.36, 90], [c.w - 0.68, -0.36, 90]],
        clear_m=0.32,
        sun=[0.92, -0.32, 0.42],
    )
