"""Regenerate from part descriptors, then probe the shipped geometry in metres."""

import ast
import importlib
import inspect
import sys

from build import INFO, card
from mesh import spin, unit
from render import ROOT, Stage, V, ct, json, np, ptr
from views import ANGLES, SHOTS


def call(c):
    module = importlib.import_module(c["module"].removesuffix(".py"))
    tree = ast.parse(c["call"], mode="eval").body
    func = getattr(module, tree.func.id)
    args = {k.arg: ast.literal_eval(k.value) for k in tree.keywords}
    assert args == {k: v.default for k, v in inspect.signature(func).parameters.items()}
    return func(**args)


def check(loc):
    c = json.loads((ROOT / "src" / (loc + ".part.json")).read_text())
    p = call(c)
    assert c == json.loads(json.dumps(card(loc, p)))
    size = (ROOT / "models" / (loc + ".glb")).stat().st_size
    assert 0 < size <= 30_000_000
    a = Stage(loc)
    a.lib.floorHeight.restype = ct.c_float
    assert sorted(a.nodes) == sorted(p.data)
    for part, mats in a.nodes.items():
        for key, (v, f) in mats.items():
            assert np.isfinite(v).all() and f.min() >= 0 and f.max() < len(v)
            assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=0.0001)
            assert np.allclose(np.linalg.norm(v[:, 6:9], axis=1), 1, atol=0.0001)
            assert np.all((v[:, 12:] >= 0) & (v[:, 12:] <= 1))
            model = p.data[part][key]
            assert np.max(abs(p.world(part, model[0]) - v[:, :3])) < 0.0001
            assert np.array_equal(model[-1], f)
    assert np.allclose(c["size_m"], np.ptp(a.v[:, :3], axis=0), atol=0.0001)
    up = np.float32([0, 0, 1])
    misses = []
    errors = []
    count = 0

    def clear(q, r, limit):
        q, r = np.float32(q), np.float32(r)
        return bool(a.lib.visible(ptr(q), ptr(r), ct.c_float(limit)))

    def sample(x, y, z):
        q = np.float32([x, y, z + 0.163])
        return a.lib.floorHeight(ptr(q))

    floor = getattr(p, c["ground"].split("(")[0])

    def figure(row, seated):
        nonlocal count
        x, y, *rest, yaw = row
        m = spin(np.deg2rad(yaw))
        z = floor(x, y)

        def place(dx, dy, h):
            return m @ [dx, dy, h] + [x, y, z]

        if seated:
            height = rest[0]
            assert abs(sample(x, y, height) - height) < 0.01, (loc, "seat", row)
            assert 0.398 <= height - z <= 0.465
            # The same 1.70 m figure, hips and knees flexed through 90 degrees.
            rings = [
                (0.176, 0.106, 0.464, 0.953, 0),
                (0.233, 0.119, 0.801, 1.173, 0),
                (0.104, 0.1, 1.124, 1.304, -0.028),
                (0.166, 0.215, 0.471, 0.548, -0.225),
                (0.159, 0.075, 0.109, 0.487, -0.413),
            ]
        else:
            rings = [
                (0.12, 0.1, 0.024, 1.696, 0),
                (0.172, 0.137, 0.265, 1.42, 0),
                (0.254, 0.143, 0.786, 1.448, 0),
                (0.101, 0.105, 1.419, 1.7, 0),
            ]
        for sign in [-1, 1]:
            foot = -0.43 if seated else 0
            for dx, dy in [(0, 0), (-0.024, -0.085), (0.024, -0.085), (0, 0.067)]:
                u, v, _ = place(sign * 0.105 + dx, foot + dy, 0)
                actual = sample(u, v, z)
                errors.append(abs(actual - z))
                if abs(actual - z) > 0.01 or abs(actual - floor(u, v)) > 0.01:
                    misses.append(("sole", row, round(u, 4), round(v, 4), round(actual - z, 5)))
        for w, d, lo, hi, cy in rings:
            for angle in np.arange(20) * np.pi / 10:
                q = place(w * np.cos(angle), cy + d * np.sin(angle), lo)
                count += 1
                if not clear(q, up, hi - lo):
                    misses.append(("body", row, q.round(3).tolist()))
                    break

    for row in c["stand"]:
        figure(row, False)
    for row in c["seat"]:
        figure(row, True)
    for v in c["views"]:
        eye, look = V(v["eye"]), V(v["look"])
        direction = unit(look - eye)
        # Exact centre to gaze point, plus a near-plane grid to reject an embedded lens.
        if not clear(eye, direction, np.linalg.norm(look - eye)):
            misses.append(("occluded", v["preset"]))
        side = unit(np.cross(direction, [0, 0, 1]))
        for t in (-0.45, 0, 0.45):
            for u in (-0.25, 0, 0.25):
                d = unit(direction * v["lens"] / 36 + side * t + np.cross(side, direction) * u)
                if not clear(eye, d, 0.12):
                    misses.append(("wall", v["preset"]))
    for shot, angle in ANGLES.items():
        name, eye, look, _, _ = SHOTS[shot]
        if loc == name:
            a = Stage(loc, angle)
            if not clear(eye, unit(V(look) - eye), np.linalg.norm(V(look) - eye)):
                misses.append(("alternate", shot))
    # Hinge transform sampled in 1 degree steps on every vertex.
    for name, (pin, theta, hand) in p.pins.items():
        v = np.vstack([m[0] for m in p.data[name].values()])
        r = np.linalg.norm(v[:, :2] - pin[:2], axis=1)
        for t in range(111):
            w = (v - pin) @ spin(hand * np.deg2rad(t)).T + pin
            assert np.max(abs(np.linalg.norm(w[:, :2] - pin[:2], axis=1) - r)) < 1e-5
            assert w[:, 2].min() > 0.005
    print(
        loc,
        size,
        len(c["stand"]),
        len(c["seat"]),
        len(c["views"]),
        count,
        "max sole delta mm",
        round(max(errors) * 1000, 4),
        len(p.pins),
        "leaves",
        flush=True,
    )
    if misses:
        raise AssertionError(misses[:16])


if __name__ == "__main__":
    fails = []
    for loc in sys.argv[1:] or INFO:
        try:
            check(loc)
        except AssertionError as e:
            print(loc, "failed", str(e), flush=True)
            fails.append((loc, str(e)))
    assert not fails, fails
