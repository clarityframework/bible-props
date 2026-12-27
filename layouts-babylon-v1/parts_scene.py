"""Untextured silhouette models for the garden, stone work and strokes."""

import numpy as np

from geometry import combine


def courses(box):
    rows = []
    for j in range(3):
        width = 22 - 4.9 * j
        depth = 17 - 5.1 * j
        offsets = np.array([0, 0, 2.7 * j])
        for z, h, w, d, col in [
            (0, 2.411, width - 0.211, depth - 0.2, [0.552, 0.31, 0.156]),
            (2.411, 0.289, width, depth, [0.826, 0.585, 0.273]),
        ]:
            v, f = box()
            v[:, :3] = v[:, :3] * [w, d, h] + offsets + [0, 0, z + h / 2]
            v[:, 6:9] = col
            rows.append((v, f))
        for i in range(9 - 2 * j):
            v, f = box()
            v[:, :3] = (
                v[:, :3] * [0.531, 0.096, 2.407]
                + offsets
                + [(i - 4 + j) * 2.312, 0.051 - depth / 2, 1.206]
            )
            v[:, 6:9] = [0.473, 0.245, 0.116]
            rows.append((v, f))
    return combine(rows)


def ring(inner, outer, deep, col):
    # Duplicate vertices across creases so a horizontal floor never shades like a wall.
    pieces = []
    n = 64
    for a, b, z, h, nr, nz in [
        (inner, outer, deep, deep, 0, 1),
        (outer, inner, 0, 0, 0, -1),
        (inner, inner, 0, deep, -1, 0),
        (outer, outer, deep, 0, 1, 0),
    ]:
        v = []
        f = []
        for j in range(n):
            x, y = np.cos(2 * np.pi * j / n), np.sin(2 * np.pi * j / n)
            for r, t in [(a, z), (b, h)]:
                v.append([r * x, r * y, t, x * nr, y * nr, nz, *col])
            i = 2 * j
            u = (i + 2) % (2 * n)
            f.extend([[i, i + 1, u, 1], [i + 1, u + 1, u, 1]])
        pieces.append((np.array(v, "f"), np.array(f, "i")))
    return combine(pieces)


def letters(box):
    # Compact strokes for judging negative space. No font or historical facsimile.
    strokes = {
        "m": [
            [[0.02, 0.013], [0.17, 0.8], [0.65, 0.71], [0.724, 0.01], [0.423, 0.033]],
            [[0.021, 0.92], [0.342, 0.633]],
        ],
        "n": [[[0.25, 0.807], [0.582, 0.698], [0.593, 0.015], [0.054, 0.025]]],
        "a": [
            [[0.034, 0.905], [0.754, 0.026]],
            [[0.076, 0.055], [0.218, 0.65]],
            [[0.547, 0.298], [0.687, 0.87]],
        ],
        "t": [
            [[0.005, 0.791], [0.736, 0.811], [0.72, 0.037]],
            [[0.151, 0.771], [0.151, 0.051], [0.024, 0.037]],
        ],
        "q": [
            [[0.037, 0.809], [0.735, 0.746], [0.655, 0.162], [0.51, 0.111]],
            [[0.135, 0.482], [0.112, -0.19]],
        ],
        "l": [
            [
                [0.138, 1.117],
                [0.144, 0.753],
                [0.684, 0.749],
                [0.616, 0.343],
                [0.335, 0.063],
            ]
        ],
        "w": [[[0.149, 0.873], [0.378, 0.735], [0.363, 0.009]]],
        "p": [
            [
                [0.35, 0.371],
                [0.09, 0.428],
                [0.117, 0.754],
                [0.681, 0.76],
                [0.735, 0.039],
                [0.032, 0.061],
            ]
        ],
        "r": [[[0.039, 0.777], [0.68, 0.795], [0.67, 0.052]]],
        "s": [
            [
                [0.09, 0.808],
                [0.632, 0.806],
                [0.549, 0.223],
                [0.213, 0.022],
                [0.062, 0.817],
            ]
        ],
        "y": [[[0.094, 0.853], [0.269, 0.72], [0.242, 0.537]]],
        "f": [[[0.12, 0.808], [0.381, 0.754], [0.391, -0.269]]],
    }
    rows = []
    for i, c in enumerate("mna mna tql wprsyf"[::-1]):
        if c == " ":
            continue
        for line in strokes[c]:
            for p, q in zip(line, line[1:]):
                b = np.array(q) - p
                l = np.linalg.norm(b)
                x, z = b / l
                r = np.array([[x, 0, -z], [0, 1, 0], [z, 0, x]])
                u, w = np.add(q, p) / 2
                v, f = box()
                v[:, :3] = v[:, :3] * [l, 0.04, 0.102] @ r.T + [
                    i + u,
                    0,
                    w + 0.036 * np.cos(i * 3),
                ]
                v[:, 3:6] = v[:, 3:6] @ r.T
                v[:, 6:9] = [6.0, 3.4, 1.039]
                f[:, 3] = 4
                rows.append((v, f))
    v, f = combine(rows)
    v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2
    return v, f


def signet(turn, npoints):
    # Use a rosette in negative relief. The number of lobes distinguishes the two seals.
    n = 56
    profile = [
        (0.409, 0),
        (0.487, 0.024),
        (0.493, 0.137),
        (0.434, 0.175),
        (0.37, 0.174),
        (0.343, 0.146),
    ]
    profile.extend((r, 0.142) for r in np.linspace(0.339, 0.006, 25))
    v, f = turn(profile, 4, n)
    a = np.arctan2(v[:, 1], v[:, 0])
    v[:, :2] *= (1 + 0.03 * np.cos(7 * a) + 0.057 * np.sin(3 * a))[:, None]
    r = np.linalg.norm(v[:, :2], axis=1)
    grooves = (0.5 + 0.5 * np.cos(a * npoints)) ** 3 * np.maximum(
        0, np.sin(np.pi * np.clip((r - 0.049) / 0.271, 0, 1))
    ) ** 0.443
    grooves = np.where(np.arange(len(v)) >= 6 * n, grooves, 0)
    grooves = np.maximum(
        grooves, np.where((np.arange(len(v)) >= 6 * n) & (r < 0.057), 0.68, 0)
    )
    v[:, 2] -= 0.048 * grooves
    v[:, 6:9] *= 1 - 0.667 * grooves[:, None]
    p, q, t = v[f[:, :3], :3].transpose(1, 0, 2)
    normal = np.cross(q - p, t - p)
    v[:, 3:6] = 0
    for col in f[:, :3].T:
        np.add.at(v[:, 3:6], col, normal)
    v[:, 3:6] /= np.maximum(1e-9, np.linalg.norm(v[:, 3:6], axis=1, keepdims=True))
    return v, f
