"""Build self-contained tiles from existing geometry only."""

import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from geometry import DATA, RIVER, ROOT, combine, compact, export, faces, layers


def close_floor(v, f):
    # Back and skirt of each terrain patch. Keep the original upward triangles intact.
    n = len(v)
    t = f[:, :3]
    edges = np.concatenate([t[:, [j, (j + 1) % 3]] for j in range(3)])
    _, index, count = np.unique(
        np.sort(edges, axis=1), axis=0, return_index=True, return_counts=True
    )
    i, j = edges[index[count == 1]].T
    walls = np.vstack(
        (np.column_stack((j, i, j + n)), np.column_stack((i, i + n, j + n)))
    )
    back = v.copy()
    back[:, 2] = -2
    back[:, 3:6] = [0, 0, -1]
    other = np.vstack((t[:, ::-1] + n, walls))
    return np.vstack([v, back]), np.vstack(
        (f, np.column_stack((other, np.full(len(other), 9, "i"))))
    )


def patch(x):
    return np.searchsorted([-10.8, 0, 11.4], x)


def groups(n, tri):
    e = csr_matrix(
        (np.ones(2 * len(tri), "u1"), (tri[:, :2].ravel(), tri[:, 1:3].ravel())),
        shape=(n, n),
    )
    return connected_components(e, directed=False)[1]


def anchor_fruit(v, m):
    leaves = np.unique(m["Bark"])
    index = cKDTree(v[leaves, :3])
    f = m["Fruit"]
    g = groups(len(v), f)
    ids = np.unique(f)
    order = ids[g[ids].argsort()]
    d, i = index.query(v[:, :3])
    count = 0
    for a in np.split(order, np.flatnonzero(np.diff(g[order])) + 1):
        j = a[np.argmin(d[a])]
        if d[j] > 0.006:
            v[a, :3] += v[leaves[i[j]], :3] - v[j, :3]
            count += 1
    print("fruit contacts adjusted", count)


def river(root, round_no):
    source = root / "eden-v1"
    trees = list(csv.DictReader((source / "trees.csv").open()))
    x = np.array([float(t["x_m"]) for t in trees])
    names = {key: {} for key in RIVER}
    for file in ["valley", "crowns", "distance"]:
        for _, name, v, m in layers(source / "assets" / (file + ".glb")):
            f = faces(m)
            pos = v[:, :3]
            if name == "Surface":
                sel = patch(pos[f[:, :3], 0].mean(1))
            elif name == "Current":
                sel = np.full(len(f), 1)
            elif name in ("Canopy", "Distance"):
                selected = [
                    t for t in trees if (t["lod"] == "near") == (name == "Canopy")
                ]
                regions = np.repeat(
                    [patch(float(t["x_m"])) for t in selected],
                    [int(t["foliage_vertices"]) for t in selected],
                )
                regions = np.pad(regions, (0, len(v) - len(regions)), constant_values=1)
                sel = regions[f[:, 0]]
                anchor_fruit(v, m)
            elif name == "Wood":
                trunks = np.repeat(
                    patch(x),
                    [
                        (1084 if t["lod"] == "near" else 63)
                        + (
                            (378 if t["lod"] == "near" else 90)
                            if t["species"] == "date"
                            else 0
                        )
                        for t in trees
                    ],
                )
                assert len(trunks) == m["Stone"].min()
                stones = pos[m["Stone"].min() : m["Stone"].max() + 1].reshape(-1, 23, 3)
                regions = np.r_[trunks, np.repeat(patch(stones[:, :, 0].mean(1)), 23)]
                sel = np.pad(regions, (0, len(v) - len(regions)), constant_values=1)[
                    f[:, 0]
                ]
            else:
                # A flowering stem and all its petals must stay with the same bank.
                g = groups(len(v), f)
                low = np.full(g.max() + 1, np.inf)
                np.minimum.at(low, g, pos[:, 2])
                base = np.zeros(len(low))
                k = pos[:, 2] == low[g]
                base[g[k]] = pos[k, 0]
                sel = patch(base[g[f[:, 0]]])
            xx, yy, zz = pos.copy().T
            if name != "Current":
                # Meanders are horizontal. Move the land and the plants in one continuous field.
                q = (
                    np.clip((-yy - 0.8) / 3, 0, 1)
                    * np.clip((yy + 23) / 6, 0, 1)
                    * np.exp(-((zz / 2.7) ** 2))
                )
                a = 0.24 + 0.093 * (round_no >= 2)
                pos[:, 0] += (
                    q
                    * a
                    * (
                        np.sin(0.93 * xx + 1.667 * yy)
                        + 0.494 * np.sin(3.04 * xx - 0.53 * yy)
                    )
                )
                pos[:, 1] += q * (a * 1.12) * np.sin(xx * 1.94 + 0.92 * yy)
            if round_no == 3 and name != "Current":
                # Flow around knots. Use the same world displacement on limbs, petioles and fruit.
                h = (
                    np.clip((zz - 1) * 0.68, 0, 1)
                    * np.clip((yy + 6) * 0.36, 0, 1)
                    * np.clip((14 - yy) * 0.18, 0, 1)
                )
                pos[:, 1] += h * (
                    0.112 * np.sin(3.04 * zz + xx * 0.72)
                    + 0.064 * np.sin(1.85 * xx + yy * 2.38)
                )
                pos[:, 2] += h * (
                    0.096 * np.sin(3 * xx + zz + yy)
                    + 0.064 * np.sin(2.37 * yy - xx * 0.667)
                )
            if name == "Surface":
                grid = pos.reshape(347, 369, 3)
                n = np.cross(
                    np.gradient(grid, axis=1), np.gradient(grid, axis=0)
                ).reshape(-1, 3)
                v[:, 3:6] = n / np.linalg.norm(n, axis=1, keepdims=True)
                bank = np.clip((0.36 - zz) / 0.25, 0, 1)
                v[:, 6:9] *= (1 - 0.39 * bank[:, None]) * [0.68, 0.75, 0.815]
            if name == "Herbs":
                v[:, 6:9] *= [0.72, 0.92, 0.627]
            for j, key in enumerate(RIVER):
                if (sel == j).any():
                    names[key][name.lower() + "-" + key] = compact(v, f[sel == j])
    return names


