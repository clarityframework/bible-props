"""Check triangles of actual actors, soles, separate heads and lamp supports."""

import ctypes as C
import sys
from itertools import combinations

import numpy as np

from geometry import combine
from render import ROOT, load, titles


def intersect(a, b, *, height=None):
    if not hasattr(intersect, "fn"):
        fn = C.CDLL(str(ROOT / "contact.so")).relation
        fn.restype = C.c_double
        fn.argtypes = (
            [C.c_int, C.c_void_p, C.c_void_p] * 2 + [C.c_double] * 3 + [C.c_void_p]
        )
        intersect.fn = fn
    v, f = a
    w, g = b
    assert v.shape[1] == w.shape[1] == 9 and f.shape[1] == g.shape[1] == 4
    assert (
        all(x.flags.c_contiguous for x in (v, w, f, g))
        and v.dtype == w.dtype == np.float32
        and f.dtype == g.dtype == np.int32
    )
    ids = np.zeros(2, "i")
    return intersect.fn(
        len(f),
        v.ctypes.data,
        f.ctypes.data,
        len(g),
        w.ctypes.data,
        g.ctypes.data,
        0 if height is None else height,
        0 if height is None else 0.075,
        1e-6,
        ids.ctypes.data,
    )


def gap(tris, p):
    xy = p[:2]
    inside = (
        (tris[:, :, :2].min(1) <= xy + 1e-6) & (tris[:, :, :2].max(1) >= xy - 1e-6)
    ).all(1)
    for t in tris[inside]:
        xy1 = np.vstack((t[:, :2].T, np.ones(3)))
        if abs(np.linalg.det(xy1)) < 1e-10:
            continue
        a = np.linalg.solve(xy1, [*xy, 1])
        if a.min() > -1.0e-5:
            return p[2] - a @ t[:, 2]
    raise ValueError(p)


def floor(s):
    v, f = s["meshes"]["paving" if s["id"] == "apart" else "ground"]
    q = v[f[:, :3], :3]
    return q[(q[:, :, 2] > -0.02).all(1)]


def inspect(s):
    tri = floor(s)
    low = tri[:, :, :2].min(1)
    hi = tri[:, :, :2].max(1)
    failures = []
    data = s["actors"]
    pos = np.array([q["at"] for q in data])
    d = np.linalg.norm(pos[:, None, :2] - pos[None, :, :2], axis=-1)
    near = d < 1.93
    near[np.arange(len(d))[:, None], np.argsort(d, axis=1)[:, 1:5]] = True
    np.fill_diagonal(near, False)
    variant = np.array([q["type"] for q in data])
    same = np.argwhere(near & (variant[:, None] == variant))
    err = []
    for q in data:
        name = q["node"]
        v, f = s["meshes"][name]
        feet = v[np.unique(f[f[:, 3] == 11, :3]), :3]
        x, y, z = q["at"]
        tr = tri[((low <= [x + 1, y + 1]) & (hi >= [x - 1, y - 1])).all(1)]
        for sole in np.array(q["soles"]):
            foot = feet[np.linalg.norm(feet - sole, axis=1) < 0.095]
            assert len(foot) > 0
            err.append(abs(gap(tr, sole)))
            assert abs(foot[:, 2].min() - z) < 0.001
        if v[:, 2].min() < z - 0.001:
            failures.append((name, "low"))
        if q["role"] == "listener":
            err.append(abs(gap(tr, np.array(q["at"]))))
        # Exact signed vertical separation using every projected vertex and edge crossing.
        contact = intersect(
            s["meshes"]["paving" if s["id"] == "apart" else "ground"], (v, f), height=z
        )
        if abs(contact) > 1e-6:
            failures.append((name, "ground", contact))
    cnt = 0
    for i, j in combinations(range(len(data)), 2):
        if d[i, j] > 1.6:
            continue
        a, b = data[i]["node"], data[j]["node"]

        def person(n):
            return combine(
                [
                    s["meshes"][k]
                    for k in (n, n + "-look", "oil-" + n)
                    if k in s["meshes"]
                ]
            )

        if intersect(person(a), person(b)):
            failures.append((a, b))
        cnt += 1
    rests = []
    for fixture in s["light"]["lamps"]:
        k = fixture["owner"]
        cup = s["meshes"]["oil-" + k]
        rest = np.array(fixture["rest"])
        rests.append(abs(rest[2] - cup[0][:, 2].min()))
        if intersect(cup, s["meshes"][k]):
            failures.append((k, "oil"))
    print(
        s["id"],
        "actors",
        len(data),
        "tested pairs",
        cnt,
        "similar",
        len(same),
        "supports",
        len(err),
        "gap mm",
        max(err) * 1000,
        "rests",
        len(rests),
        max(rests, default=0) * 1000,
        "pierce",
        len(failures),
        failures[:16],
        flush=True,
    )
    if len(same):
        print("adjacent", same[:6])
    return (
        not failures
        and not len(same)
        and max(err) < 0.01
        and max(rests, default=0) < 0.001
    )


if __name__ == "__main__":
    result = [inspect(load(k)) for k in sys.argv[1:] or titles]
    assert all(result)
