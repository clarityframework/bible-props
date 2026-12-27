"""Test the published calls, ground, actor-to-actor separation and centre rays."""

from parts import *
import re, importlib, copy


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


def test(file):
    d = read(file)
    mod = importlib.import_module(d["module"][:-3])
    m = re.fullmatch(r"(room)\(([0-9]+)\)", d["call"])
    assert m
    s = getattr(mod, m[1])(int(m[2]))
    ray = Rays(s.place)
    assert np.allclose(np.diff(bounds(s.world(48)), axis=0)[0], d["size_m"], atol=0.00002)
    views = [sight(ray, v) for v in d["views"]]
    assert min(views) > 0.92, ("camera", views)
    gaps = [stand(ray, s, p) for p in d["stand"]]
    assert len(gaps) >= 2 and not d.get("seat")
    return max(gaps), min(views)


if __name__ == "__main__":
    for p in sorted(ROOT.glob("*.part.json")):
        print(p.name, test(p), flush=True)
