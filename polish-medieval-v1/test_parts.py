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
    from cast import person, init, parts

    init()
    person("Metric", [0, 0, 0], 0, v=3, h=1.7)
    verts = np.vstack(
        [x[0] for mats in parts.values() for data in mats.values() for x in data]
    ).astype(float)
    verts[:, 2] -= verts[:, 2].min()
    verts *= 1.7 / verts[:, 2].max()
    return verts


def cast_feet(s):
    # Sample a real sole against only the masonry/terrain in the exported set.
    from render import ptr

    floors = {"Floor", "Screed"}
    hits = [i for i, x in enumerate(s.groups) if x in floors]
    f = np.ascontiguousarray(s.f[hits])
    assert len(f)
    s.lib.reset()
    s.lib.setup(len(s.v), ptr(s.v), len(f), ptr(f), ptr(s.materials), 0, ptr(s.lights))
    errors = []
    for n in s.meta["people"]:
        for side, tag in ((-1, "R"), (1, "L")):
            sole = s.points(n + "Boot" + tag)
            sole = sole[sole[:, 2] < sole[:, 2].min() + 0.00001]
            assert len(sole) >= 8
            gaps = []
            for p in sole:
                for a in np.linspace(0.08, 0.974, 9):
                    x, y, z = p * a + sole.mean(0) * (1 - a)
                    gaps.append(z - s.ground(x, y))
            # A seam between stones may leave the middle of a sole unsupported.
            # Keep all load-bearing samples and require a stable footprint.
            from motion import foot

            height = foot(s.now, side == 1)[2] if n == "Walker" else 0.0
            # Airborne feet should have the predicted clearance, never be counted as supports.
            gaps = np.array(gaps) - height
            frac = np.mean(np.abs(gaps) < 0.01)
            best = min(abs(np.array(gaps)))
            dif = round(float(min(gaps) * 1000), 4)
            errors.append(
                dict(
                    actor=n,
                    lift_mm=round(float(height) * 1000, 4),
                    side=side,
                    nearest_mm=round(float(best * 1000), 4),
                    lowest_gap_mm=dif,
                    within_cm=round(float(frac), 4),
                )
            )
    return errors


def grips(s):
    seq = {
        "gate": [("GuestFinger", "GuestStaff", "Timber")],
        "cloister": [("WalkerGripRFinger", "WalkerCandlestick", "Bronze")],
        "scriptorium": [("CopyistFinger", "CopyistQuill", "Reed")],
        "tower": [("CarrierFinger", "CarrierBlock", "Lime")],
        "ward": [("HelperFinger", "Bowl", "Terracotta")],
    }
    tests = {}
    for digits, target, material in seq.get(s.name, []):
        v, f = s.nodes[digits]["Seed"]
        q = v[f, :3].astype(float)
        pts = np.vstack(
            [v[:, :3], q.mean(1), (0.5 * (q + np.roll(q, 1, axis=1))).reshape(-1, 3)]
        )
        v, f = s.nodes[target][material]
        tri = v[f, :3].astype(float)
        closest_mm = []
        if s.name in ("ward", "tower"):
            p = next(q for q in s.meta["placement"] if digits.startswith(q["part"]))
            a = np.radians(p["yaw_deg"])
            u = (pts - p["xyz_m"]) @ np.array([np.cos(a), np.sin(a), 0])
            groups = [pts[u < 0], pts[u > 0]]
        else:
            groups = [pts]
        for q in groups:
            closest_mm.append(round(float(1000 * closest(q, tri)), 4))
        assert max(closest_mm) < 2.0, (target, closest_mm)
        tests[target] = closest_mm
        print(target, closest_mm, flush=True)
    return tests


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
    assert sorted(s.nodes) == sorted(n for p in s.meta["placement"] for n in p["nodes"])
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
            np.isfinite(mid) or k in ("gate", "tower", "nave")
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
    result = {
        k: one(k) for k in ("cloister", "scriptorium", "nave", "gate", "ward", "tower")
    }
    for k, r in result.items():
        for a in r["cast"]:
            assert (
                a["nearest_mm"] < 10
                and a["lowest_gap_mm"] > -10
                and a["within_cm"] > 0.5
            ), (k, a)
    (root / "measured.json").write_text(json.dumps(result, indent=2) + "\n")
