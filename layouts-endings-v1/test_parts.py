"""Instantiate the cards and place an actual 1.70 m figure at every standing and sitting mark."""

from parts import *
from ray import draw
import re, importlib


def measure_floor(mesh, o):
    p = points(o)
    q = (p - o["mark_m"]) @ yaw(-o["yaw_deg"])
    gaps = []
    for side in [-1, 1]:
        foot = p[(side * q[:, 0] > 0.038) & (q[:, 2] < 0.081)]
        assert len(foot)
        h = foot[:, 2].min()
        for x, y, z in foot[foot[:, 2] < h + 0.000002]:
            gaps.append(abs(z - below(mesh, x, y, z + 0.058)))
    assert gaps and max(gaps) <= 0.01, gaps
    return max(gaps)


def proxy(n, mesh, p, sitting):
    x, y = p[:2]
    a = p[-1]
    z = below(mesh, x, y, 0.147)
    k = "body_sit" if sitting else "body_still"
    off, ext = scale_info(k)
    ratio = 1 if sitting else 1.70 / ext[2]
    centre = V([x, y, z]) + off * ratio @ yaw(a)
    human = dict(asset=k, size_m=ext * ratio, yaw_deg=a, base_m=centre, mark_m=[x, y, z])
    if sitting:
        assert abs(p[2] - z - 0.445) < 1e-5
        for u in (-0.088, 0, 0.088):
            for v in (-0.061, 0.042):
                pt = V([x, y, 0]) + V([u, v, 0]) @ yaw(a)
                assert abs(below(mesh, *pt[:2], p[2] + 0.15) - p[2]) < 0.001
    else:
        assert abs(points(human)[:, 2].max() - z - 1.70) < 0.000005
    assert abs(z - ground(n, x, y)) < 1.0e-6
    return measure_floor(mesh, human)


def test():
    cards = sorted(ROOT.glob("*.part.json"))
    assert len(cards) == 12
    for file in cards:
        x = json.loads(file.read_text())
        assert x["module"] == "parts.py" and x["kind"] == "place"
        n = int(re.fullmatch(r"scene\(([0-9]+)\)", x["call"])[1])
        d, m = importlib.import_module(x["module"][:-3]).scene(n)
        assert np.allclose(x["size_m"], size(m), atol=0.000001, rtol=0)
        assert x == json.loads(json.dumps(card(n), default=put))

        def test_marks(kind):
            marks = x.get(kind, [])
            if not marks:
                return []
            mesh = floor_mesh(d)
            return [proxy(n, mesh, p, kind == "seat") for p in marks]

        gaps = test_marks("stand") + test_marks("seat")
        for v in x["views"]:
            d["camera"] = dict(eye=v["eye"], look=v["look"], lens_mm=v["lens"])
            _, label = draw(d, 320, 1, 2)
            ids = [i for i, t in enumerate(d["objects"]) if t["role"] == "主役"]
            if n == 12:
                ids = [-1]
            walls = [
                i
                for i, t in enumerate(d["objects"])
                if t["asset"] in ["wall", "lintel", "door", "shadow", "column"] or t["role"] == "縁"
            ]
            assert int(label[90, 160]) not in walls, (file, "occluded")
            assert all((label == i).any() for i in ids)
        print(
            file.name,
            len(gaps),
            round(1000 * max(gaps, default=0), 6),
            round(float(np.isin(label, ids).mean()), 4),
        )


if __name__ == "__main__":
    test()
