"""Recreate from each data card. Verify exported faces, support, and unobstructed views."""

import importlib
import json
import sys

import numpy as np

from build import card, ground, spec
from mesh import Form
from parts import ROOT, load_glb, unit, yaw
from preview import draw
from works import A, aim


def height(t, x, y, upper):
    a = t[:, :, 0]
    b = t[:, :, 1]
    sample = t[(a.min(1) <= x) & (a.max(1) >= x) & (b.min(1) <= y) & (b.max(1) >= y)]
    p, q, r = sample.transpose(1, 0, 2)
    q = q - p
    r = r - p
    den = q[:, 0] * r[:, 1] - r[:, 0] * q[:, 1]
    den[abs(den) < 1.0e-11] = np.nan
    u = ((x - p[:, 0]) * r[:, 1] - (y - p[:, 1]) * r[:, 0]) / den
    v = (q[:, 0] * (y - p[:, 1]) - q[:, 1] * (x - p[:, 0])) / den
    z = p[:, 2] + u * q[:, 2] + v * r[:, 2]
    good = z[(u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.00001) & (z < upper)]
    assert len(good), (x, y, upper)
    return float(max(good))


def distance(t, eye, view):
    p, q, r = t.transpose(1, 0, 2)
    q = q - p
    r = r - p
    a = np.cross(view, r)
    b = eye - p
    c = np.cross(b, q)

    def dot(u, v):
        return (u * v).sum(1)

    d = dot(q, a)
    d[abs(d) < 1.0e-9] = np.nan
    u = dot(b, a) / d
    v = dot(view, c) / d
    w = dot(r, c) / d
    return float(w[(u >= 0) & (v >= 0) & (u + v <= 1) & (w > 0)].min(initial=1e5))


def figure(s, tri, key, x, y, angle, seat=None, water=None):
    f = Form("Scale")
    c = [0.113, 0.187, 0.211] if water is None else [0.89, 0.877, 0.78]
    if water is not None:
        f.mat.glow = 0.433
    foot = ground(x, y, key) if water is None else water
    origin = foot if seat is None else seat
    hips = 0.909 if seat is None else 0.104
    f.oval([0, 0, hips + 0.278], [0.134, 0.227, 0.331], c, 13, 15)
    f.rod([0, 0, hips + 0.539], [0, 0, hips + 0.648], 0.065, c)
    f.oval([0.021, 0, hips + 0.661], [0.108, 0.094, 0.1300338], c, 17, 13)
    f.oval([0, 0, hips], [0.133, 0.167, 0.10403], c)
    err = []
    for side in [-1, 1]:
        y0 = 0.109 * side
        ankle = 0.026 if seat is None else 0.863
        zfoot = 0 if seat is None else -origin
        knee = [0.03 if seat is None else 0.419, y0, 0.483 if seat is None else 0.27]
        f.rod([0, y0, hips], knee, 0.092, c, 11, 0.061)
        f.rod(knee, [ankle, y0, zfoot + 0.069], 0.065, c, 11, 0.045)
        f.plank([ankle + 0.073, y0, zfoot + 0.037], [0.226, 0.086, 0.074], c)
        f.rod([0, 0.19 * side, hips + 0.488], [0, 0.265 * side, hips + 0.183], 0.058, c)
        f.rod(
            [0, 0.265 * side, hips + 0.183],
            [
                0.073 if seat is None else 0.268,
                0.239 * side,
                hips - 0.122 if seat is None else hips + 0.202,
            ],
            0.048,
            c,
        )
        if water is None:
            for dx in [0.005, 0.103, 0.173]:
                px, py, _ = yaw(angle) @ [ankle + dx, y0, 0] + [x, y, 0]
                err.append(abs(height(tri, px, py, foot + 0.217) - foot))
    if seat is not None:
        err.append(abs(height(tri, x, y, seat + 0.25) - seat))
    p = f.part("Scale").place([x, y, origin, angle])
    if seat is None:
        assert abs(np.ptp(p.pos[:, 2]) - 1.7) < 0.0001
    s.parts["Scale-" + str(len(s.parts))] = p
    worst = max(err, default=0)
    assert worst < 0.01, (key, x, y, worst)
    return worst


def verify(key):
    item = json.loads((ROOT / (key + ".part.json")).read_text())
    assert (
        item["module"] == spec[key][0].__module__ + ".py" and item["call"] == key + "()"
    )
    mod = importlib.import_module(item["module"][:-3])
    s = getattr(mod, item["call"][:-2])()
    assert card(key, s) == item
    path = ROOT / "models" / (key + ".glb")
    assert path.stat().st_size < 30000000
    obj = load_glb(path, key)
    assert np.allclose(obj.bounds[1] - obj.bounds[0], item["size_m"], atol=1e-4, rtol=0)
    assert len(obj.f) == sum(len(p.f) for p in s.parts.values())
    tri = obj.pos[obj.f[:, :3]]
    assert np.isfinite(tri).all()
    clear = []
    for v in item["views"]:
        eye = A(v["eye"])
        axis = A(v["look"]) - eye
        d = distance(tri, eye, unit(axis))
        assert d > 0.66 * np.linalg.norm(axis) and d > 0.85, (key, d, axis)
        clear.append(round(d, 3))
    checks = []
    for pt in item.get("stand", []):
        checks.append(figure(s, tri, key, *pt))
    for x, y, z, a in item.get("seat", []):
        checks.append(figure(s, tri, key, x, y, a, z))
    if key in ("refuge", "abyss"):
        figure(
            s, tri, key, -0.658, 1.413, 39, water=0.109 if key == "refuge" else 1.726
        )
    print(
        key,
        "support",
        len(checks),
        "worst mm",
        round(1000 * max(checks, default=0), 5),
        "sight m",
        clear,
        flush=True,
    )
    if "--scale" in sys.argv:
        out = ROOT / "work" / "scale"
        out.mkdir(parents=True, exist_ok=True)
        for j, v in enumerate(s.views):
            im, pix = draw(aim(s, j), 768, 2, 4)
            im.save(out / (key + str(j) + ".jpg"), quality=94)


if __name__ == "__main__":
    for key in [k for k in sys.argv[1:] if not k.startswith("--")] or spec:
        verify(key)
