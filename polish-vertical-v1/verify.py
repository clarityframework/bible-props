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
from src.geometry import unit


def verify(k):
    obj = json.loads(Path("upright-" + k + ".part.json").read_text())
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
        if st.runner and n == st.mesh[st.runner[0]][0]:
            xyz = st.runner[1][:, :3]
        assert np.allclose(np.ptp(xyz, axis=0), item["size_m"], atol=0.0001)
        assert np.allclose((xyz.min(0) + xyz.max(0)) / 2, item["center_m"], atol=0.0001)
        points.append(xyz)
        parts += 1
        new += int(item["source"].startswith("new:"))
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
    head = next(v[:, :3] for n, m, v, f in st.mesh if n.startswith("Body.head."))
    cam, size = stage.photo(view, 1080)
    u, v = stage.project(head.mean(0)[None], cam, size)[0]
    assert 0.02 < u < 0.98 and 0.02 < v < 0.98
    arr = st.frame(119, 270, 2, 3)
    assert arr.shape == (480, 270, 3) and np.ptp(arr) > 70
    for n in (1, 2, 3):
        with Image.open(f"round{n}/{k}.jpg") as im:
            assert im.size == (1080, 1920)
            im.verify()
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
        round(high, 5),
        round(u, 5),
        round(v, 5),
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
            "scene bytes prep_s triangles nodes reused new head_height_m head_x head_y skin_cloth skin_set cloth_set sole_points min_mm max_mm".split()
        )
        w.writerows(rows)