def lane(root, round_no):
    # Use the eight existing olive trees with reduced twig density.
    # The original high-density foreground specimens are not needed at this distance.
    nodes = {}
    for parent, n, v, m in layers(root / "olive-grove-v4/assets/grove.glb"):
        if parent.startswith("Olive"):
            i = int(parent.split()[-1])
            if i <= 4:
                continue
            new = {"Wood": "Bark", "Upper": "Olive", "Fruit": "Fruit"}
            tag = "olive-" + str(i)
            v[:, 6:9] *= [0.89, 1.07, 0.92]
            if round_no == 3:
                xx, yy, zz = v[:, :3].copy().T
                h = np.clip((zz - 0.27) * 0.58, 0, 1)
                v[:, 0] += h * (
                    0.091 * np.sin(3.73 * zz + 1.44 * yy) + 0.03 * np.sin(4.14 * xx)
                )
                v[:, 2] += h * (
                    0.105 * np.sin(xx * 2.171 + yy * 0.821)
                    + 0.057 * np.sin(3.47 * yy + 0.81 * zz)
                )
            nodes.setdefault(tag, []).append(
                (v, faces({new[k]: a for k, a in m.items()}))
            )
        if parent == "Yard":
            # Original root stones before the first courses of the enclosure, no walls or press.
            a = m["Limestone"][: 12 * 27 * 7 * 6]
            assert v[a, 2].max() < 0.24
            nodes["gravel"] = [compact(v, faces({"Stone": a}))]
            nodes["fallen"] = [compact(v, faces({"Litter": m["Litter"]}))]
        if parent == "Floor":
            nodes["path"] = [(v, faces(m))]
    return {k: combine(x) for k, x in nodes.items()}


