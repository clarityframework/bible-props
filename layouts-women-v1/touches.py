"""All human contacts against the posed triangles, including soft proxies."""

from model import geometry, people
from src.intersection import Surface
import numpy as np


def check(d):
    def solid(p):
        v, f = geometry(p)
        a = v[:, :3]
        return Surface(f).update(a), a.min(0), a.max(0)

    humans = [p for p in d["objects"] if p["asset"] in people]
    cache = {p["id"]: solid(p) for p in humans}
    done = set()
    for q in d["objects"]:
        if q["id"] not in cache:
            cache[q["id"]] = solid(q)
        b, x, y = cache[q["id"]]
        for p in humans:
            if p == q or (q["id"], p["id"]) in done:
                continue
            a, l, h = cache[p["id"]]
            if np.any(x > h) or np.any(y < l):
                continue
            n, _ = a.hits(b)
            if n:
                yield (d["code"], p["asset"], q["id"], q["asset"], n)
            done.add((p["id"], q["id"]))


if __name__ == "__main__":
    from design import layout

    for i in range(1, 13):
        for j in range(5):
            for item in check(layout(i, j)):
                print(*item, flush=True)


def grips(d):
    """If closed a further 0.5 mm, each side must meet a hand on the correct level."""
    from model import matrix

    if d["code"][:2] in ("01", "03"):
        kinds = ("glean", "sheaf") if d["code"][:2] == "01" else ("creel", "wrap")
        a, b = [p for p in d["objects"] if p["asset"] in kinds]
        v, f = geometry(a)
        w, g = geometry(b)
        X = Surface(f).update(v[:, :3])
        Y = Surface(g)
        assert X.hits(Y.update(w[:, :3]))[0] == 0
        motion = matrix(a)[0] if kinds[0] == "glean" else np.array([0, 0, 1])
        n, hits = X.hits(Y.update(w[:, :3] - 0.0005 * motion), 1)
        assert n
        if kinds[0] == "glean":
            x, y, z = (v[f[hits[0, 0]], :3].mean(0) - a["at_m"]) @ matrix(a).T
            assert 0.217 < z < 0.351 and y < -0.261
        return
    kinds = {"05": ("bearer", "oil"), "10": ("traveler", "young"), "12": ("bearer", "letter")}
    if d["code"][:2] not in kinds:
        return
    a, b = kinds[d["code"][:2]]
    props = {p["asset"]: p for p in d["objects"]}
    P = props[a]
    v, f = geometry(P)
    X = Surface(f).update(v[:, :3])
    w, g = geometry(props[b])
    Y = Surface(g)
    assert X.hits(Y.update(w[:, :3]))[0] == 0
    for sign in [-1] if a == "traveler" else [-1, 1]:
        shift = matrix(P)[1] * 0.0005 * sign
        n, hits = X.hits(Y.update(w[:, :3] + shift), 4)
        assert n, (d["code"], sign)
        center = v[f[hits[0, 0]], :3].mean(0)
        x, y, z = (center - P["at_m"]) @ matrix(P).T
        if a == "traveler":
            assert 0.684 < z < 0.802 and y > 0.26
        else:
            assert 1.12 < z < 1.24 and y * sign > 0.03 and x > 0.32
