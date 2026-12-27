"""Build small, dressed and posed stand-ins using local deliveries only."""

from pathlib import Path
import sys
import numpy as np
import fast_simplification as fast
from scipy.spatial import cKDTree
from dress.motions import actor, pose
from dress.run import frame_parts
from dress.wrap import veil
from dress.cut import pattern, N, BAND, SKIRT
from dress.check import triangles
from dress.art import skin, attributes
from src.geometry import unit

src = Path(sys.argv[1])
parts = {}
for file, keys in [
    ("skies", ["small", "jar", "rock", "date", "reeds", "olive", "column", "dry", "pine", "linen"]),
    ("portrait", ["entry", "wheel", "lamp", "flame", "spool", "table", "sail", "well"]),
]:
    with np.load(src / (file + ".npz"), allow_pickle=False) as f:
        for k in keys:
            for key in [k + "_v", k + "_f"]:
                parts[key] = f[key]


def bend(p, origin, axis, radians):
    x, y = axis
    a, b = p[:, x] - origin[0], p[:, y] - origin[1]
    c, s = np.cos(radians), np.sin(radians)
    p[:, x] = a * c - b * s + origin[0]
    p[:, y] = a * s + b * c + origin[1]


def store(key, role, action, frame=0):
    m = pose(actor(role), action, frame)
    if action == "kneel":
        # The short-cut skirt is the supported kneeling cut.
        m.role = "worker"
        outfit = frame_parts(m)
        m.role = "woman"
        v, f, t = veil(m)
        outfit["hood"] = (v * m.scale, f, t)
    else:
        outfit = frame_parts(m)
        if key == "bearer":
            m.reach = 0
            v, f, t = veil(m)
            outfit["hood"] = (v * m.scale, f, t)
    vs = []
    fs = []
    off = 0
    for name, part in outfit.items():
        v, q, t = part
        colors = skin(m.w).copy() if name == "body" else attributes(role, name, part)[0]
        p = v[:, [2, 0, 1]].astype(float)
        f = triangles(q).astype(np.int32)
        if name == "body":
            colors[p[:, 2] < 0.072] *= [0.24, 0.19, 0.145]
            # Retain only the exposed ends and head of the dressed silhouette.
            zone = (
                (p[:, 2] > 0.82 * p[:, 2].max())
                | (p[:, 2] < (0.333 if role == "child" else 0.165))
                | np.isin(m.w.labels, np.r_[10:32, 34:56])
            )
            if key in ("royal", "bearer", "wait", "sage"):
                # Preserve the load path from waist to ankle in wide skirts.
                colors[~zone] = [0.099, 0.065, 0.041]
            else:
                f = f[zone[f].any(1)]
        if key == "glean":
            k = np.clip((p[:, 2] - 0.343) / 0.244, 0, 1)
            k = np.maximum(
                k, np.clip((abs(p[:, 1]) - 0.234) * 14, 0, 1) * np.clip((p[:, 2] - 0.29) / 0.071, 0, 1)
            )
            bend(p, (-0.097, 0.45), (0, 2), -0.61 * k)
        if key == "young" and name in ("body", "robe"):
            weight = np.clip((1.265 - p[:, 2]) / 0.195, 0, 1) * np.clip((-p[:, 1] - 0.131) * 16, 0, 1)
            weight *= np.clip((p[:, 2] - 0.55) / 0.08, 0, 1)
            if name == "body":
                weight *= np.isin(m.w.labels, np.arange(10, 32))
            else:
                weight *= pattern()[1] >= N * (BAND + SKIRT + 1)
            bend(p, (-0.144, 1.207), (1, 2), -0.471 * weight)
        if key == "wait":
            if name == "robe":
                colors[:] = [0.316, 0.109, 0.039]
            if name == "hood":
                colors[:] = [0.489, 0.464, 0.399]
            bend(p, (0, 1.371), (0, 2), -0.144 * np.clip((p[:, 2] - 1.25) * 6.55, 0, 1))
        if key == "kneel":
            if name == "robe":
                colors[:] = [0.25, 0.082, 0.038]
        if key == "glean" and name == "robe":
            colors[:] = [0.146, 0.213, 0.216]
        if name == "robe" and key == "bearer":
            colors[:] = [0.203, 0.047, 0.062]
        cap = dict(body=3246, robe=3160, hood=1392, mantle=1268, belt=218, tail=228)[name]
        ids, a = np.unique(f, return_inverse=True)
        pts = p[ids]
        faces = a.reshape(-1, 3).astype("i")
        if len(faces) > cap:
            pts, faces = fast.simplify(pts, faces, target_count=cap, agg=5)
        pts = np.clip(pts, p[ids].min(0), p[ids].max(0))
        A, B, C = pts[faces].transpose(1, 0, 2)
        normal = np.zeros_like(pts)
        for j in range(3):
            np.add.at(normal, faces[:, j], unit(np.cross(B - A, C - A)))
        dye = colors[cKDTree(p).query(pts)[1]]
        vs.append(np.c_[pts, unit(normal), dye])
        fs.append(faces + off)
        off += len(pts)
    v = np.vstack(vs).astype("f")
    v[:, 2] -= v[:, 2].min()
    f = np.vstack(fs).astype("i")
    parts[key + "_v"] = v
    parts[key + "_f"] = f
    print(key, len(v), np.round(v[:, :3].min(0), 3), np.round(v[:, :3].max(0), 3), flush=True)


for args in [
    ("veil", "woman", "stand"),
    ("traveler", "woman", "walk"),
    ("kneel", "woman", "kneel", 71),
    ("glean", "woman", "kneel", 71),
    ("bearer", "woman", "adjust", 12),
    ("wait", "woman", "stand"),
    ("young", "child", "stand"),
    ("sage", "elder", "stand"),
    ("royal", "noble", "stand"),
]:
    store(*args)
np.savez_compressed("kit/pieces.npz", **parts)
