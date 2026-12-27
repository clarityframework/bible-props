"""Audit connectivity, openings and masonry in the exported models."""

from collections import defaultdict
import csv
import json
import numpy as np
from scipy.spatial import cKDTree
import shapely as shp
from city import FILES, ROOT, view
from verify import write
from paving import PITCH, PEOPLE
from produce import KINDS
from forms import WOOD, BRONZE


def urban():
    with open(ROOT / "blocks.csv") as fh:
        rows = list(csv.DictReader(fh))
    groups = defaultdict(list)
    labels = []
    centres = []
    levels = []
    edges = {}
    neighbours = defaultdict(set)
    for i, r in enumerate(rows):
        p = np.array(json.loads(r["ring"]))
        labels.append(r["type"])
        centres.append((float(r["x"]), float(r["y"])))
        levels.append(float(r["roof_m"]))
        groups[int(r["block"])].append(shp.Polygon(p))
        for a, b in zip(p, np.roll(p, -1, 0)):
            key = tuple(a), tuple(b)
            assert key not in edges
            if key[::-1] in edges:
                j = edges[key[::-1]]
                assert labels[j] != labels[i] and r["block"] == rows[j]["block"]
                neighbours[j].add(i)
                neighbours[i].add(j)
            edges[key] = i
    assert all(len(neighbours[i]) == int(r["adjacent"]) > 0 for i, r in enumerate(rows))
    assert len(set(labels)) > 12
    assert all(labels[i] != labels[j] for i, j in cKDTree(centres).query_pairs(25))
    counts = list(map(len, groups.values()))
    assert min(counts) >= 5 and max(counts) <= 20
    combined = np.array([shp.union_all(q) for q in groups.values()])
    assert all(g.geom_type == "Polygon" for g in combined)
    for poly, group in zip(combined, groups.values()):
        assert abs(poly.area - sum(g.area for g in group)) < 1e-5
    widths = shp.distance(combined[:, None].copy(), combined.copy())
    np.fill_diagonal(widths, np.inf)
    gaps = widths.min(1)
    assert gaps.min() >= 2 and gaps.max() <= 4
    diff = [abs(levels[i] - levels[j]) for i, other in neighbours.items() for j in other if i < j]
    assert min(diff) > 0
    houses = {(round(x, 4), round(y, 4), name) for (x, y), name in zip(centres, labels)}
    actual = {
        (round(n["translation"][0], 4), round(-n["translation"][2], 4), label)
        for k, label, _, _, _, nodes in view.parts
        if k == "hills" and label in set(labels)
        for n in nodes
    }
    assert len(actual) == len(rows) and houses == actual
    yards = sum(int(r["court"]) for r in rows)
    assert yards > 0
    assert next(len(f) for k, name, mat, v, f, n in view.parts if name == "Well floor") == 2 * yards
    assert next(len(f) for k, name, mat, v, f, n in view.parts if name == "Common wall") == 2 * len(diff)
    return [
        ("houses", len(rows)),
        ("blocks", len(groups)),
        ("types", len(set(labels))),
        ("courtyards", yards),
        ("shared_edges", len(diff)),
        ("min_houses", min(counts)),
        ("max_houses", max(counts)),
        ("min_nearest_m", gaps.min()),
        ("max_nearest_m", gaps.max()),
        ("median_adjacent_height_delta_m", np.median(diff)),
    ]


