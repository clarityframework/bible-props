"""Draw procedural scenes from horizontal fields of view."""

from time import perf_counter
import numpy as np
from mesh import V, rz
from view import pack, draw
from ground import Set
from procession import muster
from collections import defaultdict


def batch(s):
    if not s.copies:
        return pack(s)
    instances = s.copies
    s.copies = {}
    try:
        v, f, m = pack(s)
    finally:
        s.copies = instances
    # Gather each prototype just once, then apply instance transforms in batches.
    groups = defaultdict(list)
    i = j = 0
    for p in s.parts:
        groups[p.node].append((i, len(p.p), j, len(p.f)))
        i += len(p.p)
        j += len(p.f)
    layers = []
    faces = []
    offset = 0
    for k, g in groups.items():
        order = np.concatenate([np.arange(a, a + b) for a, b, c, d in g])
        ref = np.concatenate([f[c : c + d] for a, b, c, d in g])
        ff = np.searchsorted(order, ref).astype("i")
        src = v[order]
        copies = instances.get(k, [(V([0, 0, 0]), 0, 1)])
        scale = V([z for _, _, z in copies], "f")[:, None, None]
        R = V([rz(a).T for _, a, _ in copies], "f")
        pos = V([a for a, _, _ in copies], "f")[:, None, :]
        q = np.tile(src, (len(copies), 1, 1))
        q[:, :, :3] = src[:, :3] @ R * scale + pos
        q[:, :, 3:6] = src[:, 3:6] @ R
        faces.append(
            (
                ff
                + offset
                + np.arange(len(copies), dtype="i")[:, None, None] * len(src)
            ).reshape(-1, 3)
        )
        layers.append(q.reshape(-1, 8))
        offset += len(src) * len(copies)
    return np.concatenate(layers), np.concatenate(faces), m


def combine(back, body):
    v, f, m = back
    a, b, _ = body
    return np.concatenate([v, a]), np.concatenate([f, b + len(v)]), m


def shot(s, i=0, clock=0, geo=None, width=960, aa=1, rays=3, light=None):
    eye, look, fov, air, time = s.shots[i][:5]
    return draw(
        batch(s) if geo is None else geo,
        (eye, look, fov, air),
        light or time,
        width,
        aa,
        rays,
        s.lights,
        clock=clock,
        smoke=s.smoke,
    )
