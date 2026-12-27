"""Small geometry vocabulary. Positions are in metres with Z vertical."""

import numpy as np
from scipy.spatial.transform import Rotation

from parts import Part, Surface, unit, yaw

A = np.asarray
IDENTITY = np.eye(3)
X, Y, Z = IDENTITY


def frame(axis):
    d = unit(axis)
    a = unit(np.cross(d, Y if abs(d[1]) < 0.9 else Z))
    return np.stack([a, np.cross(d, a), d], 1)


def strip(k, m, closed=True):
    i = np.arange(k * m).reshape(k, m)[:-1]
    j = np.roll(i, -1, axis=1)
    if not closed:
        i = i[:, :-1]
        j = j[:, :-1]
    return np.concatenate(
        [np.stack(q, -1).reshape(-1, 3) for q in [(i, j, j + m), (i, j + m, i + m)]]
    )


class Form:
    def __init__(self, label="pigment", rough=0.74, glow=0):
        self.v = []
        self.f = []
        self.n = 0
        self.label = label
        self.mat = Surface(label, rough=rough, glow=glow)

    def add(self, p, f, color, norm=None):
        p = A(p).reshape(-1, 3)
        f = A(f).reshape(-1, 3)
        v = np.zeros((len(p), 15), "f")
        v[:, :3] = p
        if norm is None:
            q = p[f]
            a = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            norm = np.zeros_like(p, dtype=float)
            for j in range(3):
                np.add.at(norm, f[:, j], a)
        v[:, 3:6] = unit(A(norm).reshape(-1, 3))
        v[:, 8:11] = A(color).reshape(-1, 3)
        self.v.append(v)
        self.f.append(f + self.n)
        self.n += len(p)

    def rings(self, points, c, cap=True):
        k, m, _ = points.shape
        f = strip(k, m)
        if cap:
            i = np.arange(1, m - 1)
            t = np.stack([0 * i, i, i + 1], 1)
            f = np.vstack([f, t[:, ::-1], t + (k - 1) * m])
        self.add(points, f, c)

    def oval(self, p, r, c, n=12, k=7, R=None):
        v = np.linspace(-1.548, 1.548, k)[:, None]
        u = np.arange(n) * np.pi * 2 / n
        a = np.stack(
            np.broadcast_arrays(
                np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)
            ),
            2,
        )
        t = a * r
        self.rings((t if R is None else t @ R.T) + p, c)

    def rod(self, a, b, r, c, n=8, end=None):
        a, b = A(a), A(b)
        t = np.arange(n) * np.pi * 2 / n
        uv = np.stack([np.cos(t), np.sin(t)], 1) @ frame(b - a)[:, :2].T
        self.rings(np.stack([a + r * uv, b + (r if end is None else end) * uv]), c)

    def plank(self, p, size, c, R=IDENTITY):
        p = A(p)
        for i in range(3):
            d, e, g = np.roll(np.eye(3), i, axis=0)
            for sign in [-1, 1]:
                v = (
                    A(
                        [
                            d * sign + a * e + b * g
                            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                        ]
                    )
                    * size
                    * 0.5
                )
                self.add(p + (v[::sign] @ R.T), [[0, 1, 2], [0, 2, 3]], c)

    def part(self, name):
        f = np.vstack(self.f).astype("i")
        return Part(
            name,
            np.vstack(self.v),
            np.column_stack([f, np.zeros(len(f), "i")]),
            [self.mat],
            {self.label: (0, len(f))},
            [],
        )


def support(p, x, y, zmin=-0.5, zmax=3.0):
    t = p.pos[p.f[:, :3]]
    t = t[(t[:, :, 2].min(1) <= zmax) & (t[:, :, 2].max(1) >= zmin)]
    t = t[((t[:, :, :2].min(1) <= [x, y]) & (t[:, :, :2].max(1) >= [x, y])).all(1)]
    a, b, c = t.transpose(1, 0, 2)
    d = b - a
    e = c - a
    f = A([x, y]) - a[:, :2]
    det = d[:, 0] * e[:, 1] - e[:, 0] * d[:, 1]
    det[abs(det) < 1e-10] = np.nan
    u = (f[:, 0] * e[:, 1] - f[:, 1] * e[:, 0]) / det
    v = (f[:, 1] * d[:, 0] - f[:, 0] * d[:, 1]) / det
    z = a[:, 2] + d[:, 2] * u + e[:, 2] * v
    z = z[(u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.00001) & (z >= zmin) & (z <= zmax)]
    if not len(z):
        raise ValueError((x, y, zmin, zmax))
    return float(z.max())


