"""Small geometry vocabulary. Positions are in metres with Z vertical."""

import numpy as np

from parts import Part, Surface, unit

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
