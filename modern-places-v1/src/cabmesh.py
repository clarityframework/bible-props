"""Procedural surface helpers. Metres, +Z up and +Y forward."""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, sin

import numpy as np

V = np.asarray
X, Y, Z = np.eye(3)


def unit(x):
    return x / np.maximum(1e-12, np.linalg.norm(x, axis=-1, keepdims=True))


def rx(t):
    c, s = cos(t), sin(t)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(t):
    c, s = cos(t), sin(t)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(t):
    c, s = cos(t), sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def frame(z):
    z = unit(z)
    a = unit(np.cross(Y if abs(z[1]) < 0.9 else X, z))
    return np.stack((a, np.cross(z, a), z), axis=1)


def sat(a):
    return np.clip(a, 0, 1)


def cubic(t):
    return t * t * (3 - 2 * t)


def smooth(a, b, x):
    return cubic(sat((x - a) / (b - a)))


def mix(a, b, t):
    return a + (b - a) * t


def signed_pow(x, n):
    return np.sign(x) * np.abs(x) ** n


def rgb(h):
    return tuple(i / 255 for i in bytes.fromhex(h))


@dataclass(frozen=True)
class Mat:
    color: str
    rough: float = 0.76
    metal: float = 0
    mode: int = 0
    glow: float = 0
    tile: str = ""
    pitch: float = 1

    def tint(self, h):
        return Mat(
            h, self.rough, self.metal, self.mode, self.glow, self.tile, self.pitch
        )


def paint(h):
    return Mat(h, 0.31, 0.43, 1, 0, "coat", 0.63)


def alloy(h="999d9c", rough=0.28):
    return Mat(h, rough, 0.78, 2)


def lit(h="ffdaa4", amount=1):
    return Mat(h, 0.44, 0, 3, amount)


def cloth(h):
    return Mat(h, 0.93, 0, 4, 0, "weave", 0.21)


def cement(h):
    return Mat(h, 0.87, 0, 5, 0, "cast", 2.5)


rubber = Mat("292827", 0.88, 0, 6, 0, "cast", 0.24)
window = Mat("bdd1d6", 0.11, 0.08, 7)
shield = Mat("d8ebed", 0.12, 0.09, 8)
paving = Mat("555458", 0.81, 0.01, 9, 0, "grit", 3.8)
chalk = Mat("c9c7b4", 0.85, 0, 10, 0, "grit", 3.8)
leaf = Mat("516840", 0.8, 0, 11)
lamp = Mat("e8f6ff", 0.26, 0, 12, 7)
mirror = Mat("bbc7c9", 0.085, 0.91, 13)
screen = Mat("323f48", 0.21, 0.2, 14)
trim = Mat("22252a", 0.52, 0.05, 0, 0, "cast", 0.26)
chrome = alloy("dcdad0", 0.18)
black = Mat("121419", 0.58)


@lru_cache(None)
def faces(h, w):
    i = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel()
    return (
        np.stack((i, i + 1, i + w, i + w, i + 1, i + w + 1), 1)
        .reshape(-1, 3)
        .astype("i")
    )


def normals(p, f):
    n = np.zeros_like(p, dtype=float)
    a, b, c = p[f].transpose(1, 0, 2)
    v = np.cross(b - a, c - a)
    for k in range(3):
        np.add.at(n, f[:, k], v)
    return unit(n)


@dataclass
class Piece:
    node: str
    mat: Mat
    p: np.ndarray
    n: np.ndarray
    f: np.ndarray


