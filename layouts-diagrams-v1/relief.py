"""Piecewise stone edges, a short inscription and a map drawn in a sand bed."""

import numpy as np

from geometry import combine


def stroke(x, y, line):
    nearest = np.full(x.shape, 100.0)
    for (u, v), (s, t) in zip(line, line[1:]):
        dx, dy = s - u, t - v
        w = np.clip(((x - u) * dx + (y - v) * dy) / (dx * dx + dy * dy + 1e-10), 0, 1)
        nearest = np.minimum(nearest, np.hypot(x - u - dx * w, y - v - dy * w))
    return nearest


def text(x, y):
    a = np.linspace(0, 2 * np.pi, 21)
    oval = list(zip(0.335 + 0.324 * np.cos(a), 0.5 + 0.341 * np.sin(a)))
    omega = (
        [(0, 0), (0.211, 0)]
        + list(
            zip(
                0.349 + 0.345 * np.cos(np.linspace(4.24, -1.13, 26)),
                0.509 + 0.486 * np.sin(np.linspace(4.24, -1.13, 26)),
            )
        )
        + [(0.485, 0), (0.69, 0)]
    )
    forms = {
        "Φ": [oval, [(0.338, -0.054), (0.338, 1.048)]],
        "Ω": [omega],
        "Σ": [[(0.672, 1), (0.012, 1), (0.397, 0.514), (0.012, 0), (0.682, 0)]],
        "Α": [[(0, 0), (0.344, 1), (0.675, 0)], [(0.144, 0.347), (0.535, 0.347)]],
        "Ι": [
            [(0.322, 0), (0.322, 1)],
            [(0.158, 1), (0.516, 1)],
            [(0.158, 0), (0.516, 0)],
        ],
        "Ν": [[(0, 0), (0, 1), (0.673, 0), (0.673, 1)]],
        "Ε": [[(0.616, 0), (0, 0), (0, 1), (0.617, 1)], [(0, 0.5), (0.501, 0.5)]],
    }
    result = np.ones(x.shape)
    for i, c in enumerate("ΦΩΣ ΦΑΙΝΕΙ"):
        if c == " ":
            continue
        for line in forms[c]:
            result = np.minimum(
                result, stroke(x / 0.106 + 4.848 - i, y / 0.143 + 0.5, line)
            )
    return np.clip((0.096 - result) / 0.064, 0, 1)


def closed(x, y, z, tint, m):
    # Shared top mesh with vertical side walls and a fan on the underside.
    h, w = z.shape
    p = np.stack([x, y, z], -1)
    dy, dx = np.gradient(p, axis=(0, 1))
    normal = np.cross(dx, dy)
    normal /= np.maximum(1e-10, np.linalg.norm(normal, axis=2, keepdims=True))
    ids = np.arange(w * h).reshape(h, w)
    j = ids[:-1, :-1].ravel()
    f = np.vstack([np.c_[j, j + 1, j + w], np.c_[j + w, j + 1, j + w + 1]])
    up = np.c_[p.reshape(-1, 3), normal.reshape(-1, 3), tint.reshape(-1, 3)]
    e = np.r_[ids[0, :-1], ids[:-1, -1], ids[-1, :0:-1], ids[:0:-1, 0]]
    q = np.roll(e, -1)
    lo = up[e].copy()
    lo[:, 2] = 0
    lo[:, 3:6] = [0, 0, -1]
    lo[:, 6:9] *= 0.65
    k = w * h + np.arange(len(lo))
    l = np.roll(k, -1)
    center = np.mean(lo, axis=0)
    center[:2] = 0
    f = np.vstack(
        [
            f,
            np.c_[q, e, k],
            np.c_[k, l, q],
            np.c_[l, k, np.full(len(k), len(up) + len(lo))],
        ]
    )
    v = np.vstack([up, lo, center]).astype("f")
    return v, np.c_[f, np.full(len(f), m)].astype("i")


def cut(i):
    u, v = np.meshgrid(np.linspace(0, 1, 103), np.linspace(0, 1, 64))

    def edge(j):
        return [-0.624, -0.262, 0.167, 0.624][j] + np.interp(
            v,
            np.linspace(0, 1, 8),
            np.random.default_rng(j + 127).uniform(-0.031, 0.031, 8),
        )

    x = (1 - u) * (edge(i) + 0.0019) + u * (edge(i + 1) - 0.0019)
    y = 0.384 * (v - 0.5) + 0.011 * np.sin(19 * x) + 0.006 * np.cos(47 * x)
    depth = text(x, y)
    rim = np.clip(1 - np.minimum.reduce([u, v, 1 - u, 1 - v]) / 0.047, 0, 1)
    z = (
        0.069
        + 0.0018 * np.sin(49 * x - 11 * y)
        + 0.0014 * np.cos(38 * y + 7 * x)
        - 0.013 * depth
        - 0.019 * rim
    )
    colour = np.array([0.759, 0.616, 0.414]) * (1 - 0.925 * depth - 0.13 * rim)[
        :, :, None
    ].clip(0.042, 1)
    return closed(x - centers[i], y, z, colour, 1)


