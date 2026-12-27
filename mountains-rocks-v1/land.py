"""Terrain and six-chart closed boulders. Mesh axes are east, north, up in metres."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.ndimage import map_coordinates

from fieldstone import RATIOS, planes

V = np.asarray
X, Y, Z = np.eye(3)
KINDS = tuple(RATIOS)


def sat(v):
    return np.clip(v, 0, 1)


def unit(v):
    return v / np.maximum(1e-16, np.linalg.norm(v, axis=-1, keepdims=True))


def smooth(a, b, x):
    t = sat((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def xyz(*v):
    return np.stack(np.broadcast_arrays(*v), axis=-1)


@lru_cache(10)
def noisebox(seed):
    return np.random.default_rng(seed).uniform(-1, 1, (64, 64, 64))


def noise(p, seed=37):
    return map_coordinates(
        noisebox(seed),
        np.moveaxis(p, -1, 0),
        order=1,
        mode="grid-wrap",
        prefilter=False,
    )


def fb(p, n=5, seed=37, g=0.51):
    s = 0.0
    a = 1.0
    for j in range(n):
        s += a * noise(p, seed)
        p = p @ V(
            [[1.702, 0.83, -0.81], [-1.095, 1.713, -0.42], [0.491, 0.846, 1.793]]
        ) + [5.4, 14, 2.3]
        a *= g
    return s


@lru_cache(128)
def faces(h, w):
    j = np.arange(h * w).reshape(h, w)[:-1, :-1].reshape(-1, 1)
    return np.concatenate([j + [0, 1, w], j + [w + 1, w, 1]]).astype("i")


@dataclass
class Chart:
    p: np.ndarray
    rect: tuple
    tint: float = 1.0


@dataclass
class Part:
    name: str
    charts: list
    scale: int
    atlas: tuple

    def mesh(self):
        pts = []
        tri = []
        uv = []
        gu = []
        sizes = []
        tints = []
        off = 0
        for patch in self.charts:
            p = patch.p
            h, w = p.shape[:2]
            pts.append(p.reshape(-1, 3))
            tri.append(faces(h, w) + off)
            a, b, c, d = patch.rect
            v, u = np.mgrid[0:h, 0:w]
            uv.append(
                np.stack(
                    [a + 0.5 + u / (w - 1) * (c - 1), b + 0.5 + v / (h - 1) * (d - 1)],
                    -1,
                ).reshape(-1, 2)
                / self.atlas
            )
            gu.append(np.gradient(p, axis=1).reshape(-1, 3))
            sizes.append((off, h, w, *patch.rect))
            tints.extend([patch.tint] * (h * w))
            off += h * w
        p = np.vstack(pts)
        f = np.vstack(tri)
        q = np.rint(p * 1e6).astype("int64")
        _, ix = np.unique(q, axis=0, return_inverse=True)
        ix = ix.ravel()
        a, b, c = np.moveaxis(p[f], 1, 0)
        nf = np.cross(b - a, c - a)
        if np.any(np.linalg.norm(nf, axis=1) < 1e-14):
            raise ValueError(self.name + " zero area")
        n = np.zeros_like(p)
        for j in range(3):
            np.add.at(n, ix[f[:, j]], nf)
        n = unit(n[ix])
        ds = np.vstack(gu)
        t = unit(ds - n * (n * ds).sum(axis=1, keepdims=True))
        if np.min(np.linalg.norm(t, axis=-1)) < 0.99:
            raise ValueError("tangent")
        return (
            np.column_stack([p, n, t, np.vstack(uv), tints]).astype("f"),
            f,
            np.asarray(sizes, "i"),
        )


def broken(kind, seed, res, dim, origin, tile, seat=False, offset=(0, 0), detail=True):
    axis = np.eye(3)
    u, v = np.meshgrid(*[np.linspace(-1, 1, res + 1)] * 2)
    r = np.stack(
        [
            axis[i] * s
            + u[..., None] * axis[(i + 1) % 3]
            + s * v[..., None] * axis[(i + 2) % 3]
            for i in range(3)
            for s in (-1, 1)
        ]
    )
    a = planes(kind, seed)
    rho = 1 / (r.reshape(-1, 3) @ a.T).max(axis=-1).reshape(r.shape[:-1])
    q = r * rho[..., None]
    x, y, z = np.moveaxis(q, -1, 0)
    if detail:
        A = 37 + seed % 7
        w = fb(q * 2.2, 5, A)
        knurl = fb(q * 11.7, 4, A)
        # Outcrop displacement is radial. Facets stay watertight at all six borders.
        dist = 0.054 * w + 0.024 * knurl
        faults = {
            "chalk": [
                [0.065, 0.046, 1, -0.327],
                [0.032, 0.21, 1, 0.42],
                [1, 0.27, -0.21, 0.154],
            ],
            "basalt": [
                [1, 0.21, 0.064, -0.38],
                [0.39, 1, -0.041, 0.29],
                [1, 0.7, 0.13, 0.435],
            ],
            "granite": [
                [1, 0.232, 0.536, -0.27],
                [0.441, -0.03, -1, -0.39],
                [0.83, 0.244, -0.44, 0.465],
            ],
            "alpine": [
                [1, 0.042, 0.44, 0.105],
                [1, 0.21, 0.26, 0.57],
                [-0.77, 0.22, 0.83, 0.26],
            ],
        }[kind]
        for i, (b, c, d, h) in enumerate(faults):
            l = x * b + y * c + z * d + h + 0.039 * w + 0.023 * knurl
            dist -= (
                np.exp(-abs(l) / (0.020 + 0.009 * i))
                * (0.132 + 0.066 * noise(q * 3, A))
                * smooth(0.72, 0.17, y)
            )
        if kind == "chalk":
            bed = z * 11 + x * 1.211 + y * 0.42 + 0.67 * w + 0.17 * knurl
            dist += 0.028 * np.tanh(2 * np.sin(bed)) + 0.009 * np.sin(2.6 * bed)
            dist -= 0.071 * np.exp(-(((z + 0.307 + 0.12 * w) / 0.16) ** 2))
        if kind == "alpine":
            dist += 0.061 * fb(q * [6, 3, 1], 4, A)
        if kind == "basalt":
            dist += 0.023 * fb(q * [9, 9, 1.7], 4, A)
        q *= 1 + dist[..., None]
    if seat:
        # Central table is level. Split and weather the rim.
        q *= np.minimum(1.0, 0.76 / np.maximum(0.00001, q[..., 2:]))
        q[..., 0] *= 0.99 + 0.07 * q[..., 2]
    q *= np.minimum(1.0, 0.79 / np.maximum(0.00001, -q[..., 2:]))
    span = q.reshape(-1, 3)
    q = (
        (q - (span.min(0) + span.max(0)) / 2) / np.ptp(span, axis=0) * dim
        + origin
        + Z * (dim[2] / 2)
    )
    return [
        Chart(
            p,
            (
                offset[0] + (i % 3) * tile + 4,
                offset[1] + (i // 3) * tile + 4,
                tile - 8,
                tile - 8,
            ),
        )
        for i, p in enumerate(q)
    ]


def prop(kind, seed, name):
    if name == "hand":
        return Part(
            name,
            broken(kind, seed, 32, 0.152 * V(RATIOS[kind]), [0, 0, 0], 256),
            0,
            (768, 512),
        )
    if name == "seat":
        return Part(
            name,
            broken(
                kind, seed + 2, 32, [0.927, 0.739, 0.445], [-2.21, -0.04, 0], 256, True
            ),
            1,
            (768, 512),
        )
    dim = {
        "chalk": [2.32, 1.53, 1.68],
        "basalt": [1.23, 1.14, 1.74],
        "granite": [2.02, 1.655, 1.69],
        "alpine": [1.423, 1.395, 1.84],
    }[kind]
    return Part(
        "outcrop", broken(kind, seed, 83, dim, [0, 0, 0], 1088), 1, (3264, 2176)
    )


def road(x):
    return -2.17 + 0.34 * np.sin(V(x) * 0.51)


def trail(kind, seed):
    a = np.linspace(-1, 1, 295)
    b = np.linspace(-1, 1, 143)
    x, y = np.meshgrid(
        27 * (0.174 * a + 0.826 * a**3), 7.2 * b + 3.5 * b * b + 12.3 * b**3
    )
    q = xyz(x * 0.34, y * 0.31, seed * 0.431)
    h = fb(q) * 0.41 + 0.087 * fb(q * 6)
    ramp = smooth(1.42, 10.8, y + 1.17 * noise(q * 0.54))
    z = (0.24 * h + 0.045 * fb(q * 8)) * smooth(
        0.65, 1.68, np.abs(y - road(x))
    ) + ramp * (3.64 + h * 0.91 + 0.53 * np.cos(x * 0.64) + 0.15 * np.sin(2.1 * x))
    z *= smooth(0.76, 1.12, np.maximum(np.maximum(-x - 2.38, x - 0.61), abs(y) - 0.34))
    return Part("trail", [Chart(xyz(x, y, z), (4, 4, 2040, 1528))], 2, (2048, 1536))


def ground(tile, x, y):
    p = tile.charts[0].p
    f = np.minimum(294 - 1e-6, np.interp(x, p[0, :, 0], np.arange(295)))
    g = np.minimum(142 - 1e-6, np.interp(y, p[:, 0, 1], np.arange(143)))
    i = f.astype(int)
    j = g.astype(int)
    k = f - i
    l = g - j
    z = p[:, :, 2]
    return np.where(
        k + l <= 1,
        (1 - k - l) * z[j, i] + k * z[j, i + 1] + l * z[j + 1, i],
        (k + l - 1) * z[j + 1, i + 1] + (1 - k) * z[j + 1, i] + (1 - l) * z[j, i + 1],
    )


def scree(kind, seed, terrain):
    rng = np.random.default_rng(seed + 57)
    patches = []
    placed = []
    for j in range(3000):
        if len(placed) == 336:
            break
        x, y = rng.uniform(-12, 13), rng.uniform(-5.1, 6.73)
        if rng.random() < 0.549:
            y = rng.uniform(0.395, 6.7)
        s = (
            rng.uniform(0.76, 1.51)
            if len(placed) < 16
            else rng.uniform(0.374, 0.738)
            if len(placed) < 48
            else 0.044 + 0.242 * rng.random() ** 2.4
        )
        if abs(y - road(x)) < 0.72 + s or (
            abs(x + 1.2) < 2.34 + s and -0.98 - s < y < 1.01 + s
        ):
            continue
        if any(
            (x - a) ** 2 + (y - b) ** 2 < (0.723 * (s + c)) ** 2 for a, b, c in placed
        ):
            continue
        index = len(placed)
        if index < 16:
            t, col, base, jj, res = 192, 4, 0, index, 13
        elif index < 48:
            t, col, base, jj, res = 96, 8, 1536, index - 16, 8
        else:
            t, col, base, jj, res = 32, 24, 2304, index - 48, 3
        w = (
            s
            * np.array(RATIOS[kind])
            * [1, rng.uniform(0.71, 1), rng.uniform(0.54, 1.32)]
        )
        patches_here = broken(
            kind,
            seed + 79 + index,
            res,
            w,
            [x, y, 0],
            t,
            False,
            (jj % col * 3 * t, base + jj // col * 2 * t),
            index < 48,
        )
        angle = rng.uniform(0, 2.15)
        axis = rng.uniform(0, 6.28)
        ca, sa = np.cos(angle), np.sin(angle)
        cb, sb = np.cos(axis), np.sin(axis)
        R = V([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ V(
            [[cb, sb, 0], [-sb, cb, 0], [0, 0, 1]]
        )
        for chart in patches_here:
            chart.p = (chart.p - [x, y, w[2] / 2]) @ R + [x, y, 0]
        p = np.vstack([a.p.reshape(-1, 3) for a in patches_here])
        diff = ground(terrain, *p[:, :2].T) - p[:, 2]
        z = np.quantile(diff, 0.733)
        for a in patches_here:
            a.p[..., 2] += z - 0.073 * w[2]
            a.tint = 0.94 + 0.16 * np.sin(index * 6.15)
        patches += patches_here
        placed.append((x, y, s))
    return Part("talus", patches, 2, (2304, 3072))


def bluff(kind, seed):
    # An escarpment parameterised in x and height. Incise different fault sets before making the talus.
    x, t = np.meshgrid(np.linspace(-24, 24, 312), np.linspace(0, 1, 193))
    ph = seed * 0.44
    ripple = fb(xyz(x * 0.19, x * 0.08, ph), 5)
    top = (
        12.1
        - 10.5 * smooth(4.0, 22.0, abs(x))
        + 1.43 * ripple
        + 2.5 * np.sin(0.31 * x + ph)
    )
    z = t * (top + 3) - 3
    q = xyz(x * 0.375, ph, z * 0.343)
    w = fb(q * 0.705, 6)
    bite = fb(q * [2.8, 1, 2.48], 5)
    r = fb(q * [5.4, 1, 6.2], 4)
    y = (
        10.7
        + 3.9 * smooth(7.0, 23.0, abs(x))
        + 1.76 * np.cos(0.337 * x + ph)
        + 1.003 * ripple
        + 0.653 * w
        + 0.28 * bite
        + 0.089 * r
    )
    bend = x + 0.181 * w + 0.047 * bite + 0.081 * z + 0.081 * ripple
    shelf = z + 0.077 * x + 0.186 * w + 0.038 * bite
    groove = lambda d, s: np.exp(-np.abs(np.sin(d)) / s)
    if kind == "chalk":
        y += (
            0.265 * np.tanh(3.1 * np.sin(3.9 * shelf))
            + 0.595 * groove(shelf * 1.61, 0.21)
            + 0.54 * groove(bend * 1.29, 0.081)
            + 0.11 * np.sin(14 * shelf)
        )
        y += 0.79 * np.sin(shelf * 0.61)
    elif kind == "basalt":
        edge = bend * 3.1
        y += (
            0.65 * groove(edge, 0.24)
            + 0.311 * abs(np.sin(edge)) ** 6
            + 0.34 * groove(0.981 * shelf, 0.104)
        )
        y += 0.406 * fb(q * [4, 1, 0.56])
        z += t**6 * (np.floor(1.877 * ripple) + 0.56 * np.sin(edge))
    elif kind == "granite":
        y += (
            0.882 * groove(bend * 0.516 + shelf * 0.972, 0.103)
            + 1.348 * groove(bend * 0.692 - shelf * 0.41, 0.114)
            + 0.52 * np.sin(1.71 * bend - 0.63 * shelf)
        )
        y += 0.53 * np.cos(2.4 * bend + 0.67 * shelf)
    else:
        y += 1.211 * groove(bend * 1.19 + 0.422 * shelf, 0.163) + 0.775 * groove(
            0.787 * bend - 0.518 * shelf, 0.13
        )
        z += t**4 * (1.893 * ripple - 0.997 * abs(w))
    y += 0.276 * r + 0.32 * (1 - t) - 0.48 * smooth(0, 0.62, t)
    return Part("cliff", [Chart(xyz(x, y, z), (4, 4, 2040, 1016))], 3, (2048, 1024))


def generate(kind="chalk", seed=37):
    if not isinstance(seed, int) or not 0 <= seed <= 100000:
        raise ValueError("seed")
    if kind not in KINDS:
        raise ValueError("kind")
    terrain = trail(kind, seed)
    return [prop(kind, seed, k) for k in ("hand", "outcrop", "seat")] + [
        terrain,
        scree(kind, seed, terrain),
        bluff(kind, seed),
        ranges(kind, seed),
    ]


def erosion(kind, seed, hi=12):
    # A finite, open 3.84 km basin. Discharge is accumulated in descending height order.
    import ctypes as C
    import pathlib

    x, y = np.meshgrid(
        np.linspace(-1920.0, 1920.0, 160 * hi + 1),
        np.linspace(42.0, 2274.0, 93 * hi + 1),
    )
    k = KINDS.index(kind)
    q = xyz(x / 314, y / 375, seed * 0.174 + k * 8.77)
    broad = fb(q * 0.66, 4)
    tiny = fb(q * 1.39, 4)
    u = x + broad * 72 + tiny * 26
    v = y + 71 * tiny

    def mount(cx, cy, h, d, a, b):
        l = u - cx + (v - cy) * d
        return h * np.maximum(0, 1.0 - np.sqrt((l / a) ** 2 + ((v - cy) / b) ** 2))

    r = fb(q + [0.2, 4, 2.171], 5)
    ridge = 0
    for i in range(5):
        ridge += 0.505**i * (0.48 - abs(noise(q + [0, 0, 12])))
        q = q * 1.987 + xyz(0.091 * broad, -0.11 * tiny, 7.11)
    if k == 3:
        z = np.maximum.reduce(
            [
                mount(-121, 1568, 934, 0.51, 951, 981),
                mount(602, 1779, 928, -0.44, 644, 849),
                mount(1010, 2016, 830, 0.375, 617, 780),
                mount(-910, 1860, 782, -0.47, 822, 1040),
            ]
        )
        z += 350 * smooth(630, 1850, v) + 136 * (1.362 * ridge + 0.487 * r) + 0.054 * v
        z += 116 * (1 - smooth(0, 277, abs(v - 677))) + 95 * abs(np.sin(u / 208))
    if k == 2:
        z = np.maximum.reduce(
            [
                mount(67, 1091, 612, 0.23, 523, 671),
                mount(-618, 1435, 923, 0.152, 646, 810),
                mount(485, 1310, 831, -0.179, 603, 810),
                mount(1226, 1122, 717, -0.676, 607, 514),
            ]
        )
        z += 0.212 * v + 113 * (1.122 * ridge + 0.54 * r) + 53 * tiny
        z = np.maximum(z, v * 0.178 + 379 * smooth(1270, 1955, v) + 111 * broad)
    if k == 1:
        z = (
            102
            + 176 * smooth(596, 718, v)
            + 71 * smooth(-50, 504, u)
            + 119 * smooth(341, 601, -u)
            + 172 * smooth(1106, 1797, v)
        )
        z += 42 * ridge + 57 * broad + 32 * r + 0.043 * v
        z -= 145 * np.exp(-(((u + 0.39 * v - 350) / 227) ** 2))
    if k == 0:
        z = 0.179 * v + 71 * ridge + 86 * broad + 32 * r + 82 * (1 - np.sin(v / 84))
        z -= 142 * np.exp(-(((u - 0.61 * v + 451) / 181) ** 2))
        z += 100 * abs(np.sin((0.5 * v - u) / 360))
    z = z.astype("f")
    lib = C.CDLL(str(pathlib.Path(__file__).resolve().with_name("libstrata.so")))
    lib.wash.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_float, C.c_float]
    lib.wash.restype = None
    lib.wash(
        z.ctypes.data, z.shape[1], z.shape[0], 24.0 / hi, [1.0, 0.76, 1.34, 1.37][k]
    )
    if k == 0:
        z += np.sin(z * 0.271) * 1.31 + np.sin(z * 0.109) * 4.18
    if k == 1:
        z += 6 * np.tanh(np.sin(z * 0.091) * 3.1)
    # Structure crosses the channels. These distances are in metres.
    p = xyz(x, y, z)
    breaks = fb(p / 76, 4, seed % 7 + 37)
    debris = fb(p / 27, 3, seed % 7 + 31)
    split = (
        z
        + [0.11, 0.027, 0.31, -0.164][k] * x
        + [0.02, 0.093, -0.126, 0.14][k] * y
        + 7 * breaks
        + 1.69 * debris
    )
    joint = np.exp(-abs(np.sin(split / 16)) / 0.198)
    z += (
        [6.23, 3.4, 7.6, 8.3][k] * breaks
        + [1.3, 1.4, 2.24, 2.4][k] * debris
        - [3.3, 1.8, 3.7, 4.42][k] * joint
    )
    z = -49 + smooth(64, 959, y) * (z + 49) * [0.748, 0.765, 0.886, 0.94][k]
    return xyz(x, y, z)


@lru_cache(1)
def mass(kind, seed):
    return erosion(kind, seed)


def ranges(kind, seed):
    return Part(
        "range",
        [Chart(mass(kind, seed)[::12, ::12], (4, 4, 1921, 1117))],
        4,
        (1929, 1125),
    )
