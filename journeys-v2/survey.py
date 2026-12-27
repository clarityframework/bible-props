"""Direct measurements in the generated triangle meshes. Called by verify.py."""

from pathlib import Path
from collections import Counter
import itertools, csv
import numpy as np
from mesh import Model, V, X, Y, Z, rz
from view import trace
from tread import ROAD, profile, perpendicular
from banks import LEVEL, NODE, survey
from group import overlaps, SIZES


def save(file, header, rows, write):
    if not write:
        return
    with open(file + ".csv", "w", newline="") as f:
        q = csv.writer(f, lineterminator="\n")
        q.writerow(header.split())
        for row in rows:
            q.writerow([round(float(n), 7) if isinstance(n, (float, np.floating)) else n for n in row])


def silhouette():
    m = Model("standing")
    # Each shoe touches the ground at the ends of an eight-sided sole.
    for side in (-1, 1):
        ankle = X * 0.089 * side
        m.spin(ankle, Z, [(0, 0.042), (0.033, 0.067), (0.075, 0.06)], "hide", 8)
        m.rod(ankle + 0.062 * Z, ankle + 0.94 * Z, 0.067, "cloth", 8)
        m.rod(X * side * 0.178 + Z * 1.368, X * side * 0.247 + Z * 0.86, 0.046, "cloth", 8)
    m.spin(np.zeros(3), Z, [(0.8, 0.159), (1.248, 0.188), (1.347, 0.151), (1.418, 0.078)], "cloth", 10)
    m.spin(np.zeros(3), Z, [(1.39, 0.06), (1.55, 0.106), (1.643, 0.097), (1.70, 0.041)], "skin", 12)
    return np.vstack([p.p for p in m.parts])


def people(s, d, geo, write):
    model = silhouette()
    rays = []
    for x, y, h in d["stand"]:
        floor = s.ground(x, y)
        body = model @ rz(np.radians(h)).T + V([x, y, floor])
        assert abs(np.ptp(body[:, 2]) - 1.7) < 1e-6
        sole = body[body[:, 2] < floor + 0.0001]
        assert len(sole) == 18
        for p in sole:
            rays.append([p + 0.045 * Z, p - 0.045 * Z])
    out = trace(geo, rays).reshape(-1, 2, 9, 2)
    assert np.all(out[:, :, :, 1] >= 0)
    gaps = abs(out[:, :, :, 0] - 0.045).max(-1)
    assert gaps.max() <= 0.01, (s.key, gaps)
    return [[s.key, j + 1, 1.7, *row] for j, row in enumerate(gaps)]


def streams(s, write):
    """Intersect every terrain triangle with the nominal replacement surface."""
    key = s.key
    level = LEVEL[key]
    (water,) = [p for p in s.parts if p.node == NODE[key]]
    (mesh,) = [p for p in s.parts if p.node == "ground"]
    assert abs(water.p[:, 2] - level).max() < 0.000001 and np.ptp(water.alpha) > 0.54
    z = mesh.p[:, 2]
    x1, y1 = water.p[:, :2].min(0)
    x2, y2 = water.p[:, :2].max(0)
    faces = mesh.f[((z[mesh.f].min(1) < level) & (z[mesh.f].max(1) >= level))]
    verts = mesh.p[faces].astype(float)
    valid = (
        (verts[:, :, 0].mean(1) >= x1)
        & (verts[:, :, 0].mean(1) <= x2)
        & (verts[:, :, 1].mean(1) >= y1)
        & (verts[:, :, 1].mean(1) <= y2)
    )
    verts = verts[valid]
    edge = np.roll(verts, 1, axis=1)
    use = (verts[:, :, 2] < level) != (edge[:, :, 2] < level)
    assert (use.sum(1) == 2).all()
    left = verts[use]
    right = edge[use]
    p = left + (right - left) * ((level - left[:, 2]) / (right[:, 2] - left[:, 2]))[:, None]
    assert abs(p[:, 2] - level).max() < 1.0e-6
    a, b = p[::2], p[1::2]
    middle = (a + b) * 0.5
    d, width = survey(key, *middle[:, :2].T)
    assert min(width) >= 0.5 and max(width) <= 2.0
    assert len(middle) > 100
    save(
        key + "-bank",
        "x1_m y1_m x2_m y2_m water_z_m wet_width_m",
        np.column_stack([a[:, :2], b[:, :2], a[:, 2], width]),
        write,
    )
    x, y = water.p[:, :2].astype(float).T
    zx = np.array([s.ground(u, v) for u, v in zip(x, y)])
    depth = np.maximum(level - zx, 0)
    assert np.count_nonzero((depth > 0.01) & (depth < 0.21)) > 75
    save(
        key + "-depth",
        "vertex x_m y_m bed_z_m water_z_m depth_m alpha",
        (
            (i, u, v, b, level, h, alpha)
            for i, (u, v, b, h, alpha) in enumerate(zip(x, y, zx, depth, water.alpha))
        ),
        write,
    )
    return [key, NODE[key], level, len(a), min(width), max(width), len(depth), max(depth)]


