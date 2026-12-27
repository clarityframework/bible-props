"""Faceted parent solid shared with the weathered mesh. All dimensions ours in
metres, 2026-12-27. Visual fracture references (CC0, accessed 2026-12-27):
https://commons.wikimedia.org/?curid=130445361, 200651333, 60417716, 66201832.
Run the solid with the repository bench. The mesh needs only the plane table.
"""

import numpy as np
from scipy.spatial import ConvexHull, HalfspaceIntersection

KNOBS = {"kind": "chalk", "width": 0.152, "seed": 37}
WIDEST = {"width": (0.067, 0.23)}
TRY = [
    {"kind": "basalt", "width": 0.126},
    {"kind": "granite", "seed": 324},
    {"kind": "alpine", "width": 0.088},
]
STUFF = {"rock": ("stone", None)}
RATIOS = {
    "chalk": (1, 0.846, 0.58),
    "basalt": (1, 0.841, 0.96),
    "granite": (1, 0.777, 0.735),
    "alpine": (1, 0.65, 0.91),
}


def planes(kind, seed):
    rng = np.random.default_rng(seed)
    A = [np.eye(3)[2], -np.eye(3)[2]]
    n = {"chalk": 5, "basalt": 6, "granite": 5, "alpine": 5}[kind]
    start = rng.uniform(0.1, 0.95)
    for i in range(n):
        a = start + 2 * np.pi * (i + rng.uniform(-0.116, 0.116)) / n
        v = rng.uniform(-0.34, 0.34) * (0.23 if kind == "basalt" else 1.0)
        A.append(np.array([np.cos(a), np.sin(a), v]) * rng.uniform(0.95, 1.22))
    for i in range({"chalk": 9, "basalt": 6, "granite": 13, "alpine": 9}[kind]):
        a = rng.normal(size=3)
        a[2] = rng.uniform(0.47, 1.15) * (-1 if i % 3 == 0 else 1)
        A.append(
            a
            / np.linalg.norm(a)
            * rng.uniform(0.81, 1.34)
            * (0.855 if kind == "basalt" else 1)
        )
    return np.array(A)


def hull(kind, seed):
    a = planes(kind, seed)
    return HalfspaceIntersection(
        np.column_stack([a, -np.ones(len(a))]), np.zeros(3)
    ).intersections


def form(**kwargs):
    from build123d import Face, Shell, Solid, Wire
    from work import Work, within

    k = {**KNOBS, **kwargs}
    within(k, WIDEST)
    p = hull(k["kind"], k["seed"])
    p = (p - p.min(0)) / np.ptp(p, axis=0) * np.asarray(RATIOS[k["kind"]]) * k["width"]
    p[:, :2] -= p[:, :2].mean(0)
    h = ConvexHull(p)
    faces = []
    for f, v in zip(h.simplices, h.equations, strict=True):
        tri = p[f]
        if np.dot(np.cross(tri[1] - tri[0], tri[2] - tri[0]), v[:3]) < 0:
            tri = tri[::-1]
        faces.append(Face(Wire.make_polygon(tri.tolist(), close=True)))
    w = Work()
    w.solid("fieldstone", Solid(Shell(faces)), (0, 0, 1), role="rock", worn=0.35)
    return w.done()
