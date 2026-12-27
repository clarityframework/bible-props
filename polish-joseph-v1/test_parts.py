"""Stand and aim from placard data only; then inspect special features of this set."""

import ast
import importlib.util
import json
from pathlib import Path
import numpy as np
from itertools import product

root = Path(__file__).resolve().parent


def read(k):
    return json.loads((root / (k + ".part.json")).read_text())


def resolve(card, modules={}):
    key = card["module"]
    assert key == "parts.py"
    if key not in modules:
        spec = importlib.util.spec_from_file_location("collection", root / key)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules[key] = module
    mod = modules[key]
    call = ast.parse(card["call"], mode="eval").body
    assert isinstance(call, ast.Call) and call.func.id == "load"
    s = getattr(mod, call.func.id)(
        *[ast.literal_eval(x) for x in call.args],
        **{kw.arg: ast.literal_eval(kw.value) for kw in call.keywords},
    )
    assert s.name == card["name"] and s.size() == card["size_m"]
    return s, mod


def unit(x):
    return x / np.linalg.norm(x)


def closest(vertices, triangles):
    # For the jointed model only. Point to triangle, including all three edges.
    out = []
    for v in np.array_split(vertices, max(1, len(vertices) // 32)):
        a, b, c = triangles.transpose(1, 0, 2)

        def dot(x, y):
            return (x * y).sum(-1)

        def sq(x):
            return dot(x, x)

        u = b - a
        w = c - a
        o = v[:, None, :] - a
        aa = sq(u)
        bb = sq(w)
        ab = dot(u, w)
        ax = dot(o, u)
        bx = dot(o, w)
        det = aa * bb - ab**2
        f = (bb * ax - ab * bx) / np.maximum(1e-24, det)
        g = (aa * bx - ab * ax) / np.maximum(1e-24, det)
        d = sq(o - f[..., None] * u - g[..., None] * w)
        d[(f < 0) | (g < 0) | (f + g > 1) | (det < 1e-22)] = np.inf
        for e, h in ((a, b), (b, c), (c, a)):
            r = v[:, None, :] - e
            z = h - e
            frac = np.clip(dot(r, z) / np.maximum(1e-24, sq(z)), 0, 1)
            d = np.minimum(d, sq(r - z * frac[..., None]))
        out.append(d.min())
    return np.sqrt(min(out))


def actor():
    # Stand the dressed, supplied body at an exact height of 1.70 m.
    from readback import decode

    nodes = decode(root / "models/well.glb")[0]
    verts = np.vstack(
        [
            v[:, :3]
            for name, m in nodes.items()
            if name.startswith("Actor_")
            for v, f in m.values()
        ]
    ).astype(float)
    from mesh import spin

    verts = (verts - [-1.267, 0.146, 0]) @ spin(np.radians(82))
    verts[:, 2] -= verts[:, 2].min()
    return verts * (1.7 / verts[:, 2].max())


def grips(s):
    info = {}

    def tri(target, mat):
        g = s.nodes[target][mat]
        return g[0][g[1], :3].astype(float)

    if s.name == "yard":
        a = tri("Actor_meter_Body_hand", "Fit_Wood")
        pts = np.vstack(
            [
                a.reshape(-1, 3),
                a.mean(1),
                (0.5 * (a + np.roll(a, 1, axis=1))).reshape(-1, 3),
            ]
        )
        board = tri("Strike", "Timber")
        for side in (-1, 1):
            hand = pts[(pts[:, 0] + 0.147) * side > 0]
            info["board" + str(side)] = round(1000 * closest(hand, board), 4)
        grain = tri("Measure", "Seed")
        pts = grain[grain[:, :, 2] > 0.978]
        info["grain"] = round(1000 * closest(pts, board), 4)
    if s.name == "cell":
        back = s.points("Actor_seated_Robe_Tunic")
        info["stool"] = round(
            1000
            * closest(
                back[(back[:, 0] > 0.18) & (back[:, 2] < 0.5)],
                tri("Sideboard", "Timber"),
            ),
            4,
        )
    print(s.name, info, flush=True)
    assert all(q < 2 for q in info.values())
    return info


def cast_feet(s):
    from render import ptr

    hits = [i for i, x in enumerate(s.groups) if x in ("Ground", "Bottle")]
    f = np.ascontiguousarray(s.f[hits])
    assert len(f)
    s.lib.reset()
    s.lib.setup(len(s.v), ptr(s.v), len(f), ptr(f), ptr(s.materials), 0, ptr(s.lights))
    errors = []
    for g in s.meta["groups"]:
        if not g["asset"].startswith("fit/"):
            continue
        name = next(x for x in g["nodes"] if x.endswith("Robe_Soles"))
        sole = s.points(name)
        sole = sole[sole[:, 2] < sole[:, 2].min() + 1e-5]
        a = np.radians(g["yaw_deg"])
        u = (sole - g["position"]) @ np.array([np.cos(a), np.sin(a), 0])
        for side in (-1, 1):
            q = sole[u * side > 0]
            assert len(q) >= 6
            gaps = [abs(z - s.ground(x, y)) for x, y, z in q]
            errors.append(
                dict(
                    actor=name,
                    side=side,
                    points=len(q),
                    worst_mm=round(float(max(gaps)) * 1000, 5),
                )
            )
    return errors


def one(k):
    import time

    card = read(k)
    t0 = time.perf_counter()
    s, mod = resolve(card)
    prep = time.perf_counter() - t0
    assert prep < 60
    stats = {
        "ready_s": round(prep, 4),
        "bytes": (root / "models" / (k + ".glb")).stat().st_size,
    }
    assert stats["bytes"] < 30_000_000
    assert sorted(s.nodes) == sorted(n for p in s.meta["groups"] for n in p["nodes"])
    for name, bounds in s.meta["bounds_at_0s"].items():
        vs = s.points(name).astype(float)
        assert np.allclose((vs.min(0) + vs.max(0)) / 2, bounds["center_m"], atol=1.0e-6)
        assert np.allclose(np.ptp(vs, axis=0), bounds["size_m"], atol=1.0e-6)
    body = actor()
    for x, y, yaw in card["stand"]:
        origin = np.array([x, y, mod.ground(x, y)])
        from mesh import spin

        world = body @ spin(np.radians(yaw)).T + origin
        assert abs(np.ptp(world[:, 2]) - 1.70) < 1e-6
        soles = world[world[:, 2] - origin[2] < 1e-5]
        assert len(soles) >= 8
        delta = max(abs(z - mod.ground(a, b)) for a, b, z in soles)
        assert delta < 0.01, (k, delta)
        for level, a in product(
            np.linspace(0.1, 1.69, 15), np.linspace(0, 2 * np.pi, 33)
        ):
            d, n = s.ray(origin + [0, 0, level], [np.cos(a), np.sin(a), 0])
            assert d > 0.307, (k, level, n, d)
        assert s.ray(origin + [0, 0, 0.02], [0, 0, 1])[0] > 1.68
        stats["sole_mm"] = round(delta * 1000, 4)
    assert not card.get("seat")
    for item in card["views"]:
        eye = item["eye"]
        f = np.array(item["look"]) - eye
        length = np.linalg.norm(f)
        mid, hit = s.ray(eye, f)
        print(k, mid, hit, length, flush=True)
        assert mid > 0.8 * length and (
            np.isfinite(mid)
            and (
                hit not in ("Wall", "Sides", "South", "Ceiling", "YardBack")
                or mid > length + 0.3
            )
        )
        f = unit(f)
        r = unit(np.cross(f, [0, 0, 1]))
        u = np.cross(r, f)
        seen = [
            s.ray(eye, f + 36 * (a * r + b * u) / item["lens"])[0]
            for a, b in product(
                np.linspace(-0.41, 0.41, 9), np.linspace(-0.222, 0.222, 7)
            )
        ]
        assert min(seen) > 0.5, (k, min(seen))
        stats.update(centre=hit, min_view_m=round(min(seen), 4))
    stats["grips_mm"] = grips(s)
    stats["cast"] = cast_feet(s)
    print(
        k, stats["sole_mm"], len(stats["cast"]), stats.get("grips_mm", ""), flush=True
    )
    return stats


if __name__ == "__main__":
    result = {k: one(k) for k in ("well", "cell", "yard")}
    for k, r in result.items():
        for a in r["cast"]:
            assert a["worst_mm"] < 10, (k, a)
    (root / "measured.json").write_text(json.dumps(result, indent=2) + "\n")
