"""Sample actual triangle heights at the centres of proposed standing spots."""

import numpy as np


def adjust(s):
    if s.root == "roofs":
        # Ground-level door markers are not staging positions on a roof.
        s.slots = [r for r in s.slots if r[0] == "scale-roof"]
        home = next(p for p in s.parcels if p[0] == "Home-006")
        x, y = home[2:4]
        for j, (dx, dy) in enumerate(
            [(-1.419, -1.38), (-3.277, -0.579), (-2.36, -1.42), (-5.272, -0.671)]
        ):
            s.slots.append(("roof-%02d" % j, x + dx, y + dy, 6.15, 0, 1.7))
        return
    surfaces = {"track", "flags", "roadbed", "rain-channel", "underfoot"}
    tri = np.concatenate([m.p[m.f] for m in s.parts if m.node in surfaces]).astype(
        float
    )
    a = tri[:, 0]
    ab = tri[:, 1] - a
    ac = tri[:, 2] - a
    det = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    mask = abs(det) > 1.0e-10
    a, ab, ac, det = (v[mask] for v in [a, ab, ac, det])

    def height(x, y):
        x0 = x - a[:, 0]
        y0 = y - a[:, 1]
        u = (x0 * ac[:, 1] - y0 * ac[:, 0]) / det
        v = (y0 * ab[:, 0] - x0 * ab[:, 1]) / det
        hit = (u >= -1.0e-6) & (v >= -1.0e-6) & (u + v <= 1 + 1.0e-6)
        if not np.any(hit):
            raise ValueError("no surface at " + str((x, y)))
        return np.max((a[:, 2] + ab[:, 2] * u + ac[:, 2] * v)[hit])

    def fit(row):
        key, x, y, z, heading, h = row
        if s.root == "outside":
            # Staging positions follow the meandering road centre.
            x = float((np.sin(0.197 * y) - np.sin(0.071 * y)) * 0.112 * y)
        return key, x, y, height(x, y), heading, h

    s.slots = [fit(r) for r in s.slots]
    solids = [p for p in s.parts if p.node == "scale-1700mm"]
    pts = np.concatenate([p.p for p in solids])
    x, y, z = (pts.min(0) + pts.max(0)) * 0.5
    lift = height(x, y) - pts[:, 2].min()
    for p in solids:
        p.p[:, 2] += lift
    s.slots.append(("scale", x, y, float(pts[:, 2].min() + lift), 0.0, 1.7))
