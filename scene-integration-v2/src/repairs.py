"""Sub-centimetre material offsets, backing for single-sided landscape grids."""

from base import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def close_open(v, f, index, material):
    # Separate connected sheets. Outer skirts stop light leaks on long valleys.
    a = f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    count, group = connected_components(
        coo_matrix((np.ones(len(a)), a.T), shape=(len(v), len(v))), directed=False
    )
    edge_key = np.minimum(a[:, 0], a[:, 1]).astype("i8") * len(v) + a.max(1)
    _, pos, n = np.unique(edge_key, return_index=True, return_counts=True)
    borders = a[pos[n % 2 == 1]]
    out = [v]
    tri = [f]
    offset = len(v)
    for k in np.unique(group[borders[:, 0]]):
        ix = np.flatnonzero(group == k)
        if len(ix) < 160:
            continue
        boundary = borders[group[borders[:, 0]] == k]
        ids, rev = np.unique(boundary.reshape(-1), return_inverse=True)
        side = v[ids].copy()
        d, e = boundary.T
        lo, hi = v[ix, :3].min(0), v[ix, :3].max(0)
        if material == "ledge":
            # A ring has an inner rim and an outer rim. Follow both with a parallel underside.
            grid = v[ix].copy()
            grid[:, 2] -= 0.078
            if np.ptp(grid[:, 0]) < 2.8:
                grid[:, 0] -= 0.063
            out.append(grid)
            local = np.full(len(v), -1, "i")
            local[ix] = np.arange(len(ix)) + offset
            u, w = local[boundary].T
            tri.append(local[f[group[f[:, 0]] == k, ::-1]])
            offset += len(grid)
        else:
            z = lo[2] - 0.21
            side[:, 2] = z
            bottom = side[:1].copy()
            bottom[0, :2] = (lo[:2] + hi[:2]) * 0.5
            out += [side, bottom]
            u, w = rev.reshape(-1, 2).T + offset
            tri.append(np.c_[w, u, np.full(len(w), offset + len(ids))])
            offset += len(side) + 1
        tri.extend([np.c_[e, d, u], np.c_[e, u, w]])
    return np.concatenate(out), np.concatenate(tri).astype("i")


def repair(chunks, index, r):
    if r == 1:
        return chunks
    spacing = read(ROOT / "sources/spacing.json").get(f"{index:02}", {})
    omit = dict(np.load(ROOT / f"sources/loose{index}.npz")) if 2 <= index <= 5 else {}
    out = []
    for k, m, tag, v, f in chunks:
        if m in omit:
            keep = np.ones(len(f), bool)
            keep[omit[m]] = False
            if not keep.any():
                continue
            v, f = subset(v, f[keep])
        if m in spacing:
            v[:, :3] += spacing[m]
        if index in (1, 2, 3, 4, 5, 10) and m in ["soil", "dune", "ledge", "gravel"]:
            v, f = close_open(v, f, index, m)
        out.append((k, m, tag, v, f))
    return out
