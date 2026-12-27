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


def check_cards():
    s, _ = resolve(read("gauge"))
    feet = s.points("ScaleFoot")
    soles = feet[np.abs(feet[:, 2]) < 0.000001]
    assert len(soles) > 8 and abs(np.ptp(s.v[:, 2]) - 1.7) < 1e-6
    names = sorted(f.stem for f in (root / "models").glob("*.glb"))
    assert len(names) == 21 and len(list(root.glob("*.part.json"))) == len(names)
    out = {}
    for k in names:
        card = read(k)
        s, mod = resolve(card)
        size = (root / "models" / (k + ".glb")).stat().st_size
        assert 0 < size <= 30_000_000 and np.isfinite(s.v).all()
        points = []
        views = []
        for x, y, a in card.get("stand", []):
            assert card.get("ground") == "ground(x,y) -> z"
            t = np.deg2rad(a)
            c = np.cos(t)
            q = np.sin(t)
            R = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]])
            p = np.array([x, y, mod.ground(x, y)])
            world = mod.active
            assert world is s
            man = body @ R.T + p
            assert abs(np.ptp(man[:, 2]) - 1.7) < 1e-5
            errors = [abs(mod.ground(u, v) - z) for u, v, z in soles @ R.T + p]
            # Additional checks on two sole rectangles including their centres.
            for sign, u, v in product(
                (-1, 1), np.linspace(0.052, 0.15, 7), np.linspace(-0.151, 0.061, 9)
            ):
                U, V, Z = R @ [sign * u, v, 0] + p
                errors.append(abs(mod.ground(U, V) - Z))
            assert max(errors) < 0.01, (k, p, max(errors))
            for level in [0.08, 0.511, 0.937, 1.341, 1.642]:
                for b in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                    d, n = s.ray(p + [0, 0, level], [np.cos(b), np.sin(b), 0])
                    assert d > 0.306, (k, p, level, n, d)
            assert s.ray(p + [0, 0, 0.04], [0, 0, 1])[0] > 1.66
            points.append(
                dict(point=p.round(6).tolist(), sole_mm=round(max(errors) * 1000, 4))
            )
        assert not card.get("seat")
        for shot in card.get("views", []):
            eye = shot["eye"]
            look = shot["look"]
            v = np.array(look) - eye
            dist = np.linalg.norm(v)
            central, n = s.ray(eye, v)
            assert central > 0.82 * dist and (
                n != "Sky" or (k == "camp" and v[2] > 0)
            ), (k, n, central, dist)
            forward = unit(v)
            right = unit(np.cross(forward, [0, 0, 1]))
            up = np.cross(right, forward)
            depths = []
            for i, j in product(
                np.linspace(-0.4, 0.4, 7), np.linspace(-0.215, 0.215, 5)
            ):
                t, b = s.ray(eye, forward + (right * i + up * j) * 36 / shot["lens"])
                assert t > min(0.22, 0.22 * dist), (k, b, t, shot["says"])
                depths.append(t)
            views.append(
                dict(
                    subject=shot["says"],
                    first=n,
                    centre_m=round(central, 4) if np.isfinite(central) else None,
                    nearest_m=round(min(depths), 4),
                )
            )
        out[k] = dict(bytes=size, stand=points, views=views)
        print(k, len(points), len(views), flush=True)
    return out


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


def contacts():
    s, _ = resolve(read("fittings"))

    def surface(n, m):
        v, f = s.nodes[n][m]
        v = v[:, :3].astype(float)
        return v, v[f]

    metrics = {}
    for one, m, two, b in [
        ("TestCup", "Silver", "cupFlat", "Timber"),
        ("TestLid", "Reed", "lidFinger", "Timber"),
        ("TestSack", "Reed", "sackFinger", "Timber"),
    ]:
        v, f = surface(one, m)
        u, g = surface(two, b)
        err = min(closest(v, g), closest(u, f)) * 1000
        metrics[one] = round(float(err), 4)
        print(one, err, flush=True)
        assert err < 3, (one, err)
    return metrics


def passage():
    ans = {}
    for k, x, y, degrees in [("house", -2.124, 5.0, 81), ("cell", 1.091, 2.647, 90)]:
        s, mod = resolve(read(k))
        scene = mod.load(k, 0)
        name = k.capitalize() + "Leaf"
        pivot = [x - 0.49, y - 0.283, 0.026]
        points = scene.points(name) - pivot
        gap = []
        for a in range(111):
            t = -np.radians(a)
            c = np.cos(t)
            q = np.sin(t)
            leaf = points @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + pivot
            assert leaf[:, 2].min() > 0 and leaf[:, 2].max() < 2.172
            assert not np.any(
                (abs(leaf[:, 1] - y) < 0.2695) & (abs(leaf[:, 0] - x) > 0.551)
            ), (k, a)
            if a == degrees:
                for t in np.linspace(-1.51, 0.724, 91):
                    pos = [x + 0.091, y + t]
                    man = body + [pos[0], pos[1], scene.ground(*pos)]
                    assert abs(man[:, 0] - x).max() < 0.551 and man[:, 2].max() < 2.172
                    gap.append(np.linalg.norm(leaf[:, :2] - pos, axis=1).min())
        assert min(gap) > 0.31
        ans[k] = dict(
            samples=111,
            pass_at_deg=degrees,
            body_stations=len(gap),
            axis_to_leaf_m=round(float(min(gap)), 5),
        )
    return ans


def compare():
    a, _ = resolve(read("plenty"))
    b, _ = resolve(read("famine"))
    same = []
    for key in sorted(set(a.nodes) & set(b.nodes)):
        if key.startswith(("Dust", "Lid")) or key in ("Measure", "SmallBin"):
            continue
        assert np.array_equal(a.points(key), b.points(key)), key
        same.append(key)
    for s in (a, b):
        assert sum(k.startswith("Lid") for k in s.nodes) == 5
        assert sum(k.startswith("Dome") for k in s.nodes) == 5
    assert sum(k.startswith("Wheat") for k in a.nodes) == 5
    assert not any(k.startswith("Wheat") for k in b.nodes)
    c, _ = resolve(read("camp"))
    profile = c.points("Bottle")
    neck = profile[abs(profile[:, 2] + 0.284) < 1e-4]
    lower = profile[abs(profile[:, 2] + 3.63) < 1e-4]
    r = float(np.linalg.norm(neck[:, :2], axis=1).max())
    R = float(np.linalg.norm(lower[:, :2], axis=1).min())
    assert R > 2.6 * r and 4.5 < -profile[:, 2].min() < 4.6
    return dict(
        fixed_nodes=same,
        neck_max_radius_m=round(r, 5),
        lower_min_radius_m=round(R, 5),
        depth_m=round(-float(profile[:, 2].min()), 4),
    )


if __name__ == "__main__":
    body = resolve(read("gauge"))[0].v[:, :3].copy()
    result = dict(
        models=check_cards(),
        doors=passage(),
        nearest_mm=contacts(),
        comparison=compare(),
    )
    (root / "checks.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