def details(s, write):
    if s.key == "passage":
        f = V(s.burial)
        assert np.all((f[:, 5] >= 0.2) & (f[:, 5] <= 0.5))
        assert len(f) == sum(p.node == "scree" for p in s.parts)
        save("burial", "x_m y_m surface_m lowest_m highest_m buried_fraction", s.burial, write)
    if s.key == "assembly":
        assert len(s.plan) == 50 and set(p[2] for p in s.plan) == set(SIZES)
        assert max(abs(t) for _, _, _, t in s.plan) < np.radians(20)
        assert not any(overlaps(a, b) for a, b in itertools.combinations(s.plan, 2))
        assert len({row[5] for row in s.ages}) == 12
        assert len(s.copies["ceramics"]) >= 50 and len(s.lights) == 10
        save("tents", "index x_m y_m scale yaw_deg fabric repairs", s.ages, write)
    if s.key == "via":
        assert len(s.copies["botany-cypress"]) == 4 and len(s.copies["umbrella-pine"]) == 3
        assert (
            len(s.copies["botany-thorn"]) >= 6
            and len({p.node for p in s.parts if p.node.startswith("tomb-")}) == 3
        )
    if s.key == "snow":
        assert (
            "botany-cypress" not in s.copies
            and len(s.copies["winter-bare"]) == 6
            and len(s.copies["winter-fir"]) == 9
        )
        assert any(p.node == "winter-fir" and p.mat == "snow" for p in s.parts)


def paths(s):
    if s.key not in ROAD:
        return []
    y = np.arange(-4.0, 77.99, 0.125)
    w, edge, drop = profile(s, y)
    assert min(w) >= 0.6 and max(w) <= 2.5 and np.ptp(w) > 1.0
    assert min(edge) >= 0.30 and max(edge) <= 0.80
    assert min(drop) >= 0.01 and max(drop) <= 0.05
    return [
        [s.key, s.axis(q).item(), q, i, j, k]
        for q, i, j, k in zip(y, w, edge, drop)
        if s.key != "ferry" or q < 21 or q > 42
    ]


class Reports:
    def __init__(self):
        self.sections = []
        self.stands = []
        self.banks = []

    def add(self, s, d, geo, write):
        self.sections.extend(paths(s))
        self.stands.extend(people(s, d, geo, write))
        details(s, write)
        if s.key in LEVEL:
            self.banks.append(streams(s, write))

    def finish(self, write):
        assert len(self.stands) == 90 and len(self.banks) == 2
        save("profiles", "scene x_m y_m nominal_width_m blend_m crown_to_centre_m", self.sections, write)
        save("soles", "scene index height_m max_left_m max_right_m", self.stands, write)
        save(
            "banks",
            "scene removable_node water_z_m segments wet_min_m wet_max_m samples deepest_m",
            self.banks,
            write,
        )
        print(
            "Profiles",
            len(self.sections),
            "stands",
            len(self.stands),
            "largest contact error",
            max(max(r[-2:]) for r in self.stands),
        )
