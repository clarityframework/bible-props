"""Connectivity and coplanar pairs of the actual tessellation, in metres."""

from pathlib import Path
from collections import Counter
import ctypes as C
import numpy as np
from functools import lru_cache


@lru_cache(None)
def library():
    dll = C.CDLL(str(Path(__file__).with_name("libbonds.so").resolve()))
    p, i = C.c_void_p, C.c_int
    dll.bonds.argtypes = [i, p, p, i, p, p]
    return dll


def surface(s):
    owner = np.repeat(np.arange(len(s.parts)), [len(p.f) for p in s.parts])
    tris = np.concatenate([p.p[p.f] for p in s.parts])
    return np.ascontiguousarray(tris, "f"), owner


def audit(tris, nearest=False):
    n = len(tris)
    ids = np.zeros(n, "i")
    pairs = np.zeros((n, 2), "i")
    gap = np.zeros((n + 1, 8), "d") if nearest else None
    count = library().bonds(
        n, tris.ctypes.data, ids.ctypes.data, n, pairs.ctypes.data, gap.ctypes.data if nearest else None
    )
    assert 0 <= count <= n
    if nearest:
        gap = gap[: np.argmax(gap[:, 0] < 0)]
    return ids, pairs[:count], gap


def describe(s, detail=0):
    tris, owner = surface(s)
    ids, pairs, gap = audit(tris, True)

    def key(i):
        p = s.parts[owner[int(i)]]
        return p.node + "/" + p.mat

    kinds = Counter(tuple(sorted((key(a), key(b)))) for a, b in pairs)
    d = np.linalg.norm(gap[:, 2:5] - gap[:, 5:], axis=1)
    print(
        s.root,
        len(tris),
        "overlaps",
        len(pairs),
        "loose",
        len(gap),
        "max",
        d.max(initial=0).round(4),
        flush=True,
    )
    print("same", sum(owner[i] == owner[j] for i, j in pairs), kinds.most_common(5))
    print("free", Counter(key(i) for i in gap[:, 0]).most_common(10))
    for j in np.argsort(-d)[:detail]:
        i, k, *xyz = gap[j]
        print("%7.2f" % (d[j] * 1000), owner[int(i)], key(i), np.round(xyz, 4), key(k))
    return gap


if __name__ == "__main__":
    import sys
    from build import make, YEARS

    for k in sys.argv[1:] or YEARS:
        describe(make(k), 14)


def seat(s, owner, ids, gap):
    # Boruvka step. Translate a whole island onto its neighbour using a
    # vertex/triangle witness. Anchor the largest mesh of each tree.
    count = np.bincount(ids[ids >= 0])
    links = {}
    for a, b, *q in gap:
        i, j = ids[int(a)], ids[int(b)]
        d = np.subtract(q[3:], q[:3])
        links.setdefault(i, []).append((j, -d))
        links.setdefault(j, []).append((i, d))
    offsets = {}
    for root in sorted(links, key=lambda x: -count[x]):
        if root in offsets:
            continue
        offsets[root] = np.zeros(3)
        visited = [root]
        for i in visited:
            for j, delta in links[i]:
                if j not in offsets:
                    visited.append(j)
                    offsets[j] = offsets[i] + delta
    h = np.zeros((len(count) + 1, 3))
    for i, d in offsets.items():
        h[i] = d
    mask = np.flatnonzero((h[ids] != 0).any(1))
    first = np.cumsum([0] + [len(p.f) for p in s.parts])
    for i in np.unique(owner[mask]):
        p = s.parts[i]
        comps = ids[first[i] : first[i + 1]]
        groups = np.unique(comps[comps >= 0])
        if len(groups) == 1:
            # Translate unused end-ring vertices together with the cap.
            p.p += h[groups[0]]
            continue
        for g in groups:
            if g != -1 and np.linalg.norm(h[g]):
                p.p[np.unique(p.f[comps == g])] += h[g]
    return np.linalg.norm(h, axis=1).max(initial=0.0)


def dress(s, triangles, owner, pairs, step):
    # Cover conflict edges. Extend a bearing face into a joint (a fraction
    # of a mm). Share its new plane across all coincident corner positions.
    ab = owner[pairs]
    if (ab[:, 0] == ab[:, 1]).any():
        ix = ab[ab[:, 0] == ab[:, 1], 0]
        raise ValueError(
            ("Self overlap", Counter((s.parts[i].node, s.parts[i].mat, i) for i in ix).most_common(10))
        )
    by_part = {}
    for i, (a, b) in enumerate(ab):
        by_part.setdefault(a, []).append((b, pairs[i, 0]))
        by_part.setdefault(b, []).append((a, pairs[i, 1]))
    done = set()
    for i in sorted(by_part, key=lambda i: (-len(by_part[i]), i)):
        faces = [t for j, t in by_part[i] if j not in done]
        if not faces:
            continue
        done.add(i)
        p = s.parts[i].p
        center = p.mean(0, dtype=float)
        a, b, c = triangles[faces].astype(float).transpose(1, 0, 2)
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n, axis=1)[:, None]
        n *= (1 - 2 * ((n * (a - center)).sum(1) < 0))[:, None]
        # A colour for each piece, stable across platforms and build order.
        h = 0.000156 + 0.00018 * ((i * 53 + step * 31) % 127) / 127
        planes = set()
        delta = np.zeros_like(p)
        for q, v in zip(a, n):
            key = (*v.round(4), round(q @ v, 5))
            if key in planes:
                continue
            planes.add(key)
            mask = abs((p - q) @ v) < 0.000013
            delta[mask] += v * h
        p += delta


def fit(s, log=False):
    moves = []
    for step in range(14):
        tri, o = surface(s)
        ids, pairs, gap = audit(tri, True)
        if log:
            print(s.root, step, "pairs", len(pairs), "loose", len(gap), flush=True)
        if not len(pairs) and not len(gap):
            return moves
        shift = 0.0
        if len(gap):
            shift = seat(s, o, ids, gap)
        if len(pairs):
            dress(s, tri, o, pairs, step)
        moves.append([step, len(pairs), len(gap), round(shift, 7)])
    raise ValueError((s.root, "unseated", len(gap), len(pairs)))


def finish(s, write=False, log=False):
    import hashlib

    v = np.concatenate([p.p for p in s.parts])
    f = np.concatenate([p.f for p in s.parts])
    sig = hashlib.sha256(v.tobytes() + f.tobytes()).hexdigest()
    folder = Path(__file__).with_name("seating")
    target = folder / (s.root + ".npz")
    if not write and target.exists():
        with np.load(target, allow_pickle=False) as z:
            if str(z["signature"]) == sig:
                v[z["indices"]] = z["positions"]
                ptr = 0
                for p in s.parts:
                    p.p[:] = v[ptr : ptr + len(p.p)]
                    ptr += len(p.p)
                return z["progress"].tolist()
    moves = fit(s, log)
    if write:
        folder.mkdir(exist_ok=True)
        out = np.concatenate([p.p for p in s.parts])
        ii = np.flatnonzero((v != out).any(1))
        np.savez_compressed(target, signature=sig, indices=ii, positions=out[ii], progress=np.array(moves))
    return moves
