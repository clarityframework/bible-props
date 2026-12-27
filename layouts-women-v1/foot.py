"""Trace the two lowest shoe patches back onto their actual supporting surface."""

import numpy as np
from model import matrix, geometry, people


def contact(actor, parent):
    # Row coordinates into support axes. Use the same axes on a heeling deck.
    r = matrix(parent).T
    skin = geometry(actor)[0][:, :3]
    local = (skin - actor["at_m"]) @ matrix(actor).T
    shoes = []
    for sign in [-1, 1]:
        mask = sign * local[:, 1] > 0
        if actor["asset"] in ("glean", "kneel"):
            # Kneecaps and turned hem may be lower than the toes behind the body.
            mask &= local[:, 0] < -0.315
        index = np.flatnonzero(mask)
        assert index.size
        j = index[np.argmin(local[index, 2])]
        shoes.append((skin[j] - parent["at_m"]) @ r)
    p, f = geometry(parent)
    p = (p[:, :3] - parent["at_m"]) @ r
    result = []
    for x, y, z in shoes:
        a = p[f]
        mask = (
            (a[:, :, 0].min(1) <= x)
            & (a[:, :, 0].max(1) >= x)
            & (a[:, :, 1].min(1) <= y)
            & (a[:, :, 1].max(1) >= y)
        )
        a = a[mask]
        u = a[:, 1] - a[:, 0]
        v = a[:, 2] - a[:, 0]
        b = [x, y] - a[:, 0, :2]
        det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (b[:, 0] * v[:, 1] - b[:, 1] * v[:, 0]) / det
            t = (u[:, 0] * b[:, 1] - u[:, 1] * b[:, 0]) / det
            h = a[:, 0, 2] + s * u[:, 2] + t * v[:, 2]
        hit = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1.000001) & (h <= z + 0.01)
        if not hit.any():
            raise ValueError((actor["id"], parent["id"], x, y, z))
        result.append(float(z - h[hit].max()))
    return result


def test_contact(d):
    objects = {o["id"]: o for o in d["objects"]}
    for q in objects.values():
        if q["asset"] in people:
            for z in contact(q, objects[q["on"]]):
                yield z