def examine():
    stones = []
    groups = {}
    openings = []
    gaps = defaultdict(list)
    seen = set()
    visitors = set()
    food = defaultdict(int)
    for k, name, mat, v, f, nodes in view.parts:
        if k == "lane" and name.startswith("Rubble"):
            dims = np.ptp(v.reshape(-1, 8, 15)[:, :, :3], axis=1)
            for t in nodes:
                stones.append(dims[:, [0, 2]] * np.array(t["scale"])[[0, 1]])
        if name.startswith("Courtyard visitor"):
            visitors.update(tuple(n["translation"]) for n in nodes)
        if k == "ascent" and name in KINDS:
            food[name] += len(nodes)
        assert not name.startswith("Wool")
        if name == "Courtyard column":
            assert mat != BRONZE
        if name in ("Reveals", "Shutter light"):
            openings.extend(v[:, :3].reshape(-1, 4, 3))
        if k == "hills" and name.startswith(("Atrium", "Terrace")) and name[-1].isdigit():
            # The first five split boxes form the room and its parapets.
            seen.add(name)
            j = int(name[-2:]) if name[-2:].isdigit() else int(name[-1])
            if j % 7 in (0, 6):
                continue
            # Profile and canopy vertices precede the normal-split bricks.
            a = np.lib.stride_tricks.sliding_window_view(v[:, :3], 24, axis=0)
            sizes = np.ptp(a, axis=-1)
            doors = np.flatnonzero(np.all(np.abs(sizes - [1.137, 0.066, 2.067]) < 0.001, axis=1))
            assert len(doors) == 1, (name, doors)
            start = doors[0]
            door = v[start : start + 24, :3]
            assert abs(np.ptp(door[:, 0]) - 1.137) < 0.001
            right = door[:, 0].max()
            for start in (start + 24, start + 72):
                w = v[start : start + 24, :3]
                if not len(w) or abs(np.ptp(w[:, 0]) - 0.846) > 0.001:
                    continue
                assert abs(w[:, 1].mean() - door[:, 1].mean()) < 0.02
                gaps["rooftop"].extend((w[:, 0].min() - right) * t["scale"][0] for t in nodes)
        if name in ("Vent", "Lane opening", "Wooden door", "Air opening", "Wing door", "Shutter") or (
            name == "Timber gate" and mat == WOOD
        ):
            groups[k, name] = v[:, :3].reshape(-1, 24, 3)
    assert len(seen) == 56
    # Associate openings on the same facade, including illuminated shutters.
    apertures = np.array(openings)
    centre = apertures.mean(1)
    length = np.linalg.norm(apertures[:, 1] - apertures[:, 0], axis=1)
    door = np.abs(length - 1.07) < 0.001
    origins = centre[door, :2].astype(float)
    for j in np.where(~door)[0]:
        delta = origins - centre[j, :2]
        unit = (apertures[j, 1, :2] - apertures[j, 0, :2]) / length[j]
        ortho = np.abs(delta @ np.array([-unit[1], unit[0]]))
        match = ortho < 0.002
        assert match.any()
        gaps["frontage"].append(np.min(abs(delta[match] @ unit)) - (1.07 + length[j]) * 0.5)

    def join(k, a, b, axis):
        doors = groups[k, a]
        if a == "Timber gate":
            doors = doors.reshape(-1, 10, 24, 3)[:, :8].reshape(-1, 192, 3)
        mid = doors.mean(1)
        windows = groups[k, b]
        # Test both adjacent windows, considering only the same side and storey.
        nearest = np.full(len(mid), np.inf)
        for w in windows:
            delta = mid - w.mean(0)
            match = (abs(delta[:, 1 - axis]) < 0.114) & (abs(delta[:, 2]) < 4.2)
            if not match.any():
                assert b in ("Air opening", "Lane opening")
                continue
            dist = (
                abs(delta[match, axis]) - (np.ptp(doors[match, :, axis], axis=1) + np.ptp(w[:, axis])) * 0.5
            )
            nearest[match] = np.minimum(nearest[match], dist)
            gaps[k + "_" + b].append(min(dist))
        if a in ("Wooden door", "Shutter"):
            assert np.isfinite(nearest).all()
        if a == "Wing door":
            assert not np.any(nearest < 0.6)

    for k in ["ascent", "court", "gate", "lane"]:
        join(k, "Timber gate", "Vent", 0)
    join("lane", "Wooden door", "Lane opening", 1)
    join("ascent", "Shutter", "Air opening", 1)
    join("court", "Wing door", "Air opening", 1)
    metrics = []
    for name, spacing in gaps.items():
        print(name, len(spacing), min(spacing), flush=True)
        assert min(spacing) >= 0.6
        metrics.extend([(name + "_checks", len(spacing)), (name + "_min_m", min(spacing))])
    assert sum(len(v) for v in gaps.values()) > len(openings) // 2
    size = np.concatenate(stones)
    print("stones", len(size), size.min(0), size.max(0))
    assert size.min() >= 0.20 and size.max() <= 0.50
    assert 200 <= len(visitors) == PEOPLE <= 600 and min(PITCH) >= 1 and max(PITCH) <= 2
    assert all(food[k] == 13 for k in KINDS)
    return metrics + [
        ("stones", len(size)),
        ("min_stone_m", size.min()),
        ("max_stone_m", size.max()),
        ("visitors", len(visitors)),
        ("pitch_x_m", PITCH[0]),
        ("pitch_y_m", PITCH[1]),
        ("baskets", sum(food.values())),
    ]


if __name__ == "__main__":
    view.setshot(FILES)
    data = urban() + examine()
    write("district", "metric value", [(k, round(float(v), 6)) for k, v in data])
