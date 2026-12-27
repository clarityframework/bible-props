"""Cross-sections, curved ridges and shared castings. Z up until export."""

from functools import lru_cache
from math import pi
import numpy as np
from scipy.interpolate import PchipInterpolator
from mesh import Model, Piece, V, X, Y, Z, unit, frame, signed_pow
from stone import SURF

SURF.update(
    {
        "alabaster": ("c3b6a0", 0.805, 1.49),
        "cut-stone": ("938873", 0.86, 1.21),
        "pearl": ("dbccb2", 0.78, 1.35),
        "chisel": ("706754", 0.84, 1.37),
    }
)


class Mould(Model):
    def __init__(self, key):
        super().__init__(key)
        self.shade = 1.0
        self.fixed = []

    def add(self, p, f, m, n=None):
        super().add(p, f, m, n)
        self.parts[-1].tint = self.shade

    def close(self, p, m):
        n = p.shape[1] - 1
        fs = V([[n, j, (j + 1) % n] for j in range(n)])
        for j in [0, -1]:
            ring = p[j, :n]
            self.add(np.vstack([ring, ring.mean(0)]), fs if j < 0 else fs[:, ::-1], m)

    def shape(self, axis, rows, m, n=24, k=2, power=0.9, carving=None):
        # Longitudinal coordinate, two lateral offsets and two radii.
        a = V(rows, float)
        s = a[:, 0]
        h = np.linspace(0, len(s) - 1, (len(s) - 1) * k + 1)
        d = np.interp(h, np.arange(len(s)), s)
        u, v, b, c = PchipInterpolator(s, a[:, 1:], axis=0)(d).T[:, :, None]
        t = np.linspace(0, 2 * pi, n + 1)[None, :]
        R = np.roll(np.eye(3), -axis, axis=0)
        x = u + b * signed_pow(np.cos(t), power)
        y = v + c * signed_pow(np.sin(t), power)
        p = d[:, None, None] * R[0] + x[..., None] * R[1] + y[..., None] * R[2]
        if carving:
            p = carving(p, t, d)
        self.panel(p, m, True)
        self.close(p, m)

    def detail(self, rows, m, n=10, k=3, aim=None):
        # Parallel-transported, non-circular cross-sections.
        a = V(rows, float)
        t = np.linspace(0, len(a) - 1, (len(a) - 1) * k + 1)
        curve = PchipInterpolator(np.arange(len(a)), a, axis=0)(t)
        p = curve[:, :3]
        d = unit(np.gradient(p, axis=0))
        l = V(aim) if aim is not None else frame(d[0])[:, 0]
        side = []
        for v in d:
            l = l - v * np.dot(l, v)
            l = unit(l) if np.linalg.norm(l) > 0.001 else frame(v)[:, 0]
            side.append(l)
        side = V(side)
        up = np.cross(d, side)
        ang = np.linspace(0, 2 * pi, n + 1)[None, :, None]
        b = curve[:, 3, None, None]
        c = curve[:, -1, None, None]
        atlas = (
            p[:, None] + b * side[:, None] * np.cos(ang) + c * up[:, None] * np.sin(ang)
        )
        self.panel(atlas, m, True)
        self.close(atlas, m)

    def mirror(self, start, axis):
        sign = np.ones(3)
        sign[axis] = -1
        for q in self.parts[start:].copy():
            self.add(q.p * sign, q.f[:, ::-1], q.mat, q.n * sign)
            self.parts[-1].tint = q.tint

    def combine(self):
        # Preserve separate pieces of different material and tint.
        merged = {}
        for q in self.parts:
            merged.setdefault((q.mat, q.tint), []).append(q)
        self.parts = []
        for (m, tint), parts in merged.items():
            offsets = np.cumsum([0] + [len(p.p) for p in parts[:-1]])
            self.add(
                np.concatenate([p.p for p in parts]),
                np.concatenate([p.f + off for p, off in zip(parts, offsets)]),
                m,
                np.concatenate([p.n for p in parts]),
            )
            self.parts[-1].tint = tint
        return self


def place(s, shape, group, c, R=None, scale=1):
    R = np.eye(3) if R is None else V(R)
    M = R * scale
    # Store one mesh in the GLB. The ray tracer and dimensional tests see all copies.
    if not hasattr(s, "castings"):
        s.castings = {}
    base, instances = s.castings.setdefault(shape.root, (shape, []))
    if base is not shape:
        raise ValueError("duplicate prototype " + shape.root)
    instances.append((group, V(c, float), M))
    normal = np.linalg.inv(M)
    for q in shape.parts:
        p = Piece(
            group,
            q.mat,
            V(q.p @ M.T + c, "f"),
            V(unit(q.n @ normal), "f"),
            q.f if np.linalg.det(R) > 0 else q.f[:, ::-1],
        )
        p.tint = q.tint
        p.cast = shape.root
        if hasattr(q, "uv"):
            p.uv = q.uv
        s.parts.append(p)
