"""Re-read final GLBs, the placement sheets and cards. All checks offline."""

import csv
import json
import ast
import numpy as np
from PIL import Image
from pathlib import Path
import stage
from checks3d import triangle_check
from cards import card
from src.itinerary import path, grid, meters, routes, ports
from src.chart import chart, progress, reveal
from src.geometry import unit


def verify(k):
    obj = json.loads(Path("travel-" + k + ".part.json").read_text())
    assert obj == card(k) and obj["module"] == "stage.py"
    a = ast.parse(obj["call"], mode="eval").body
    assert a.func.id == "make" and len(a.args) == 1
    st = stage.make(ast.literal_eval(a.args[0]))
    assert st.key == k and st.seconds < 60
    assert len(st.mesh) == len(st.data["items"])
    points = []
    parts = 0
    new = 0
    for (n, m, v, f), item in zip(st.mesh, st.data["items"], strict=True):
        assert n == item["name"] and len(f) == item["triangles"] and np.isfinite(v).all()
        xyz = v[:, :3]
        assert np.allclose(np.ptp(xyz, axis=0), item["size_m"], atol=0.0001)
        assert np.allclose((xyz.min(0) + xyz.max(0)) / 2, item["center_m"], atol=0.0001)
        points.append(xyz)
        parts += 1
        new += int(item["source"] == "water plane")
        if n.startswith("Body.head"):
            high = xyz[:, 2].max() - st.data["foot"][2]
            assert abs(high - 1.7) < 0.001
    assert new <= 3 and (parts - new) / parts > 0.8
    assert np.allclose(np.ptp(np.vstack(points), axis=0), obj["size_m"], atol=0.0003)
    # The camera must have an unobstructed first metre. Test all triangles.
    view = obj["views"][0]
    o = np.array(view["eye"])
    d = unit(np.subtract(view["look"], o))
    for n, m, v, f in st.mesh:
        p = v[:, :3][f]
        t = (p - o) @ d
        p = p[(t.min(1) < 1) & (t.max(1) > 0)]
        if not len(p):
            continue
        v0 = p[:, 0]
        e = p[:, 1] - v0
        g = p[:, 2] - v0
        h = np.cross(d, g)
        det = (e * h).sum(1)

        def combine(x, y):
            return (x * y).sum(1) / np.where(abs(det) > 1e-12, det, np.inf)

        s = o - v0
        q = np.cross(s, e)
        u = combine(s, h)
        w = combine(q, d)
        t = combine(q, g)
        assert not ((u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0) & (t < 1)).any(), n
    hits = triangle_check(st)
    assert hits[:3] == [0, 0, 0] and hits[3] > 0 and min(hits[4:]) >= 0 and max(hits[4:]) < 10
    xy, dist = path(k)
    assert np.all(np.diff(dist) > 0)
    p = grid(k).xy(xy)
    assert ((p >= 0) & (p < [918, 440])).all()
    if k == "ascent":
        assert len(dist) == len(meters) and meters[-1] - meters[0] == 960
    if k == "sea":
        assert list(ports) == [x for x in routes[k] if isinstance(x, str)]
        assert [next(f for f in range(120) if reveal(j, f) == 1) for j in range(9)] == [0] + [
            13 * j + 6 for j in range(1, 9)
        ]
    stats = []
    chart(k, 3, 119, stats)
    for j, (label, (x, y, X, Y)) in enumerate(stats):
        for label2, (a, b, A, B) in stats[:j]:
            assert max(a, x) >= min(A, X) or max(y, b) >= min(B, Y), (label, label2)
    assert np.all(np.diff([progress(k, dist, i, 3) for i in range(120)]) >= 0)
    assert st.frame(119, 1).shape == (720, 1280, 3)
    for n in (1, 2, 3):
        with Image.open(f"round{n}/{k}.jpg") as im:
            assert im.size == (1280, 720)
    size = Path(f"models/{k}.glb").stat().st_size
    assert size < 30000000
    return [
        k,
        size,
        round(st.seconds, 4),
        sum(len(q[3]) for q in st.mesh),
        parts,
        parts - new,
        new,
        round(dist[-1], 3),
        len(stats),
        *hits,
    ]


if __name__ == "__main__":
    rows = []
    for key in stage.keys:
        rows.append(verify(key))
        print(*rows[-1], flush=True)
    with open("checks/scenes.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "scene bytes prep_s triangles nodes reused new km labels skin_cloth skin_set cloth_set sole_points min_mm max_mm".split()
        )
        w.writerows(rows)
