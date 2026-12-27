"""Offline rebuild from the pinned source checkouts, retaining metric scale."""

import sys
import json
from pathlib import Path
import numpy as np
from src.geometry import decode, write, spin, metric, unit, track

names = ["tomb", "storm", "candle"]
clothes = ["wool", "linen", "black_monk_down"]


def sub(v, f, select):
    idx, ids = np.unique(f[select].ravel(), return_inverse=True)
    return v[idx], ids.reshape(-1, 3)


def height(v, f, x, y):
    a = v[f, :3]
    u = a[:, 1] - a[:, 0]
    w = a[:, 2] - a[:, 0]
    d = [x, y] - a[:, 0, :2]
    det = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (d[:, 0] * w[:, 1] - d[:, 1] * w[:, 0]) / det
        t = (u[:, 0] * d[:, 1] - u[:, 1] * d[:, 0]) / det
        ok = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1.000001)
    return (a[ok, 0, 2] + s[ok] * u[ok, 2] + t[ok] * w[ok, 2]).max().item()


def rebuild(key, base, rev=1):
    ix = names.index(key)
    garb = clothes[ix]
    objects = []
    table = []

    def path(branch, file):
        return base / branch / branch / file

    def put(name, mat, v, f, source, offset=(0, 0, 0), yaw=0, scale=1):
        if len(f) == 0:
            return
        v = v.copy()
        v[:, :3] = v[:, :3] @ spin(yaw) * scale + offset
        v[:, 3:6] = v[:, 3:6] @ spin(yaw)
        name += f".{len(objects):03d}"
        table.append(
            dict(
                name=name,
                source=source,
                origin_m=np.array(offset).tolist(),
                yaw_deg=yaw,
                scale=scale,
                center_m=((v[:, :3].max(0) + v[:, :3].min(0)) / 2).tolist(),
                size_m=np.ptp(v[:, :3], axis=0).tolist(),
                triangles=len(f),
            )
        )
        objects.append((name, mat, v, f))

    from src import action, waves

    lamps = []
    motion = {}
    fit = 1
    if key == "tomb":
        p = base / "garden-tomb-1c-v1" / "scenes"
        for n, m, v, f in decode(p / "chamber.glb"):
            if rev >= 3 and n == "Spandrel":
                # Connect the east slab to the arch surround across the full reveal.
                from scipy.sparse import csr_matrix
                from scipy.sparse.csgraph import connected_components

                edges = csr_matrix(
                    (np.ones(f.size), (f.ravel(), np.roll(f, -1, axis=1).ravel())),
                    shape=(len(v), len(v)),
                )
                _, group = connected_components(edges, directed=False)
                east = group == group[v[:, 0].argmax()]
                v[east, 0] -= 0.045 * np.clip((-0.52 - v[east, 0]) / 0.295, 0, 1)
            if n not in ["Lamp", "Oil", "Wick", "Flame"]:
                put("stone." + n, m, v, f, "chamber.glb")
        choose = [
            "Scarp",
            "Wheel",
            "Reveal",
            "Channel",
            "Apron",
            "Lip",
            "Runner",
            "Path",
            "Enclosure",
            "Outcrop",
            "Returns",
            "olive7-000",
        ]
        x, y = 3.19, 0.027
        for n, m, v, f in decode(p / "garden.glb", only=choose):
            if n == "Wheel":
                v[:, :3] -= [0.1505, -1.36, 0.65]
                motion = action.keys(p / "garden.glb", rev)
            if n == "Path":
                z = height(v, f, x, y)
                q = v[f, :3].mean(1)
                d = np.linalg.norm(v[:, :2] - [x, y], axis=1)
                v[:, 2] += np.clip((0.91 - d) / 0.36, 0, 1) * (z - v[:, 2])
                mid = np.max(abs(q[:, :2] - [x, y]), axis=1) < 0.39
                for title, sel in [
                    ("ground", mid),
                    ("east", q[:, 0] >= x + 0.39),
                    ("west", q[:, 0] <= x - 0.39),
                    ("north", (abs(q[:, 0] - x) < 0.39) & (q[:, 1] >= y + 0.39)),
                    ("south", (abs(q[:, 0] - x) < 0.39) & (q[:, 1] <= y - 0.39)),
                ]:
                    put(title, m, *sub(v, f, sel), "garden.glb")
                continue
            put("olive" if n.startswith("olive") else n, m, v, f, "garden.glb")
        pos = (x, y, z + 0.000002)
        yaw = 35
        eye = [-1.78, -0.28, 0.222]
        look = [0.09, 0.036, 0.64]
        lens = 36.0
        sun = [1, 0.062, 0.494]
    elif key == "storm":
        quay = path("ships-v2", "models/quay.glb")
        for n, m, v, f in decode(quay):
            if n in ["quay", "pier", "paving", "mooring-stones", "round-turn", "hawser", "end-of-rope"]:
                put("wharf." + n, m, v, f, "quay.glb")
        xp, yp = 14.0, -71.0
        ship = list(decode(path("ships-v2", "models/trader.glb"), 2))

        def ends(name):
            v = next(v[:, :3].astype(float) for k, m, v, f in ship if k == name)
            axis = np.linalg.svd(v - v.mean(0), full_matrices=False)[-1][0]
            a = v @ axis
            return v[a <= a.min() + 0.001].mean(0), v[a >= a.max() - 0.001].mean(0)

        top, low = ends("steering-sweep")
        d = low - top
        pivot = max(ends("rowlocks"), key=lambda q: q[2])
        delta = pivot - (top + d * ((pivot - top) @ d) / (d @ d))
        print("steering correction", delta)
        for n, m, v, f in ship:
            if n in ["steering-sweep", "tiller", "paddle"]:
                v[:, :3] += delta
            part = {"foot": "lower-rope", "lash": "bow-binding", "eye": "bow-mark"}.get(n, n)
            put("vessel." + part, m, v, f, "trader.glb storm 2s", (xp, yp, waves.tide(xp, yp, rev)), 34)
        put("water", "waves", *waves.wave(rev), "sea.hpp storm 2s + steep fronts")
        pos = (-2.05, 2.945, 1.409001)
        yaw = 13
        eye = [-1.08, 9.62, 5.64]
        look = [-0.25, -5, 8.31]
        lens = 30.0
        sun = [0.38, -0.9, 0.26]
    else:
        for n, m, v, f in decode(path("reformation-v2", "scenes/cell.glb")):
            if n == "stud":
                v[v[:, 2] > 3.149, 2] += 0.006
            if n in ["stud", "frame"]:
                v[v[:, 2] < 0.00001, 2] -= 0.007 if n == "stud" else 0.004
            if n not in ["wick", "light", "cross"]:
                put("room." + {"knee": "brace", "leg": "furniture-post"}.get(n, n), m, v, f, "cell.glb")
        offset = np.array([-0.55358, 0.76019, 0.491])
        for n, m, v, f in decode(path("relics-close-v1", "models/tapers.glb")):
            if n not in ["coal", "emitter"]:
                continue
            v, f = sub(v, f, v[f, 0].mean(1) < 0)
            v[:, :3] += offset
            if n == "emitter":
                pivot = v[v[:, 2] < v[:, 2].min() + 0.00005, :3].mean(0)
                motion = action.flicker(pivot, rev)
                lamps = [(pivot + [0, 0, 0.026]).tolist()]
                v[:, :3] -= pivot
                n = "Flame"
            put("Flame" if n == "Flame" else "candle." + n, m, v, f, "tapers.glb")
        fit = 1.70 / 1.7149
        pos = (-0.047, 0.715, -0.000997)
        yaw = -119
        eye = [-1.37, -0.97, 1.34]
        look = [-0.661, 0.658, 1.32]
        lens = 38
        sun = None
    for n, m, v, f in decode(path("robe-fit-medieval-ot-v2", "models/" + garb + ".glb")):
        put("robe." + n, "weave." + m, v, f, garb + ".glb", pos, yaw, fit)
    with np.load(base / (garb + ".npz")) as body:
        for k in body.files:
            if k.endswith("_f"):
                continue
            v = body[k]
            v[:, :3] = metric(v[:, :3])
            v[:, 3:6] = metric(v[:, 3:6])
            put(
                k,
                "skin" if k not in ["Body.beard", "Body.hair"] else "hair",
                v,
                body[k + "_f"],
                "assemble.build " + garb,
                pos,
                yaw,
                fit,
            )
    with np.load(base / (garb + "-frame.npz")) as rig:
        landmarks = {k: (metric(rig[k][None])[0] @ spin(yaw) * fit + pos).tolist() for k in rig.files}
    cam = dict(eye=eye, look=look, lens=lens, hour=["dawn", "day", "night"][ix])
    xyz = np.concatenate([v[:, :3] for n, m, v, f in objects])
    size = np.ptp(xyz, axis=0)
    j = dict(
        scene=key,
        axis="Z up, positive angle about Z from X, metres. Static transforms baked. Animated item bounds local.",
        camera=cam,
        light=dict(sun=unit(np.array(sun)).tolist(), lamps=lamps) if sun else dict(lamps=lamps),
        motion=track(motion, True),
        animation={
            "node": next(o[0] for o in objects if o[0].startswith(("Wheel.", "Flame."))),
            "space": "local to world, scale then quaternion xyzw then translation",
            "fps": 24,
            "frames": len(motion["rotation"]),
        }
        if motion
        else None,
        size_m=size.tolist(),
        foot=pos,
        landmarks=landmarks,
        items=table,
    )
    Path("placements/" + key + ".json").write_text(json.dumps(j, indent=2, ensure_ascii=False) + "\n")
    file = Path("models/" + key + ".glb")
    write(file, objects, landmarks, motion)
    print(key, len(objects), sum(len(q[-1]) for q in objects), file.stat().st_size, flush=True)
    assert file.stat().st_size <= 30000000


if __name__ == "__main__":
    for key in sys.argv[3:] or names:
        rebuild(key, Path(sys.argv[1]), int(sys.argv[2]))
