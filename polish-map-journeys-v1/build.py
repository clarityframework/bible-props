"""Offline rebuild from the pinned source checkouts, retaining metric scale."""

import sys
import json
from pathlib import Path
import numpy as np
from src.geometry import decode, write, spin, metric, unit

names = ["sea", "ascent", "exile"]
clothes = ["linen", "wool", "caravan"]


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


def rebuild(key, base):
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

    if key == "sea":
        quay = path("ships-v2", "models/quay.glb")
        for n, m, v, f in decode(quay):
            if n not in [
                "quay",
                "mooring-stones",
                "round-turn",
                "hawser",
                "end-of-rope",
                "amphorae",
                "handles",
                "sacks",
                "pier",
                "paving",
                "bench",
            ]:
                continue
            put("wharf." + n, m, v, f, quay.name)
        for n, m, v, f in decode(path("ships-v2", "models/grain.glb"), 2):
            if n == "laths":
                v[:, 0] += 0.004
            put(
                "vessel." + {"foot": "lower-rope", "sole": "hold-floor", "light": "aperture"}.get(n, n),
                m,
                v,
                f,
                "grain.glb day 2s",
                (87, -139, 0),
                -30,
            )
        v = np.zeros((4, 9), "f")
        v[:, :3] = [[-750, -1600, 0], [750, -1600, 0], [750, 1.54, 0], [-750, 1.54, 0]]
        v[:, 5] = 1
        v[:, 6:] = [0.018, 0.13, 0.16]
        put("water", "waves", v, np.array([[0, 1, 2], [2, 3, 0]]), "water plane")
        pos = (-2.05, 2.945, 1.409001)
        yaw = -32
        eye = [-1.05, 10.5, 2.68]
        look = [0.08, 2.3, 2.61]
        lens = 19.8
        sun = [-0.78, -0.42, 0.39]
    else:
        land = ["", "samaria", "judean_desert"][ix]
        terrain = path("terrain-v1", "examples/" + land + ".glb")
        center = np.array(
            json.loads(terrain.with_suffix(".json").read_text())["standing_disk"]["center"]
        )
        for n, m, v, f in decode(terrain):
            if n == "Land":
                a = v[:, :3] - center
                q = a[f].mean(1)
                visible = (q[:, 1] > -25) & (abs(q[:, 0]) < np.maximum(30, 2.1 * q[:, 1] + 45))
                u, g = sub(v, f, visible)
                u[:, :3] -= center
                # Keep the original flat stand as an independent patch, isolating the surrounding slopes.
                mid = np.max(abs(q[:, :2]), axis=1) < 1
                for title, sel in [
                    ("north", visible & (q[:, 1] >= 1)),
                    ("south", visible & (q[:, 1] <= -1)),
                    ("west", visible & (abs(q[:, 1]) < 1) & (q[:, 0] <= -1)),
                    ("east", visible & (abs(q[:, 1]) < 1) & (q[:, 0] >= 1)),
                    ("ground", mid),
                ]:
                    put(title, m, *sub(v, f, sel), terrain.name, -center)
            elif n == "LooseStone":
                from scipy.sparse import coo_matrix
                from scipy.sparse.csgraph import connected_components

                mat = coo_matrix(
                    (np.ones(f.size), (f.ravel(), np.roll(f, 1, axis=1).ravel())), shape=(len(v), len(v))
                )
                count, group = connected_components(mat, directed=False)
                lo = np.full((count, 3), np.inf)
                hi = -lo.copy()
                np.minimum.at(lo, group, v[:, :3])
                np.maximum.at(hi, group, v[:, :3])
                middle = (lo + hi) / 2 - center
                valid = (
                    (middle[:, 1] > -5)
                    & (middle[:, 1] < 60)
                    & (abs(middle[:, 0]) < 20)
                    & (np.linalg.norm(middle[:, :2], axis=1) > 0.64)
                )
                # Keep the cut of each stone and its bed. Chip the exposed box-like corners.
                top = np.clip(
                    (v[:, 2] - lo[group, 2]) / np.maximum(1e-6, hi[group, 2] - lo[group, 2]), 0, 1
                )
                phase = v[:, :3] @ [16.3, 6.42, 10.5]
                size = (hi - lo)[group]
                delta = v[:, :3] - (hi + lo)[group] * 0.5
                v[:, 0] += top * size[:, 0] * (0.15 * np.sin(phase) + 0.064 * np.sin(phase * 2.45))
                v[:, 1] += top * size[:, 1] * (0.091 * np.cos(phase * 1.35))
                v[:, 2] -= top * size[:, 2] * (0.13 + 0.109 * np.sin(phase * 1.85))
                v[:, 3:6] = unit(0.5 * v[:, 3:6] + 0.5 * unit(delta))
                v[:, 6:] *= (0.82 + 0.155 * np.sin(phase * 2.3))[:, None]
                put("gravel", m, *sub(v, f, valid[group[f[:, 0]]]), terrain.name, -center)
            elif n in ["Clods", "Footprints", "Hamlet"]:
                put(n if n != "Footprints" else "impressions", m, v, f, terrain.name, -center)
        rock = ["", "basalt", "chalk"][ix]
        _, mat, v, f = next(decode(path("mountains-rocks-v1", "assets/" + rock + "/hand.glb")))
        rng = np.random.default_rng(321 + ix)
        bank = []
        for x, y, r in (
            [(2.55, 0.45, 1.65), (6.7, 4.6, 2.7), (2, 12, 2.3)]
            if ix == 1
            else [(-2.3, -1.05, 1.05), (-6, 1.8, 2.12), (-4.4, 12, 3.4)]
        ):
            bank.append((x, y, r, 62))
            for j in range(4):
                b = j * 1.81
                bank.append(
                    (
                        x + np.cos(b) * 0.14 * r,
                        y + np.sin(b) * 0.14 * r,
                        r * rng.uniform(0.29, 0.61),
                        32 * j,
                    )
                )
        near = abs(u[g, :2]).max((1, 2)) < 18
        for x, y, s, a in bank + [
            (-1.45, -1.55, 1.6, 45),
            (-1.25, -1.48, 0.68, 17),
            (1.55, -0.88, 1.1, 6),
            (2.55, 0.13, 1.4, 111),
        ]:
            h = height(u, g[near], x, y)
            put("talus", rock, v, f, rock + "/hand.glb", (x, y, h - 0.042 * s), a, s)
        pos = (0, 0, height(u, g, 0, 0))
        yaw = 153 if ix == 1 else 211
        eye = [2, -8.4, 1.91] if ix == 1 else [-4.1, -7.25, 1.84]
        look = [3.4, 0.5, 0.99] if ix == 1 else [-3.3, 0.5, 0.79]
        lens = 23.5 if ix == 1 else 20.4
        sun = [0.83, 0.42, 0.36] if ix == 1 else [-0.8, 0.5, 0.22]
    for n, m, v, f in decode(path("robe-fit-medieval-ot-v2", "models/" + garb + ".glb")):
        put("robe." + n, "weave." + m, v, f, garb + ".glb", pos, yaw)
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
            )
    with np.load(base / (garb + "-frame.npz")) as rig:
        landmarks = {k: (metric(rig[k][None])[0] @ spin(yaw) + pos).tolist() for k in rig.files}
    cam = dict(eye=eye, look=look, lens=lens, hour="day" if ix < 2 else "dusk")
    xyz = np.concatenate([v[:, :3] for n, m, v, f in objects])
    size = np.ptp(xyz, axis=0)
    j = dict(
        scene=key,
        axis="Z up, positive angle about Z from X, metres. Transforms baked.",
        camera=cam,
        light=dict(sun=unit(np.array(sun)).tolist(), lamps=[]),
        size_m=size.tolist(),
        foot=pos,
        landmarks=landmarks,
        items=table,
    )
    Path("placements/" + key + ".json").write_text(json.dumps(j, indent=2, ensure_ascii=False) + "\n")
    file = Path("models/" + key + ".glb")
    write(file, objects, landmarks, j["light"]["sun"] if ix < 2 else None)
    print(key, len(objects), sum(len(q[-1]) for q in objects), file.stat().st_size, flush=True)
    assert file.stat().st_size <= 30000000


if __name__ == "__main__":
    for key in sys.argv[2:] or names:
        rebuild(key, Path(sys.argv[1]))
