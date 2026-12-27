"""Check the positioned triangles, silhouettes and text space."""

import ctypes as C
from itertools import combinations

import numpy as np

from frame import assemble
from geometry import ROOT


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


def conflicts(a):
    found = 0
    bounds = []
    for obj, (v, f) in zip(a["objects"], assemble(a).values(), strict=True):
        lo = v[:, :3].min(0)
        hi = v[:, :3].max(0)
        bounds.append((obj, (v, f), lo, hi))
    for (p, A, al, ah), (q, B, bl, bh) in combinations(bounds, 2):
        if np.min(np.minimum(ah, bh) - np.maximum(al, bl)) < 0.0001:
            continue
        if intersect(A, B):
            found += 1
            print(a["id"], p["id"], p["role"], q["id"], q["role"], flush=True)
    return found


if __name__ == "__main__":
    from compose import compose

    errors = 0
    for i in range(1, 13):
        for k in range(5):
            errors += conflicts(compose(i, k))
    if errors:
        raise RuntimeError(f"{errors} intersections")
    print("All pairs clear")
