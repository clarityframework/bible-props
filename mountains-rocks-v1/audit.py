"""Validate files on disk and re-open the marked parts, without evaluating code from cards."""

import ast
import json
import sys
from pathlib import Path

import numpy as np

from land import KINDS, unit
from parts import BASE, BENCH, PARTS, ground, load, path_samples
from view import LIGHT, views

JA = dict(
    zip(
        KINDS,
        ["荒れ野の石灰岩", "湖の北の黒い玄武岩", "半島の赤い花こう岩", "東の雪山の岩"],
        strict=True,
    )
)
LABELS = {
    "hand": "手石",
    "outcrop": "人の丈の岩",
    "seat": "腰掛け岩",
    "trail": "道",
    "range": "遠山",
    "cliff": "崖",
    "talus": "崩れ石",
    "site": "山道一式",
}
INFO = {
    "near": "正面の割れ目と層",
    "middle": "道と転石の奥の崖",
    "far": "侵食谷と稜線",
    "hand": "掌大の石",
}


def card(k, p, item):
    xyz = np.vstack([a[1][:, :3] for a in item])
    part = k + "-" + p
    c = {
        "name": part,
        "kind": "prop" if p in ("seat", "hand", "outcrop") else "place",
        "ja": JA[k] + "・" + LABELS[p],
        "words": [JA[k], k, p, LABELS[p]],
        "module": "parts.py",
        "call": f"load(kind='{k}', name='{p}')",
        "world": "bible",
        "hours": list(LIGHT),
        "size_m": np.ptp(xyz.astype(float), axis=0).tolist(),
        "never": ["実在の地点の測量図として使わない", "道以外の歩行保証なし"],
    }
    c["from"] = (
        "Local procedural geometry & materials, seed 37. Repository terms. See notes/fieldstone.md."
    )
    if p in ("site", "trail"):
        c.update(ground=f"ground(x,y,kind='{k}') -> z", stand=path_samples())
    if p == "site":
        c.update(seat=[BENCH])
    c["light"] = {"sun": unit(LIGHT["day"][0]).tolist(), "lamps": []}
    keys = {
        "site": ["near", "middle", "far"],
        "range": ["far"],
        "outcrop": ["near"],
        "hand": ["hand"],
        "cliff": ["middle"],
    }.get(p)
    if keys:
        c["views"] = []
        for key in keys:
            eye, look, lens = views(k)[key]
            c["views"].append(
                {
                    "eye": eye,
                    "look": look,
                    "lens": lens,
                    "hour": "day",
                    "says": INFO[key],
                }
            )
    return c


def on_axis(item, eye, look):
    # Two-sided intersection, distances in metres
    d = unit(np.array(look) - eye)
    closest = np.inf
    for name, v, f, *_ in item:
        a, b, c = v[f, :3].astype(float).transpose(1, 0, 2)
        t = eye - a
        ab = b - a
        ac = c - a
        p = np.cross(d, ac)
        q = np.cross(t, ab)

        def dot(a, b):
            return np.einsum("ij,ij->i", a, b)

        det = dot(ab, p)
        with np.errstate(divide="ignore", invalid="ignore"):
            u = dot(t, p) / det
            v = q @ d / det
            r = dot(ac, q) / det
        ok = (abs(det) > 1.0e-14) & (u >= 0) & (v >= 0) & (u + v <= 1) & (r > 1.0e-6)
        closest = min(closest, np.min(r[ok], initial=np.inf))
    return closest


def check_pose(k, c, item):
    errors = []
    for key in ["stand", "seat"]:
        for x, y, *rest in c.get(key, []):
            # rigid 1.70 m figure. Tibia, femur, seated height.
            hip = ground(x, y, k) + 0.445 + 0.438 if key == "stand" else rest[0]
            s = np.deg2rad(rest[-1])
            right = np.array([np.sin(s), -np.cos(s), 0])
            fwd = np.array([np.cos(s), np.sin(s), 0])
            pelvis = np.array([x, y, hip])
            crown = pelvis + [0, 0, 0.817]
            assert np.isclose(crown[2] - hip + 0.445 + 0.438, 1.70)
            if key == "seat":
                assert (
                    abs(
                        on_axis([i for i in item if i[0] == "seat"], crown, pelvis)
                        - 0.817
                    )
                    < 0.01
                )
            for sign in [-1, 1]:
                knee = (
                    pelvis
                    + 0.107 * sign * right
                    + (0.438 * fwd if key == "seat" else np.array([0, 0, -0.438]))
                )
                ankle = knee - [0, 0, 0.445]
                for offset in [-0.07, 0, 0.162]:
                    a, b, h = ankle + fwd * offset
                    errors.append(abs(h - ground(a, b, k)))
    if errors:
        assert max(errors) < 0.01, (k, max(errors))
    return max(errors, default=0)


