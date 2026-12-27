"""Replay all cards. Check views at macro scale and thin support contacts."""

from pathlib import Path
import ast, json, importlib.util, time
from collections import Counter
import numpy as np

ROOT = Path(__file__).resolve().parent


def unit(v):
    return v / np.linalg.norm(v)


def resolve(card):
    start = time.monotonic()
    assert card["module"] == "parts.py"
    spec = importlib.util.spec_from_file_location("data", ROOT / card["module"])
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    call = ast.parse(card["call"], mode="eval").body
    assert isinstance(call, ast.Call) and call.func.id == "load"
    s = getattr(api, call.func.id)(
        *[ast.literal_eval(e) for e in call.args],
        **{k.arg: ast.literal_eval(k.value) for k in call.keywords},
    )
    elapsed = time.monotonic() - start
    assert s.name == card["name"] and s.size() == card["size_m"] and elapsed < 60
    return s, elapsed


def validate(k):
    card = json.loads((ROOT / (k + ".part.json")).read_text())
    scene, startup = resolve(card)
    assert card["kind"] == "prop"
    # The geometry ends at the underside of a worktop. It has no walkable area.
    assert not card.get("stand") and not card.get("seat")
    assert card["light"]["sun"] == scene.meta["sun"]
    assert card["light"]["lamps"] == [l["xyz"] for l in scene.meta["lamps"]]
    layout = scene.meta
    pts = {n: scene.points(n).astype(float) for n in scene.nodes}
    assert Counter(pts.keys()) == Counter(
        n for group in layout["parts"] for n in group["nodes"]
    )
    for group in layout["parts"]:
        p = np.vstack([pts[n] for n in group["nodes"]])
        assert np.allclose([p.min(0), p.max(0)], group["bounds_m"], atol=5e-8)
    support = {}
    desk = pts["Desk"]
    top = desk[:, 2].max()
    assert abs(desk[:, 2].min()) < 1.0e-6
    for g in layout["parts"]:
        k0 = g["group"]
        if k0 == "Desk":
            continue
        points = np.vstack([pts[n] for n in g["nodes"]])
        foot = points[points[:, 2].argmin()]
        if k0 == "Signet":
            # The stamp must meet the flat upper seat on the ring.
            seat = pts["Band"]
            z = seat[:, 2].max()
            q = seat[seat[:, 2] > z - 1.0e-6]
            width = q.max(0) - q.min(0)
            assert all(width[:2] > 0.001)
            from scipy.spatial import cKDTree

            mesh = cKDTree(q[:, :2])
            above = points[points[:, 2] < z + 0.00032]
            gap, idx = mesh.query(above[:, :2])
            assert gap.min() < 0.00075
        else:
            z = top
            on = False
            for board in desk.reshape(5, 24, 3):
                if np.all(
                    (foot[:2] >= board[:, :2].min(0))
                    & (foot[:2] <= board[:, :2].max(0))
                ):
                    on = True
            assert on, (k, k0, foot)
        support[k0] = round(1000 * float(foot[2] - z), 5)
    assert min(support.values()) >= 0 and max(support.values()) < 0.15
    for v in card["views"]:
        assert all(
            v[field] == layout["camera"][field]
            for field in ("eye", "look", "hour", "lens")
        )
        eye = np.array(v["eye"])
        vector = np.array(v["look"]) - eye
        d = unit(vector)
        r = unit(np.cross(d, [0, 0, 1]))
        u = np.cross(r, d)
        seen = Counter()
        depths = []
        for f in np.linspace(-0.45, 0.45, 9):
            for h in np.linspace(-0.25, 0.25, 7):
                z, name = scene.ray(eye, unit(d * v["lens"] / 36 + r * f + u * h))
                assert z > 0.65 * np.linalg.norm(vector), (k, name, z)
                depths.append(z)
                seen[name.split("_")[0]] += 1
        print(k, round(startup, 4), "seconds", seen, support, flush=True)
        assert np.isfinite(depths).all()
        for target in {
            "book": ["Codex"],
            "tablet": ["Board"],
            "seal": ["Coin", "Signet", "Band", "Impression"],
        }[k]:
            assert seen[target] >= 1, (target, seen)
        assert seen["Actor"] >= 1
    return dict(
        name=k,
        start_s=round(startup, 5),
        support_mm=support,
        views=len(card["views"]),
        rays=len(depths),
        hits=dict(seen),
        nearest_m=round(min(depths), 7),
    )


if __name__ == "__main__":
    print(json.dumps([validate(k) for k in ("book", "tablet", "seal")], indent=2))