def transform(p, R, base=0, s=1):
    p.pos[:] = (p.pos * s) @ R.T + base
    for j in (3, 11):
        p.v[:, j : j + 3] = p.v[:, j : j + 3] @ R.T
    return p


class Scene:
    def __init__(self, eye, look, lens, sun, light):
        self.eye = A(eye)
        self.look = A(look)
        self.row = {"lens": lens, "sun": unit(sun).tolist(), "light": light}
        self.lamps = []
        self.parts = {}
        self.joints = {}
        self.motion = {}
        self.layout = {}
        self.people = []
        self.feet = []

    def put(self, name, shape, at=(0, 0, 0), angle=0, scale=1, source=None):
        p = shape.part(name) if isinstance(shape, Form) else shape
        transform(p, yaw(angle), at, scale)
        assert name not in self.parts
        self.parts[name] = p
        self.layout[name] = {
            "at": list(at),
            "yaw_deg": angle,
            "scale": scale,
            "source": source or "generated",
            "bounds": p.bounds.tolist(),
        }
        return p

    def animate(self, name, pivot, angles, axis="x", stretch=None):
        t = np.linspace(0, 5, 121)
        M = Rotation.from_euler(axis, angles(t)[:, None], degrees=True).as_matrix()
        S = np.ones((len(t), 3))
        if stretch is not None:
            S[:, 2] = stretch(t)
        self.motion[name] = (t, pivot - np.einsum("nij,nj->ni", M, pivot * S), M, S)

    def at(self, k):
        self.seconds = k / 24
        for name, (_, tr, rot, scale) in self.motion.items():
            p = self.parts[name]
            if not hasattr(p, "rest"):
                p.rest = p.v.copy()
            p.pos[:] = p.rest[:, :3] * scale[k] @ rot[k].T + tr[k]
            p.v[:, 3:6] = unit(p.rest[:, 3:6] / scale[k] @ rot[k].T)


def thicken(part, names, depth, down=False):
    """Duplicate the reverse skin. Stitch matching perimeter pairs per material."""
    out = []
    idx = 0
    for key, (i, j) in list(part.nodes.items()):
        old = part.f[i:j]
        batches = []
        if key not in names:
            batches.append(old)
        else:
            for mat in np.unique(old[:, 3]):
                f = old[old[:, 3] == mat, :3]
                q, original, w = np.unique(
                    part.pos[f.ravel()], axis=0, return_index=True, return_inverse=True
                )
                w = w.reshape(-1, 3)
                rim = w[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
                _, first, n = np.unique(
                    np.sort(rim, axis=1), axis=0, return_index=True, return_counts=True
                )
                edge = rim[first[n % 2 == 1]]
                rev = part.v[f.ravel()[original]].copy()
                if down:
                    rev[:, 2] -= depth
                else:
                    normals = np.zeros_like(q)
                    np.add.at(normals, w.ravel(), part.v[f.ravel(), 3:6])
                    normals = unit(normals)
                    bad = np.linalg.norm(normals, axis=1) < 0.99
                    normals[bad] = Z
                    rev[:, :3] -= depth * normals
                rev[:, 3:6] *= -1
                new = len(part.v)
                part.v = np.vstack([part.v, rev])
                a, b = f.ravel()[original][edge].T
                c, d = (edge + new).T
                faces = np.vstack(
                    [
                        f,
                        w[:, ::-1] + new,
                        np.stack([b, a, c], 1),
                        np.stack([c, d, b], 1),
                    ]
                )
                batches.append(
                    np.column_stack([faces, np.full(len(faces), mat)]).astype("i")
                )
        group = np.vstack(batches)
        part.nodes[key] = (idx, idx + len(group))
        idx += len(group)
        out.append(group)
    part.f = np.vstack(out)
