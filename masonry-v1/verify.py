"""Validate exported meshes, cards, and optically resolved outlines in the uncompressed bake."""

from collections import Counter
import csv, json, ast
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from bond import layout, outline, union_all
from recipes import configs, names, replace, views
from surfaces import root
import parts


def solid(mesh):
    v = []
    f = []
    n = 0
    for a, b in mesh:
        assert np.isfinite(a).all() and np.max(np.abs(np.linalg.norm(a[:, 3:6], axis=1) - 1)) < 1.0e-5
        assert np.max(np.abs((a[:, 3:6] * a[:, 11:14]).sum(1))) < 1.0e-5
        v.append(a[:, :3])
        f.append(n + b)
        n += len(a)
    points, inv = np.unique(np.vstack(v), axis=0, return_inverse=True)
    faces = inv.flatten()[np.vstack(f)]
    edges = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert np.all(counts == 2), "open edge"
    assert len(np.unique(edges, axis=0)) == len(edges), "inconsistent winding"
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(points),) * 2)
    assert connected_components(graph, directed=False, return_labels=False) == 1
    a, b, c = points[faces].astype(float).transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    assert np.all(np.linalg.norm(normal, axis=1) > 1.0e-10)
    assert np.sum(normal * a) > 0
    return len(faces), float(points[:, 2].min())


def rays(part, view):
    eye = np.array(view["eye"])
    u = np.array(view["look"]) - eye
    d = u / np.linalg.norm(u)
    # Möller–Trumbore intersection of the centre ray with every exported triangle.
    nearest = np.inf
    for v, f in part["mesh"]:
        a, b, c = v[f, :3].astype(float).transpose(1, 0, 2)
        e, g = b - a, c - a
        p = np.cross(d, g)
        s = eye - a
        q = np.cross(s, e)
        dot = lambda x, y: (x * y).sum(1)
        den = dot(e, p)
        with np.errstate(divide="ignore", invalid="ignore"):
            x = dot(s, p) / den
            y = dot(q, d) / den
            t = dot(q, g) / den
        good = (abs(den) > 1e-12) & (x >= 0) & (y >= 0) & (x + y <= 1) & (t > 0)
        if good.any():
            nearest = min(nearest, t[good].min())
    # The intended subject is the wall. A view through the opening may miss.
    assert eye[1] < -0.03 and d[1] > 0 and nearest > 0.34
    assert nearest >= np.linalg.norm(u) - 0.06
    return round(nearest, 6) if np.isfinite(nearest) else "through"


def verify_card(name, near, far):
    card = json.loads((root / (name + ".part.json")).read_text())
    assert card["module"] == "parts.py" and card["name"] == name
    call = ast.parse(card["call"], mode="eval").body
    assert isinstance(call.func, ast.Name) and call.func.id == "wall" and not call.keywords
    part = parts.wall(*(ast.literal_eval(a) for a in call.args))
    for field in ["stand", "size_m", "clear_m"]:
        assert card[field] == near[field] == part[field]
    assert part["sun"] == card["light"]["sun"]
    assert not card.get("seat")
    feet = []
    for x, y, yaw in card["stand"]:
        a = np.deg2rad(yaw)
        forward = np.array([np.cos(a), np.sin(a)])
        lateral = np.array([-forward[1], forward[0]])
        z = part["ground"](x, y)
        # Standing body proxy, 46 cm across shoulders, 30 cm thick, with two soles.
        corners = []
        for side in (-1, 1):
            for s in (-1, 1):
                for t in (-1, 1):
                    p = np.array([x, y]) + (0.10 * side + 0.046 * s) * lateral + 0.124 * t * forward
                    feet.append(abs(z - part["ground"](*p)))
                    corners.extend(
                        [(*p, z), (*([x, y] + 0.23 * s * lateral + 0.15 * t * forward), z + 1.70)]
                    )
        corners = np.asarray(corners)
        assert abs(np.ptp(corners[:, 2]) - 1.7) < 1e-6
        assert corners[:, 1].max() < min(a[:, 1].min() for a, b in part["mesh"])
        assert -y - 0.03 >= part["clear_m"]
    assert max(feet) <= 0.01
    views = [rays(near if j != 2 else far, v) for j, v in enumerate(card["views"])]
    assert 0.396 < views[0] <= 0.501
    return [name, len(feet), max(feet), *views]


def metric(c, key):
    part = parts.wall(key, c.lod)
    size = part["file"].stat().st_size
    mesh = part["mesh"]
    tri, floor = solid(mesh)
    a, f = mesh[0]
    b, g = mesh[1]
    assert len(a) == len(b) and np.array_equal(a[:, [0, 2]], b[:, [0, 2]]) and np.array_equal(f, g[:, ::-1])
    assert np.min(b[:, 1] - a[:, 1]) > 0
    p, q, r = a[f, :3].transpose(1, 0, 2)
    assert np.all(np.cross(q - p, r - p)[:, 1] < 0)
    maxrelief = max(-a[:, 1].min(), b[:, 1].max() - c.thick)
    assert maxrelief <= 0.03 and floor == 0
    assert tri <= (150000 if c.lod == "near" else 5000) and size <= 30000000
    return part, [key, c.lod, tri, size, round(float(maxrelief) * 1000, 4), floor]


