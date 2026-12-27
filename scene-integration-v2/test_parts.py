"""Test the published calls, ground, actor-to-actor separation and centre rays."""

from parts import *
import re, copy
import parts


def sight(ray, c):
    p = V(c["eye"])
    v = V(c["look"]) - p
    t, k = ray.ids(p, unit(v))
    return float(t[0] / np.linalg.norm(v))


def stand(ray, s, p):
    x, y, a = p
    z = ground(s, x, y)
    # Articulated vertical proxy, soles aligned per foot. Distances are to the actual scene.
    feet = V([[0.097, 0, 0], [-0.097, 0, 0]]) @ yaw(a) + [x, y, z]
    h, ids = ray.ground(feet[:, :2], z + 0.126)
    assert np.min(ids) >= 0
    gaps = np.abs(h - z)
    feet[:, 2] = h
    hips = V([x, y, z + 0.915])
    head = V([x, y, z + 1.70])
    crown = np.tile(head, (2, 1))
    knee = (hips + feet) / 2 + V([0, -0.035, 0]) @ yaw(a)
    body = np.stack([feet, knee, np.tile(hips, (2, 1)), crown], axis=1)
    for j in range(3):
        start = body[:, j] + [0, 0, 0.004]
        w = body[:, j + 1] - start
        t, _ = ray.ids(start, unit(w))
        assert (t >= np.linalg.norm(w, axis=1)).all(), ("obstacle", p, j, t)
    assert max(gaps) <= 0.01, (p, "foot", gaps)
    return max(gaps)


def seat_test(ray, s, c):
    # Contact patches of a seated 1.70 m adult. Hip at +.093 above the cushion.
    x, y, h, yaw_deg = c
    rot = yaw(yaw_deg)
    footprint = (
        np.array([[x, y, h]])
        + np.array([[u, v, 0] for u in (-0.076, 0, 0.076) for v in (-0.061, 0.037)]) @ rot
    )
    z, k = ray.ground(footprint[:, :2], h + 0.18)
    assert (k >= 0).all() and max(abs(z - h)) < 0.01
    both = []
    for side in [-1, 1]:
        pelvis = np.array([x, y, h]) + np.array([side * 0.088, 0, 0.093]) @ rot
        knee = pelvis + np.array([side * 0.02, -0.415, -0.043]) @ rot
        ankle = knee + np.array([0, -0.01, -0.417]) @ rot
        sole = ankle - [0, 0, 0.072]
        probes = (
            sole
            + np.array([[u, v, 0] for u in (-0.038, 0, 0.038) for v in (-0.128, -0.073, 0, 0.044)]) @ rot
        )
        floor, idx = ray.ground(probes[:, :2], 0.17)
        assert (idx >= 0).all() and max(abs(floor - probes[:, 2])) <= 0.01
        for a, b in [(pelvis, knee), (knee, ankle), (pelvis, pelvis + [0, 0, 0.785])]:
            t, j = ray.ids(a, unit(b - a))
            assert t[0] >= np.linalg.norm(b - a)
        both.extend(abs(floor - probes[:, 2]))
    return max(both)


def test(file):
    d = read(file)
    assert d["module"] == "parts.py"
    m = re.fullmatch(r"(room)\(([0-9]+)\)", d["call"])
    assert m
    s = parts.room(int(m[2]))
    ray = Rays(s.place)
    assert np.allclose(np.diff(bounds(s.world(48)), axis=0)[0], d["size_m"], atol=0.00002)
    views = [sight(ray, v) for v in d["views"]]
    assert min(views) > 1.0, ("camera", views)
    gaps = [stand(ray, s, p) for p in d["stand"]]
    assert len(gaps) >= 2
    for p in d.get("seat", []):
        gaps.append(seat_test(ray, s, p))
    return max(gaps), min(views)


if __name__ == "__main__":
    for p in sorted(ROOT.glob("*.part.json")):
        print(p.name, test(p), flush=True)