def distortion(v, f, tex, charts):
    # Compare the complete differential on the surface, in a local orthonormal frame.
    # C++ maps pixel centres back to the corresponding triangle, in metres.
    target = np.full((len(v), 2), np.nan)
    for off, h, w, x, y, r, s in charts:
        j, i = np.mgrid[:h, :w]
        target[off : off + w * h] = np.stack(
            [x + 0.5 + i / (w - 1) * (r - 1), y + 0.5 + j / (h - 1) * (s - 1)], -1
        ).reshape(-1, 2)
    actual = v[:, 9:11] * np.array(tex.shape[1::-1], float)

    def delta(t):
        a, b, c = t[f].transpose(1, 0, 2)
        return np.stack([b - a, c - a], axis=-1)

    g = delta(v[:, :3].astype(float))
    tang = unit(g[:, :, 0])
    normal = unit(np.cross(g[:, :, 0], g[:, :, 1]))
    xy = np.stack([tang, np.cross(normal, tang)], axis=1) @ g
    jac = xy @ np.linalg.inv(delta(target)) @ delta(actual) @ np.linalg.inv(xy)
    s = np.linalg.svd(jac, compute_uv=False)
    assert s.min() >= 0.80 and s.max() <= 1.2, (s.min(), s.max())
    return (
        float(s.min()),
        float(s.max()),
        int(np.count_nonzero(abs(normal[:, 2]) < 0.25)),
    )


def one(k, p, write):
    path = Path(f"{k}-{p}.part.json")
    if write:
        path.write_text(
            json.dumps(card(k, p, load(k, p)), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    c = json.loads(path.read_text(encoding="utf-8"))
    call = ast.parse(c["call"], mode="eval").body
    assert call.func.id == "load" and not call.args
    kwargs = {a.arg: ast.literal_eval(a.value) for a in call.keywords}
    item = load(**kwargs)
    assert c == card(k, p, item)
    height_error = check_pose(k, c, item)
    hits = []
    for a in c.get("views", []):
        dist = np.linalg.norm(np.array(a["eye"]) - a["look"])
        hit = on_axis(item, a["eye"], a["look"])
        assert 0.26 * dist < hit < 2 * dist and hit > 0.075, (k, p, hit, dist)
        hits.append(round(float(hit), 3))
    record = {"name": c["name"], "foot_mm": float(1e3 * height_error), "sight_m": hits}
    if p != "site":
        name, v, f, t, n, meta = item[0]
        size = (BASE / k / (p + ".glb")).stat().st_size
        assert (
            name == p
            and size <= 30000000
            and len(f) <= (30000 if p == "range" else 150000)
        )
        assert np.isfinite(v).all() and meta["seed"] == 37 and n.shape == t.shape
        lo, hi, count = distortion(v, f, t, meta["charts"])
        record.update(
            bytes=size, triangles=len(f), min_scale=lo, max_scale=hi, steep=count
        )
        if p == "talus":
            charts = meta["charts"]
            assert len(charts) == 336 * 6
            for j in range(0, len(charts), 6):
                pts = v[
                    charts[j][0] : charts[j + 6][0] if j + 6 < len(charts) else len(v),
                    :3,
                ]
                assert np.min(pts[:, 2] - ground(pts[:, 0], pts[:, 1], k)) <= 0
    print(record, flush=True)
    return record


if __name__ == "__main__":
    rows = [one(k, p, "--write" in sys.argv) for k in KINDS for p in [*PARTS, "site"]]
    assert len(list(Path(".").glob("*.part.json"))) == 32
    if "--write" in sys.argv:
        Path("checks.json").write_text(json.dumps(rows, indent=2) + "\n")
