"""Geometry and image tests for the substitutions. All tolerances are in metres."""

from collections import Counter
from pathlib import Path
import csv, sys, zipfile
import numpy as np
from PIL import Image
from mesh import V
from audit import check, compare
from build import build
from incise import PAIRS, LEX
from scipy.spatial import cKDTree


def vertices(model):
    return np.vstack([q.p for q in model.parts])


def contact(s, rows):
    shape, instances = s.castings["kneeling"]
    p = vertices(shape)
    tip = p[p[:, 0] < 1.0e-7]
    check(len(instances) == 2 and len(tip) > 0 and tip[:, 2].min() > 1.3, "wing tips")
    sides = [tip @ R.T + c for _, c, R in instances]
    gap = cKDTree(sides[0]).query(sides[1])[0].max()
    check(gap < 1.0e-5 and p[:, 2].min() > -0.001, "kneeling")
    rows.append([s.root, "wing_tip_max_mm", round(gap * 1000, 6)])
    check(not any(q.node == "woven" for q in s.parts), "overlay")
    if s.root != "tent":
        return
    cloth = [q for q in s.parts if q.mat.startswith("woven-")]
    check(len(cloth) == 13, "cloth panels")
    check(
        all(len(q.uv) == len(q.p) and np.isfinite(q.uv).all() for q in cloth),
        "weave coverage",
    )
    tri = np.concatenate([p.p[p.f] for p in cloth])
    e = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    check((np.linalg.norm(e, axis=1) > 1.0e-9).all(), "collapsed face")
    unique = set(tuple(sorted(map(tuple, t))) for t in tri)
    check(len(unique) == len(tri), "coincident fabric")
    rows.append([s.root, "woven_triangles", len(tri)])
    rows.append([s.root, "duplicate_triangles", len(tri) - len(unique)])


def bronze(s, rows):
    u = s.cubit
    room = [q for q in s.parts if q.node == "pavement"]
    overlay = sum(
        q.p[:, 0].min() < 10 * u
        and q.p[:, 0].max() > -10 * u
        and q.p[:, 1].max() > -10 * u
        for q in room
    )
    check(overlay == 0, "porch or hall intersection")
    rows.append([s.root, "overlapping_pavers", overlay])
    shape, instances = s.castings["casting"]
    check(len(instances) == 12, "bronze group")
    p = vertices(shape)
    dirs = []
    bounds = []
    bearing = []
    for group, c, R in instances:
        direction = V(np.rint((R / u)[:2, 0]), int)
        dirs.append(tuple(direction))
        q = (p @ R.T + c) / u + [14, 27, 0]
        r = np.linalg.norm(q[:, :2], axis=1)
        # Flat area up to radius 3.295 less the polygon chord error.
        n = np.sum((abs(q[:, 2] - 2.405) < 0.00001) & (r < 3.29))
        bearing.append(int(n))
        check(
            abs(q[:, 2].min()) < 0.001 and r[p[:, 0] < -0.85].max() < 3.295,
            "level, rump",
        )
        bounds.append((q[:, :2].min(0), q[:, :2].max(0)))
    check(min(bearing) > 0, "no bearing")
    check(
        Counter(dirs) == Counter({(-1, 0): 3, (1, 0): 3, (0, -1): 3, (0, 1): 3}),
        "directions",
    )
    # A positive AABB gap is a lower bound on true separation.
    gap = min(
        np.linalg.norm(np.maximum(0, np.maximum(a - d, c - b)))
        for i, (a, b) in enumerate(bounds)
        for c, d in bounds[:i]
    )
    check(gap > 0, "bronze separation")
    rows.extend(
        [
            [s.root, "oxen_per_direction", 3],
            [s.root, "min_contact_vertices", min(bearing)],
            [s.root, "min_box_gap_mm", round(gap * u * 1000, 4)],
        ]
    )


