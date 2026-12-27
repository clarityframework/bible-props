"""Extract lightweight staging assets from local copies of the listed deliveries."""

import os, json, sys
from pathlib import Path
import numpy as np
from mesh import spin, unit, ROOT
from readback import decode

sys.path.append(os.environ["TREE"])
from plant import generate

data = {}
meta = {}


def compact(p, f, threshold):
    if threshold == 0:
        return p, f
    idx = np.unique(
        np.c_[np.rint(p[:, :3] / threshold), p[:, 9]].astype("i"),
        axis=0,
        return_inverse=True,
    )[1].reshape(-1)
    q = np.zeros((idx.max() + 1, 10))
    np.add.at(q, idx, p)
    q /= np.bincount(idx)[:, None]
    q[:, 3:6] = unit(q[:, 3:6])
    f = idx[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 0] != f[:, 2]) & (f[:, 1] != f[:, 2])]
    f = f[np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]]
    ix, f = np.unique(f, return_inverse=True)
    return q[ix], f.reshape(-1, 3)


def closed_torch(v):
    # Copy the envelope of the imported wood and the irregular head, as
    # separate rings of a single closed skin. Avoid open ends after clustering.
    n = 24
    angles = np.arange(n) * 2 * np.pi / n
    radial = np.c_[np.cos(angles), np.sin(angles), angles * 0]
    z = v[:, 2]
    r = np.linalg.norm(v[:, :2], axis=1)
    a = np.arctan2(v[:, 1], v[:, 0])
    rows = []
    faces = []
    for h in [
        0,
        0.308,
        0.673,
        0.692,
        0.717,
        0.737,
        0.756,
        0.771,
        0.791,
        0.81,
        0.834,
        0.858,
        0.879,
        0.89,
        0.901,
        0.918,
        z.max(),
    ]:
        if h < 0.69:
            ring = radial * (0.021 + 0.011 * h / 0.905)
            ring[:, 2] = h
            color = np.tile(v[z < 0.009, 6:9].mean(0), (n, 1))
        else:
            near = np.abs(z - h)
            ix = np.argmin(
                near[:, None] * 2.6
                + 0.42 * (1 - np.cos(angles[None, :] - a[:, None]))
                - r[:, None],
                axis=0,
            )
            ring = radial * r[ix, None]
            ring[:, 2] = h
            color = v[ix, 6:9]
        i = len(rows) * n
        rows.append(np.c_[ring, radial, color, np.full(n, 4.0 if h > 0.88 else 0.0)])
        if i:
            for k in range(n):
                u = i + k
                t = i + (k + 1) % n
                faces.extend([[u - n, t - n, t], [u - n, t, u]])
    for k in range(1, n - 1):
        faces.extend([[0, k + 1, k], [i, i + k, i + k + 1]])
    return np.vstack(rows), np.int32(faces)


def thicken(v, f):
    # The distance asset contains open leaf cards and broken twigs. Give each
    # surface physical thickness, including a strip along its boundary.
    back = v.copy()
    delta = -0.0018 * v[:, 3:6]
    low = v[:, 2] < 0.002
    delta[low, 2] = 0.0018
    back[:, :3] = np.clip(v[:, :3] + delta, v[:, :3].min(0), v[:, :3].max(0))
    back[:, 3:6] *= -1
    e = np.vstack((f[:, :2], f[:, 1:], f[:, [2, 0]]))
    _, ix, num = np.unique(
        np.sort(e, axis=1), axis=0, return_index=True, return_counts=True
    )
    border = e[ix[num % 2 == 1]]
    j, i = border.T
    n = len(v)
    tris = np.vstack((f, f[:, ::-1] + n, np.c_[i, j, i + n], np.c_[i + n, j, j + n]))
    return np.vstack((v, back)), tris


