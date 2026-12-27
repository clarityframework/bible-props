"""Attach foliage to the actual woody framework and break up regular crowns."""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from geometry import combine
from parts import unit


def branches(v, f, wood, seed):
    t = f[:, :3]
    g = coo_matrix(
        (np.ones(t.size), (t.ravel(), np.roll(t, 1, axis=1).ravel())),
        shape=(len(v),) * 2,
    )
    n, which = connected_components(g, directed=False)
    lo = np.full((n, 3), np.inf)
    hi = -lo
    np.minimum.at(lo, which, v[:, :3])
    np.maximum.at(hi, which, v[:, :3])
    middle = (lo + hi) * 0.5
    rng = np.random.default_rng(seed)
    # Smaller outer tufts lean in different directions. Keep the seam vertices together.
    offset = v[:, :3] - middle[which]
    rot = rng.uniform(0, 2 * np.pi, n)[which]
    lean = rng.uniform(-0.8, 0.8, (n, 2))[which]
    x, y, z = offset.T
    v[:, 0] = middle[which, 0] + x * np.cos(rot) - y * np.sin(rot) + z * lean[:, 0]
    v[:, 1] = middle[which, 1] + y * np.cos(rot) + x * np.sin(rot) + z * lean[:, 1]
    v[:, 2] += z * rng.uniform(-0.26, 0.19, n)[which]
    v[:, 3:6] = unit(v[:, :3] - middle[which])
    v[:, 6:9] *= rng.uniform(0.56, 1.38, n)[which, None] * [1.13, 1.04, 0.84]
    # A tapered three-sided twig from wood to a point of the corresponding tuft.
    a = wood[cKDTree(wood[:, :3]).query(middle)[1], :3]
    dist = np.linalg.norm(v[:, :3] - a[which], axis=1)
    idx = np.lexsort((dist, which))[np.r_[0, np.cumsum(np.bincount(which))[:-1]]]
    b = v[idx, :3]
    length = np.linalg.norm(a - b, axis=1)
    ok = length > 0.003
    a, b = a[ok], b[ok]
    d = unit(b - a)
    x = unit(
        np.cross(d, np.where((np.abs(d[:, 2]) > 0.8)[:, None], [1, 0, 0], [0, 0, 1]))
    )
    y = np.cross(d, x)
    an = np.arange(3)[None, :, None] * np.pi * 2 / 3
    norm = x[:, None, :] * np.cos(an) + y[:, None, :] * np.sin(an)
    span = (0.0023 + 0.007 * length[ok])[:, None, None]
    xyz = np.concatenate(
        [a[:, None, :] + span * norm, b[:, None, :] + 0.37 * span * norm], axis=1
    )
    verts = np.concatenate(
        [
            xyz,
            np.tile(norm, (1, 2, 1)),
            np.broadcast_to([0.077, 0.048, 0.017], xyz.shape),
        ],
        axis=2,
    )
    tube = np.array(
        [
            [0, 2, 1],
            [3, 4, 5],
            [0, 1, 3],
            [1, 4, 3],
            [1, 2, 4],
            [2, 5, 4],
            [2, 0, 5],
            [0, 3, 5],
        ]
    )
    tris = (tube[None] + np.arange(len(a))[:, None, None] * 6).reshape(-1, 3)
    return combine(
        [
            (v, f),
            (
                verts.reshape(-1, 9).astype("f"),
                np.c_[tris, np.full(len(tris), 2)].astype("i"),
            ),
        ]
    )