class Model:
    def __init__(self, root):
        self.root = root
        self.node = root
        self.parts = []
        self.pivots = {}

    def add(self, p, f, m, n=None):
        p = np.array(p, "f").reshape(-1, 3)
        f = np.array(f, "i").reshape(-1, 3)
        if isinstance(m, str):
            m = Mat(m)
        if n is None:
            n = normals(p, f)
        self.parts.append(Piece(self.node, m, p, V(n, "f").reshape(-1, 3), f))

    def panel(self, p, m, closed=False):
        p = V(p)
        f = faces(*p.shape[:2])
        n = normals(p.reshape(-1, 3), f).reshape(p.shape)
        if closed:
            n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
        self.add(p, f, m, n)

    def quad(self, a, b, c, d, m):
        self.panel([[a, b], [d, c]], m)

    def box(self, c, size, m, R=None):
        pts = CUBE * V(size) * 0.5
        self.add(
            c + (pts if R is None else pts @ R.T), CF, m, CN if R is None else CN @ R.T
        )

    def soft(self, c, size, m, edge=0.025, R=None, n=3):
        # Sample each face at the centre and on quarter-circle end fillets.
        half = V(size) * 0.5
        e = min(edge, min(half) * 0.99)
        k = half - e
        pos, idx = filleted(n)
        fixed = np.clip(pos, -1, 1)
        norm = unit(pos - fixed)
        pts = fixed * k + norm * e
        self.add(
            c + (pts if R is None else pts @ R.T),
            idx,
            m,
            norm if R is None else norm @ R.T,
        )

    def oval(self, c, r, m, R=None, n=20, b=10, power=1.0):
        a, t = np.meshgrid(
            np.linspace(0, 2 * pi, n + 1), np.linspace(-pi * 0.5, pi * 0.5, b + 1)
        )
        p = signed_pow(
            np.stack((np.cos(t) * np.cos(a), np.cos(t) * np.sin(a), np.sin(t)), 2),
            power,
        ) * V(r)
        self.panel(c + (p if R is None else p @ R.T), m, True)

    def spin(self, c, axis, profile, m, n=20, floor=None):
        a = np.linspace(0, 2 * pi, n + 1)[None, :]
        t, r = V(profile).T
        p = np.stack(
            [
                r[:, None] * np.cos(a),
                r[:, None] * np.sin(a),
                np.broadcast_to(t[:, None], (len(t), n + 1)),
            ],
            2,
        )
        p = c + p @ frame(axis).T
        if floor is not None:
            p[:, :, 2] = np.maximum(floor, p[:, :, 2])
        self.panel(p, m, True)

    def rod(self, a, b, r, m, n=10, end=None, caps=True):
        a, b = V(a), V(b)
        d = b - a
        l = np.linalg.norm(d)
        if l < 1e-8:
            return
        profile = [(0, r), (l, r if end is None else end)]
        if caps:
            profile = [(0, 0), *profile, (l, 0)]
        self.spin(a, d, profile, m, n)

    def line(self, points, r, m, n=7):
        p = np.array(points)
        axis = unit(np.gradient(p, axis=0))
        u = np.empty_like(axis)
        u[0] = frame(axis[0])[:, 0]
        for i in range(1, len(u)):
            x = u[i - 1] - axis[i] * np.dot(axis[i], u[i - 1])
            u[i] = unit(x) if np.linalg.norm(x) > 1e-6 else frame(axis[i])[:, 0]
        v = np.cross(axis, u)
        a = np.linspace(0, 2 * pi, n + 1)[None, :, None]
        self.panel(
            p[:, None] + r * (u[:, None] * np.cos(a) + v[:, None] * np.sin(a)), m, True
        )

    def ring(self, c, axis, r, w, m, n=28, b=8):
        a = np.linspace(0, 2 * pi, b + 1)
        self.spin(c, axis, np.stack((w * np.sin(a), r + w * np.cos(a)), 1), m, n)

    def place(self, source, at, rotation, rename, colors=None):
        for item in source.parts:
            self.node = rename
            self.add(
                at + item.p @ rotation.T,
                item.f,
                (colors or {}).get(item.mat, item.mat),
                item.n @ rotation.T,
            )

    def posed(self, angles):
        for part in self.parts:
            if part.node not in self.pivots or angles.get(part.node, 0) == 0:
                yield part
            else:
                pivot, sign = self.pivots[part.node]
                R = rz(sign * np.deg2rad(angles[part.node]))
                yield Piece(
                    part.node,
                    part.mat,
                    (part.p - pivot) @ R.T + pivot,
                    part.n @ R.T,
                    part.f,
                )


def sides(t, span):
    p, q = np.meshgrid(t, t)
    l = []
    for j in range(3):
        for sign in (-1, 1):
            grid = np.stack([p, q * sign, np.full_like(p, sign * span)], axis=2)
            l.append(np.roll(grid, j, axis=2).reshape(-1, 3))
    f = faces(len(t), len(t))
    return np.concatenate(l), np.concatenate([f + i * len(t) ** 2 for i in range(6)])


CUBE, CF = sides([-1.0, 1.0], 1.0)
CN = unit(np.repeat(CUBE.reshape(6, 4, 3).mean(1), 4, axis=0))


@lru_cache(None)
def filleted(n):
    a = 1 + np.linspace(0, 1, n)
    return sides(np.r_[-a[::-1], a], 2.0)