def make_screen(shapes):
    trees = list(csv.DictReader((ROOT / "trees.csv").open()))
    sel = [
        (12, -14, 19),
        (9, -11.4, 23),
        (14, -9.8, 18.5),
        (28, -6.4, 17.1),
        (10, -4.2, 21),
        (11, -1.1, 19),
        (30, 1.42, 23),
        (52, 3.33, 19.3),
        (22, 5.71, 23),
        (36, 7.41, 17.4),
        (13, 10.91, 19.4),
        (41, 13.16, 17.41),
        (16, 15.84, 21),
        (32, -7.7, 23.3),
    ]
    plants = []
    for row_id, x, y in sel:
        spec = trees[row_id - 1]
        i = RIVER[patch(float(spec["x_m"]))]
        wood, fw = shapes[i]["wood-" + i]
        foliage, ff = shapes[i]["distance-" + i]
        others = [q for q in trees if RIVER[patch(float(q["x_m"]))] == i]
        sizes = [
            (1084 if t["lod"] == "near" else 63)
            + ((378 if t["lod"] == "near" else 90) if t["species"] == "date" else 0)
            for t in others
        ]
        a = sum(sizes[: others.index(spec)])
        trunk = compact(
            wood, fw[(fw[:, 0] >= a) & (fw[:, 0] < a + sizes[others.index(spec)])]
        )
        counts = [
            int(q["foliage_vertices"]) if q["lod"] == "far" else 0 for q in others
        ]
        b = sum(counts[: others.index(spec)])
        leaf = compact(
            foliage, ff[(ff[:, 0] >= b) & (ff[:, 0] < b + counts[others.index(spec)])]
        )
        v, f = combine([trunk, leaf])
        v[:, :3] -= np.array([float(spec[k]) for k in ["x_m", "y_m", "z_m"]])
        v[:, :3] *= 0.94 + 0.045 * (row_id % 5)
        v[:, :3] += [x, y, 0]
        plants.append((v, f))
    return {"return": combine(plants)}


def borders(source, shapes, round_no):
    # Transplant complete grass blades from the river bank. Root every blade on a ray-traced triangle.
    rng = np.random.default_rng(5089)
    src, mat = next(
        (v, m)
        for _, n, v, m in layers(source / "eden-v1/assets/valley.glb")
        if n == "Herbs"
    )
    blades = src[np.unique(mat["Grass"])].reshape(-1, 4, 9)
    assert np.array_equal(mat["Grass"][::2, 0], np.unique(mat["Grass"])[::4])

    def tuft(seeds, gain, n):
        a, b, _ = seeds.T
        q = blades[rng.integers(0, len(blades), len(a) * n)].copy()
        d = q[:, :, :3] - q[:, 0:1, :3]
        stretch = rng.uniform(0.73, 1.46, (len(q), 1, 1)) * gain
        if round_no == 3:
            stretch *= np.repeat(
                0.94 + 0.287 * np.sin(5.27 * a + 2.93 * b) + 0.123 * np.cos(8.69 * b), n
            )[:, None, None]
        q[:, :, :3] = d * stretch
        # Widen the lamina across its midrib, keep both endpoints.
        half = (d[:, 2] - d[:, 1]) * stretch[:, 0, :]
        q[:, 1, :3] -= half * 0.64
        q[:, 2, :3] += half * 0.64
        q[:, :, :3] += np.repeat(seeds, n, axis=0)[:, None, :]
        color = rng.uniform(0.5, 1.09, (len(a), 1, 1)) * [0.845, 1.14, 0.73]
        if round_no == 3:
            gold = np.clip(
                0.35 + 0.67 * np.sin(a * 3.49 + 1.97 * b) + 0.24 * np.cos(b * 7), 0, 1
            )
            color *= np.stack(
                (1 + 1.05 * gold, 0.9 - 0.06 * gold, 0.95 + 0.17 * gold), -1
            )[:, None, :]
        q[:, :, 6:9] *= np.repeat(color, n, axis=0)
        tri = (
            (np.arange(len(q))[:, None, None] * 4 + np.array([[[0, 1, 2], [1, 3, 2]]]))
            .reshape(-1, 3)
            .astype("i")
        )
        return q.reshape(-1, 9), faces({"Grass": tri})

    for k in ("laneW", "laneE"):
        y = rng.uniform(2.02, 15.6, 6021)
        s = -1 if k == "laneW" else 1
        a = rng.uniform(-1, 1, len(y))
        x = s * (
            0.966 + 1.18 * a * a + 0.54 * rng.random(len(y)) + 0.177 * np.cos(y * 2.76)
        ) - 0.35 * np.sin(y * 0.85)
        idx = 0.48 + np.sin(x * 4.1 + y * 0.778) * 0.35 + np.cos(
            5.3 * y + 11 * x
        ) * 0.25 > rng.uniform(0.0, 1, len(y))
        if round_no == 3:
            edge = s * (
                0.19 * np.cos(y * 3.8 - 1.2 * x)
                + 0.14 * np.sin(y + 0.66 * x)
                + 0.17 * np.sin(3.1 * y)
            )
            x += edge + 0.21 * np.sin(x * 7.3 + 1.4 * y) * rng.random(len(y))
            idx &= (
                np.sin(2.86 * x - 2.1 * y) * 0.3
                + 0.39 * np.cos(2.24 * y + 0.74 * x)
                + 0.71
                > rng.random(len(y))
            ) & (abs(x) > 0.42)
        v, f = tuft(
            np.c_[x[idx], y[idx], np.full(idx.sum(), -0.003)],
            1.47 if round_no == 2 else 1.13,
            5,
        )
        shapes[k]["grasses-" + k] = (v, f)
    for key in RIVER:
        v, f = shapes[key]["surface-" + key]
        tri = v[f[:, :3], :3]
        a, b, c = tri.mean(1).T
        shore = tri[
            (c > 0.044)
            & (c < 0.317)
            & (b > -20)
            & (b < 12)
            & (abs(a) < 16)
            & (np.sin(a * 3 + b) * 0.4 + np.cos(b * 4.3 - a) * 0.38 > -0.26)
        ]
        if not len(shore):
            continue
        where = rng.random((len(shore) * 2, 3))
        points = np.einsum(
            "ik,ikj->ij",
            where / where.sum(1, keepdims=True),
            np.repeat(shore, 2, axis=0),
        )
        points[:, 2] -= 0.004
        if len(points) > 3900:
            points = points[rng.choice(len(points), 3900, replace=False)]
        shapes[key]["rushes-" + key] = tuft(points, 1.61 if round_no == 2 else 1.46, 6)