def pairs(s, rows):
    beams = [
        q
        for q in s.parts
        if q.mat == "cedar"
        and np.ptp(q.p[:, 1]) > 50
        and q.p[:, 2].min() > 19
        and q.p[:, 2].min() < 20
    ]
    seats = []
    for kind in ("main-ox", "flank-ox"):
        shape, inst = s.castings[kind]
        h = 19.445 if kind == "main-ox" else 19.471
        p = vertices(shape)
        check(np.sum(np.abs(p[:, 2] - h) < 0.00001) >= 4, "seat missing")
        for _, c, R in inst:
            matched = [
                q
                for q in beams
                if np.all(q.p[:, :2].min(0) < c[:2])
                and np.all(q.p[:, :2].max(0) > c[:2])
            ]
            check(len(matched) == 1, (kind, c, "beam coverage"))
            seats.append(abs(float(matched[0].p[:, 2].min()) - h))
    check(len(seats) == 72 and max(seats) < 0.01, "beam seat")
    rows.extend(
        [
            [s.root, "beam_seats", len(seats)],
            [s.root, "max_beam_underside_offset_mm", round(max(seats) * 1000, 4)],
        ]
    )


def glazes(s, rows):
    for kind, n in [("lion", 32), ("bull", 8), ("dragon", 4)]:
        block, ins = s.castings["brick-" + kind]
        p = block.parts[0]
        u, v, d = block.layout
        yy = -p.p[:, 1].reshape(u.shape)
        peak = float(np.max(yy - block.bed))
        check(0.03 <= peak <= 0.06 and len(ins) == n, "crest")
        area = np.cross(
            (p.p[p.f[:, 1]] - p.p[p.f[:, 0]]), (p.p[p.f[:, 2]] - p.p[p.f[:, 0]])
        )[:, 1]
        check(
            np.all(area < 0) and abs(area.sum(dtype=float) / 2 + 1) < 1.0e-5,
            "gap or flipped faces",
        )
        edge = yy[(u == 0) | (u == 1) | (v == 0) | (v == 1)]
        check(np.max(abs(edge - 0.008)) < 0.00001, "open panel boundary")
        check(
            np.sum((block.crest > 0.02) & (d < 0.0001)) > 40, "no mortar through relief"
        )
        rows.extend(
            [
                [s.root, kind + "_count", len(ins)],
                [s.root, kind + "_relief_mm", round(1000 * peak, 4)],
            ]
        )
    archive = Path("preview/ot-places-v2.zip")
    with zipfile.ZipFile(archive) as f:
        for k in ("aurochs", "lion", "dragon"):
            im = np.asarray(
                Image.open(f.open("after/babylon_" + k + ".jpg")).convert("RGB"), float
            )
            rgb = im[32:-32, 220:-240]
            dark = int(np.sum(rgb @ V([0.2126, 0.7152, 0.0722]) <= 16))
            check(dark == 0, (k, "black pixels", dark))
            rows.append(["babylon", k + "_dark16", dark])


def inscriptions(s, rows):
    check(not any(q.node == "reading-life" for q in s.parts), "plaque")
    p = [q for q in s.parts if hasattr(q, "cut")]
    keys = [k for q in p for k in q.centers]
    check(len(p) == 3 and len(keys) == 7 and sorted(keys) == sorted(PAIRS), "columns")
    check(len(set(PAIRS.values())) == 7, "duplicate pair")
    check(
        all(abs(q.cut.max() - 0.042) < 0.001 and q.cut.min() == 0 for q in p), "depth"
    )
    counts = Counter(k for x in keys for k in PAIRS[x])
    check(max(counts.values()) <= 2, "repeats")
    words = list(csv.DictReader(Path("inscriptions.csv").read_text().splitlines()))[:14]
    for row, k in zip(words, [k for i in PAIRS for k in PAIRS[i]], strict=True):
        trans, meaning, original, signs = LEX[k]
        check(
            (row["reading"], row["meaning"], row["original"])
            == (trans, meaning, original)
            and signs in row["location"],
            k,
        )
    rows.extend(
        [
            [s.root, "columns", len(keys)],
            [s.root, "max_word_count", max(counts.values())],
        ]
    )


def main():
    rows = []
    for k in ["tent", "temple", "susa", "egypt1450", "egypt1250", "babylon"]:
        s = build(k)
        if k in ("tent", "temple"):
            contact(s, rows)
        if k == "temple":
            bronze(s, rows)
        if k == "susa":
            pairs(s, rows)
        if k.startswith("egypt"):
            inscriptions(s, rows)
        if k == "babylon":
            glazes(s, rows)
        print(k, "OK", flush=True)
    compare("details.csv", "site measurement result", rows, "--record" in sys.argv)


if __name__ == "__main__":
    main()