def signatures(labels, pixel_area, lo):
    unique = set()
    total = 0
    small = 0
    for j, idx in enumerate(ndimage.find_objects(labels), 1):
        if idx is None:
            continue
        a = labels[idx] == j
        if a.sum() * pixel_area < lo:
            small += 1
            continue
        # Remove translation, scale and reflection. Keep aspect and the whole silhouette.
        h, w = a.shape
        row = np.minimum(h - 1, ((np.arange(128) + 0.5) * h / 128).astype(int))
        col = np.minimum(w - 1, ((np.arange(128) + 0.5) * w / 128).astype(int))
        b = a[np.ix_(row, col)]
        sig = min(np.packbits(g).tobytes() for g in (b, b[::-1], b[:, ::-1], b[::-1, ::-1]))
        unique.add((round(w / h, 3), sig))
        total += 1
    return total, total - len(unique), small


def shapes(c, key):
    cells = layout(c)
    polys = [p for p, r in cells]
    union = union_all(polys)
    assert abs(union.area - sum(g.area for g in polys)) < 1e-10
    assert union.intersection(outline(c, 180)).area < 1e-10
    areas = lambda lo, hi: np.median(
        [p.area for p, r in cells if r == "field" and lo <= p.centroid.y <= hi]
    )
    low = areas(0, 0.81)
    high = areas(1.78, 2.6)
    assert low > high
    archive = root / "work" / (key + ".npz")
    if not archive.exists():
        from wall import bake, resolution

        data = bake(c, resolution(c))
        labels, cover = data[3:5]
    else:
        with np.load(archive) as z:
            labels = z["labels"]
            cover = z["cover"]
    a = (c.w + 2 * c.thick) * c.h * 1.0e6 / labels.size
    full, dup, tiny = signatures(labels, a, 0)
    assert full == len(cells) and not dup, (full, len(cells), dup)
    count = Counter(r for p, r in cells)
    n = dup2 = small = 0
    if c.finish != "bare":
        h, w = labels.shape
        x = (np.arange(w) + 0.5) / w * (c.w + 2 * c.thick) - c.thick
        z = c.h * (1 - (np.arange(h) + 0.5) / h)
        valid = (x >= 0) & (x <= c.w)
        mask = (cover < 128) & valid[None, :]
        mask[np.ix_((z >= c.sill) & (z <= c.spring), abs(x - c.mid) < c.r)] = False
        regions, m = ndimage.label(mask, structure=np.ones((3, 3)))
        n, dup2, small = signatures(regions, a, 100)
        assert n > 0 and not dup2
    return [key, full, count["pin"], dup, n, dup2, small, round(low, 5), round(high, 5)]


def structural(c):
    cells = layout(c)
    polygons = [p for p, role in cells if role == "jamb"]
    wedges = [p for p, role in cells if role in ("key", "wedge")]
    lintels = [p for p, role in cells if role == "lintel"]
    left = max((p for p in polygons if p.centroid.x < c.mid), key=lambda p: p.centroid.y)
    right = max((p for p in polygons if p.centroid.x > c.mid), key=lambda p: p.centroid.y)

    def support(p, q):
        a, b = p.bounds, q.bounds
        return min(a[2], b[2]) - max(a[0], b[0])

    if c.arch:
        assert len(wedges) % 2 == 1 and sum(r == "key" for p, r in cells) == 1
        assert all(a.distance(b) < 0.022 for a, b in zip(wedges, wedges[1:]))
        rests = [wedges[-1], wedges[0]]
    else:
        assert len(lintels) == 1
        rests = lintels * 2
    depth = min(support(a, b) for a, b in zip([left, right], rests))
    assert depth > 0.14
    assert max(a.distance(b) for a, b in zip([left, right], rests)) < 0.02
    return [len(wedges), round(depth, 4)]


def save(name, cols, rows):
    with (root / (name + ".csv")).open("w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(cols.split())
        wr.writerows(rows)


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    counts = []
    cards = []
    masks = []
    for key, c in configs.items():
        near, a = metric(c, key)
        far, b = metric(replace(c, lod="far"), key)
        counts.extend([a, b])
        cards.append(verify_card(key, near, far))
        masks.append(shapes(c, key) + structural(c))
        print(key, a[2:], b[2:], cards[-1][1:], masks[-1][1:], flush=True)
    save("meshes", "name lod triangles bytes protrusion_mm foot_z_m", counts)
    save("cards", "name sole_corners max_gap_m near_hit_m mid_hit_m far_hit_m", cards)
    save(
        "shapes",
        "name stones pins duplicate_stones losses duplicate_losses sub_cm2_specks lower_median_m2 upper_median_m2 arch_units min_bearing_m",
        masks,
    )


if __name__ == "__main__":
    check()
