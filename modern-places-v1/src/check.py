"""Regenerate from part descriptors, then probe the shipped geometry in metres."""

import ast
import importlib
import inspect
import sys

from build import INFO, card
from mesh import spin, unit
from render import ROOT, Stage, V, ct, json, np, ptr
from views import SHOTS
from build import carpet, ground, parts, collect, create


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
    assert sorted(a.nodes) == sorted(parts)
    for part, mats in a.nodes.items():
        for key, (v, f) in mats.items():
            assert np.isfinite(v).all() and f.min() >= 0 and f.max() < len(v)
            assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=0.0001)
            assert np.allclose(np.linalg.norm(v[:, 6:9], axis=1), 1, atol=0.0001)
            assert np.all((v[:, 12:] >= 0) & (v[:, 12:] <= 1))
            model = collect(parts[part][key])
            assert np.max(abs(model[0] - v[:, :3])) < 0.0001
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

    floor = {"ground": ground, "carpet": carpet}[c["ground"].split("(")[0]]

    def figure(row, seated):
        nonlocal count
        x, y, *rest, yaw = row
        m = spin(np.deg2rad(yaw))
        z = floor(x, y)

        def place(dx, dy, h):
            return m @ [dx, dy, h] + [x, y, z]

        driving = seated and loc == "sedan"
        if driving:
            height = rest[0]
            assert abs(sample(x, y, height) - height) < 0.01
            # Knees above the pelvis, elbows clear of the rim. Heights above the footwell.
            assert abs(height - z - 0.2635) < 0.001
            rings = [
                (0.159, 0.082, 0.312, 0.684, 0.009),
                (0.204, 0.088, 0.627, 0.897, 0.029),
                (0.098, 0.092, 0.873, 1.079, 0.026),
                (0.125, 0.094, 0.306, 0.388, -0.192),
                (0.129, 0.065, 0.078, 0.29, -0.49),
            ]
        elif seated:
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
            foot = -0.551 if driving else -0.43 if seated else 0
            for dx, dy in [(0, 0), (-0.024, -0.085), (0.024, -0.085), (0, 0.067)]:
                u, v, _ = place(sign * 0.105 + dx, foot + dy, 0)
                actual = sample(u, v, z)
                errors.append(abs(actual - z))
                if abs(actual - z) > 0.01 or abs(actual - floor(u, v)) > 0.01:
                    misses.append(
                        ("sole", row, round(u, 4), round(v, 4), round(actual - z, 5))
                    )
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
                d = unit(
                    direction * v["lens"] / 36
                    + side * t
                    + np.cross(side, direction) * u
                )
                if not clear(eye, d, 0.12):
                    misses.append(("wall", v["preset"]))

    print(
        loc,
        len(c["stand"]),
        len(c["seat"]),
        count,
        len(c["views"]),
        len(p["small"]),
        round(max(errors or [0]) * 1000, 4),
        size,
        misses,
        flush=True,
    )
    assert not misses, (loc, misses)
    return [
        loc,
        len(c["stand"]),
        len(c["seat"]),
        count,
        len(c["views"]),
        len(p["small"]),
        round(max(errors or [0]) * 1000, 4),
        size,
    ]


if __name__ == "__main__":
    import csv

    report = [check(loc) for loc in sys.argv[1:] or INFO]
    if len(sys.argv) == 1:
        with (ROOT / "tests.csv").open("w") as file:
            csv.writer(file, lineterminator="\n").writerows(
                [
                    [
                        "model",
                        "stands",
                        "seats",
                        "body_rays",
                        "views",
                        "details",
                        "max_mm",
                        "bytes",
                    ],
                    *report,
                ]
            )