def stems(v, f, key):
    """Connect every distance cluster to a rooted component via short tapered stems."""
    parent = np.arange(len(v))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in f:
        r = root(a)
        parent[root(b)] = r
        parent[root(c)] = r
    labels = np.array([root(i) for i in range(len(v))])
    p = v[:, :3]
    attached = np.isin(labels, np.unique(labels[p[:, 2] == 0]))
    groups = [np.flatnonzero(labels == i) for i in np.unique(labels[~attached])]
    verts = [v]
    faces = [f]
    n = len(v)
    low = p.min(0)
    high = p.max(0)
    distances = np.full(len(p), np.inf)
    closest = np.zeros(len(p), dtype=int)
    batch = np.flatnonzero(attached)
    while groups:
        target = np.flatnonzero(~attached)
        for piece in np.array_split(batch, 1 + len(batch) // 128):
            for block in np.array_split(target, 1 + len(target) // 1024):
                dist = (
                    (p[piece] ** 2).sum(1)[:, None]
                    + (p[block] ** 2).sum(1)[None, :]
                    - 2 * (p[piece] @ p[block].T)
                )
                small = dist.argmin(0)
                d = dist[small, np.arange(len(block))]
                keep = d < distances[block]
                closest[block[keep]] = piece[small[keep]]
                distances[block[keep]] = d[keep]
        j = target[distances[target].argmin()]
        i = closest[j]
        batch = groups.pop(
            next(k for k, g in enumerate(groups) if labels[g[0]] == labels[j])
        )
        attached[batch] = True
        a = p[i]
        b = p[j]
        d = unit(b - a)
        u = unit(np.cross(d, np.eye(3)[abs(d).argmin()]))
        w = np.cross(d, u)
        rad = min(0.00107 if key == "grass" else 0.0051, 0.083 * np.linalg.norm(b - a))
        ring = np.array([u, w, -u, -w])
        colour = [0.147, 0.086, 0.037] if key != "grass" else [0.357, 0.233, 0.136]
        for cut, r in ((0.2, rad), (0.8, rad * 0.71)):
            coords = np.clip(a + (b - a) * cut + ring * r, low, high)
            verts.append(np.c_[coords, ring, np.tile(colour, (4, 1)), np.zeros(4)])
        for k in range(4):
            s = n + k
            t = n + (k + 1) % 4
            faces.append(
                [[i, t, s], [s, t, t + 4], [s, t + 4, s + 4], [s + 4, t + 4, j]]
            )
        n += 8
    return np.vstack(verts), np.vstack(faces)


def pack(key, all, step, root=None, offset=True, vertical=False):
    o = 0
    faces = []
    pts = []
    for v, f in all:
        pts.append(v)
        faces.append(f + o)
        o += len(v)
    v, f = compact(np.vstack(pts), np.vstack(faces), step)
    p = v[:, :3]
    origin = (p.min(0) + p.max(0)) * 0.5
    if not offset:
        origin[:2] = 0
    if vertical:
        # Align the sheaf along the pole and use the foot as the origin.
        p[:, 0] -= 0.094 / 0.905 * (p[:, 2] - 0.893)
        origin[:2] = 0
    origin[2] = p[:, 2].min()
    if key in ("olive", "pine", "grass"):
        p[:, 2] = np.maximum(0, p[:, 2])
        origin[2] = 0
    p -= origin
    # Flattening roots and soles can invert the winding of the bottom cap.
    # Keep it closed and ensure only the lower face meets the ground.
    if key in (
        "figure",
        "walker",
        "warmer",
        "bearer",
        "pine",
        "olive",
        "grass",
        "seated",
    ):
        t = p[f]
        down = (t[:, :, 2].max(1) < 1.0e-6) & (
            np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] > 0
        )
        f[down] = f[down, ::-1]
    if key == "olive":
        v, f = thicken(v, f)
        p = v[:, :3]
    if key in ("olive", "grass", "pine"):
        v, f = stems(v, f, key)
        p = v[:, :3]
    if key == "torch":
        v, f = closed_torch(v)
        p = v[:, :3]
    v[np.linalg.norm(v[:, 3:6], axis=1) < 0.5, 3:6] = [0, 0, 1]
    v[:, 3:6] = unit(v[:, 3:6])
    data[key + "_v"] = np.float32(v)
    data[key + "_f"] = np.int32(f)
    meta[key] = dict(
        size=np.ptp(p, axis=0).round(6).tolist(),
        low=p.min(0).round(6).tolist(),
        high=p.max(0).round(6).tolist(),
        faces=len(f),
    )
    if root is not None:
        meta[key]["wick"] = (root - origin).round(6).tolist()
    print(key, len(f), np.round(np.ptp(p, axis=0), 3), np.round(p.min(0), 3))


def asset(path, key, names, step, player=False, arms=False):
    nodes = decode(Path(path), library=True)[0]
    packets = []
    for n, g in nodes.items():
        if names and n not in names:
            continue
        for m, (v, f) in g.items():
            c = v[:, 12:15].astype(float)
            tag = 0
            if player:
                tag = 1 if n.startswith("Body.") else 2
                if tag == 1:
                    c *= [0.609, 0.47, 0.42]
                if n in ["Body.beard", "Body.hair"]:
                    c[:] = [0.028, 0.014, 0.008]
                if n == "Body.head":
                    c[v[:, 2] > 1.634] = [0.056, 0.028, 0.014]
                if tag == 2:
                    c = c * [0.49, 0.51, 0.53] + np.array([0.063, 0.04, 0.031])
            elif key == "coal":
                c *= 0.64
                if n.startswith("Char_"):
                    tag = 3
            else:
                c *= [0.47, 0.289, 0.163] if key != "stool" else [0.268, 0.123, 0.045]
            p = v[:, :3].astype(float)
            if arms and n in ("Body.arm", "Body.hand", "Sleeves"):
                t = np.clip((1.38 - p[:, 2]) / 0.238, 0, 1)
                if key == "bearer":
                    t[p[:, 0] <= 0] = 0
                a = (-1.198 if key == "bearer" else -1.126) * t * t * (3 - 2 * t)
                y, z = p[:, 1] + 0.012, p[:, 2] - 1.37
                p[:, 1] = y * np.cos(a) - z * np.sin(a) - 0.012
                p[:, 2] = y * np.sin(a) + z * np.cos(a) + 1.37
                p[:, 0] *= 1 - (0.29 if key == "bearer" else 0.55) * t * t
                ny, nz = v[:, 4].copy(), v[:, 5].copy()
                v[:, 4] = ny * np.cos(a) - nz * np.sin(a)
                v[:, 5] = ny * np.sin(a) + nz * np.cos(a)
            packets.append((np.c_[p, v[:, 3:6], c, np.full(len(v), tag)], f))
    pack(key, packets, step, offset=not player)


if __name__ == "__main__":
    for k, n in [
        ("figure", "crook"),
        ("walker", "linen"),
        ("warmer", "linen"),
        ("bearer", "linen"),
        ("seated", "wool"),
    ]:
        asset(
            ROOT / f"out/cast/{n}.glb",
            k,
            None,
            0.016 if k in ("warmer", "bearer") else 0.031,
            True,
            k in ("warmer", "bearer"),
        )
    for k, n in [("jar", "Jar"), ("stool", "Sideboard"), ("dish", "Bowl")]:
        asset(Path(os.environ["LIB156"]) / "models/cell.glb", k, [n], 0.023)
    for k, n in [("seat", "WoodBench"), ("block", "LowBlock"), ("urn", "WaterJar")]:
        asset(Path(os.environ["HOMESET"]) / "House.glb", k, [n], 0.039)
    asset(Path(os.environ["PROP"]) / "models/brazier.glb", "coal", None, 0.024)
    with open(ROOT / "out/fire.raw", "rb") as stream:
        for k, step in [
            ("oil", 0.006),
            ("stand", 0.012),
            ("candle", 0.005),
            ("torch", 0.017),
            ("fire", 0.029),
        ]:
            nv, nf = np.fromfile(stream, "i", 2)
            root = np.fromfile(stream, "f", 3)
            v = np.fromfile(stream, "f", nv * 10).reshape(nv, 10)
            f = np.fromfile(stream, "i", nf * 4).reshape(nf, 4)
            v[:, 9] = 0
            v[np.unique(f[np.isin(f[:, 3], [19, 26]), :3]), 9] = 4
            if k == "fire":
                v[np.unique(f[np.isin(f[:, 3], [17]), :3]), 9] = 3
            pack(k, [(v.astype(float), f[:, :3])], step, root, vertical=k == "torch")
    for k, s, step in [
        ("pine", "cypress", 0.244),
        ("olive", "olive", 0.137),
        ("grass", "dry_grass", 0.025),
    ]:
        meshes, items, _ = generate(s, seed=7, lod="far", wind=0)
        packs = []
        for i, t, yaw, size, _ in items:
            v, f = meshes[i]
            rot = spin(yaw)
            a = np.c_[
                v[:, :3] @ rot.T * size + t,
                v[:, 3:6] @ rot.T,
                v[:, 6:9],
                np.full(len(v), 5 if i else 0),
            ]
            packs.append((a, f[:, :3]))
        pack(k, packs, step, offset=False)
    np.savez_compressed(ROOT / "forms.npz", **data)
    (ROOT / "forms.json").write_text(json.dumps(meta, indent=2) + "\n")