def prepare(source, out=DATA, round_no=3):
    out.mkdir(exist_ok=True, parents=True)
    shapes = river(source, round_no)
    shapes["coppice"] = make_screen(shapes)
    grove = lane(source, round_no)
    plate, fp = grove["path"]
    back = plate.copy()
    back[back[:, 1] < 0, 1] = 15.7
    plate[plate[:, 1] > 0, 1] = 15.7
    shapes["coppice"]["land-return"] = (back, fp)
    for kind in ["fallen", "gravel"]:
        v, f = grove[kind]
        group = groups(len(v), f)
        height = np.full(group.max() + 1, 1e5)
        np.minimum.at(height, group, v[:, 2])
        anchor = v[:, 2] == height[group]
        edge = np.zeros(len(height))
        edge[group[anchor]] = v[anchor, 1]
        far = edge[group[f[:, 0]]] > 15.7
        if far.any():
            shapes["coppice"][kind + "-return"] = compact(v, f[far])
            grove[kind] = compact(v, f[~far])
    for side, tag in enumerate(["laneW", "laneE"]):
        shapes[tag] = {}
        for key, (v, f) in grove.items():
            if key == "path":
                v = v.copy()
                v[(v[:, 0] < 0) if side else (v[:, 0] > 0), 0] = 0
                shapes[tag][key + "-" + tag] = (v, f)
            elif key.startswith("olive-"):
                if int(key[6:]) % 4 in ([3, 0] if side else [1, 2]):
                    shapes[tag][key] = (v, f)
            else:
                g = groups(len(v), f)
                avg = np.bincount(g, v[:, 0]) / np.bincount(g)
                shapes[tag][key + "-" + tag] = compact(
                    v, f[(avg[g[f[:, 0]]] > 0) == side]
                )
    if round_no >= 2:
        borders(source, shapes, round_no)
    for name, d in shapes.items():
        for layer in d:
            if layer.startswith(("surface-", "path-", "land-return")):
                d[layer] = close_floor(*d[layer])
        size = export(out / (name + ".glb"), d)
        print(name, size, sum(len(f) for _, f in d.values()), flush=True)
        assert size < 30_000_000


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("source", type=Path)
    a.add_argument("--out", type=Path, default=DATA)
    a.add_argument("--round", type=int, choices=[1, 2, 3], default=3)
    opt = a.parse_args()
    prepare(opt.source, opt.out, opt.round)
