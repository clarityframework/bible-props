"""Check intersections on both sets of triangle edges. Inputs in metres."""

import numpy as np


def edges(a, b):
    start = a.reshape(-1, 3)
    end = np.roll(a, -1, 1).reshape(-1, 3)
    x, y, z = b.transpose(1, 0, 2)
    e = y - x
    f = z - x
    lo = b.min(1)
    hi = b.max(1)
    output = []
    for i in range(0, len(start), 128):
        s, t = start[i : i + 128], end[i : i + 128]
        u, v = np.nonzero(np.all((np.maximum(s, t)[:, None] >= lo) & (np.minimum(s, t)[:, None] <= hi), axis=2))
        d = t[u] - s[u]
        r = s[u] - x[v]
        k = np.cross(d, f[v])
        den = np.sum(e[v] * k, axis=1)
        dot = lambda a, b: (a * b).sum(1) / np.where(abs(den) > 1.0e-14, den, 1)
        alpha = dot(k, r)
        q = np.cross(r, e[v])
        beta = dot(q, d)
        distance = dot(q, f[v])
        ok = (
            (abs(den) > 1.0e-14)
            & (alpha >= -1e-7)
            & (beta >= -1e-7)
            & (alpha + beta <= 1 + 1e-7)
            & (distance > 1e-6)
            & (distance < 1 - 1e-6)
        )
        output.append(s[u][ok] + distance[ok, None] * d[ok])
    return np.concatenate(output)


def intersections(a, b):
    return np.vstack([edges(a, b), edges(b, a)])