centers = [-0.443, -0.0475, 0.3955]


def sand():
    x, y = np.meshgrid(np.linspace(-1.64, 1.64, 152), np.linspace(-0.945, 0.945, 91))
    river = [
        (-1.53, 0.642),
        (-1.22, 0.512),
        (-0.903, 0.593),
        (-0.646, 0.346),
        (-0.314, 0.463),
        (0.017, 0.106),
        (-0.069, -0.12),
        (0.324, -0.446),
        (0.544, -0.43),
        (0.716, -0.651),
        (1.251, -0.806),
    ]
    fork = [
        (1.248, 0.828),
        (0.92, 0.528),
        (0.517, 0.553),
        (0.16, 0.157),
        (0.017, 0.106),
    ]
    coast = [
        (-1.39, -0.892),
        (-1.149, -0.41),
        (-0.834, -0.11),
        (-0.763, -0.228),
        (-0.432, -0.148),
        (-0.432, -0.491),
        (-0.136, -0.316),
        (0.109, -0.47),
        (0.228, -0.894),
    ]
    lines = np.minimum.reduce([stroke(x, y, q) for q in [river, fork, coast]])
    for cx, cy in [(-0.963, 0.251), (0.387, 0.09), (0.877, -0.333)]:
        lines = np.minimum(lines, abs(np.hypot(x - cx, y - cy) - 0.093))
    road = stroke(
        x, y, [(-0.967, 0.238), (-0.518, 0.191), (0.389, 0.091), (0.881, -0.329)]
    )
    lines = np.minimum(lines, np.maximum(road * 1.266, 0.055 * np.cos(x * 57)))
    groove = np.exp(-((lines / 0.031) ** 2))
    ridge = np.exp(-(((lines - 0.063) / 0.023) ** 2))
    z = (
        0.083
        + 0.00291 * np.cos(x * 23 - y * 14)
        + 0.0027 * np.sin(y * 44)
        + 0.009 * ridge
        - 0.036 * groove
    )
    z *= 0.036 + 0.964 * np.clip(
        np.minimum(1.64 - abs(x), 0.945 - abs(y)) / 0.121, 0, 1
    )
    c = [0.742, 0.495, 0.229] * (1 - 0.864 * groove + 0.071 * ridge)[:, :, None]
    return closed(x, y, z, c, 0)


def props(k, turn, box):
    if k.startswith("piece"):
        return cut(int(k[-1]))
    if k == "map":
        return sand()
    if k == "token":
        return turn(
            [
                (0.036, 0),
                (0.038, 0.019),
                (0.021, 0.059),
                (0.021, 0.103),
                (0.026, 0.114),
                (0.017, 0.126),
                (0.024, 0.146),
                (0.018, 0.161),
                (0.003, 0.168),
            ],
            2,
            22,
        )
    if k == "stone":
        v, f = turn(
            [
                (0.191, 0),
                (0.366, 0.046),
                (0.478, 0.164),
                (0.45, 0.296),
                (0.347, 0.384),
                (0.122, 0.445),
                (0.025, 0.462),
            ],
            1,
            22,
        )
        t = np.arctan2(v[:, 1], v[:, 0])
        v[:, :2] *= (1 + 0.131 * np.cos(3 * t) + 0.032 * np.cos(7 * t))[:, None]
        return v, f
    if k in ("roll", "string"):
        if k == "roll":
            v, f = turn(
                [
                    (0.041, 0),
                    (0.041, 0.139),
                    (0.047, 0.14),
                    (0.047, 0.159),
                    (0.041, 0.16),
                    (0.041, 0.321),
                ],
                7,
                19,
            )
        else:
            v, f = turn([(0.006, 0), (0.006, 1)], 7, 12)
        v[:, 2] -= v[:, 2].mean()
        for j in (0, 3):
            v[:, j : j + 3] = v[:, [j + 2, j + 1, j]] * [1, 1, -1]
        return v, f
    if k == "volume":
        pieces = []
        for z, h, c, w in [
            (0, 0.009, [0.433, 0.153, 0.063], 0.22),
            (0.009, 0.058, [0.956, 0.711, 0.421], 0.211),
            (0.067, 0.009, [0.414, 0.158, 0.078], 0.22),
        ]:
            v, f = box()
            v[:, :3] = v[:, :3] * [w, 0.316, h] + [0, 0, z + h / 2]
            v[:, 6:9] = c
            f[:, 3] = 7
            pieces.append((v, f))
        return combine(pieces)
