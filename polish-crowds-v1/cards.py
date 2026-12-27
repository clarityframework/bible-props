"""Measure the assembled scenes. A temporary metric figure is never put in the beauty renders."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from geometry import NAMES, ROOT, export
from measure import floor, gap, intersect
from render import load, titles


def surface_z(tris, x, y):
    return -gap(tris, np.array([x, y, 0]))


def ground(x, y, name="hill"):
    return surface_z(floor(load(name)), x, y)


def gauge(x, y, z, angle):
    v = []
    f = []

    def part(cx, cy, cz, w, depth, h):
        k = len(v)
        v.extend(
            [
                [cx + a * w / 2, cy + b * depth / 2, cz + c * h / 2]
                for a in [-1, 1]
                for b in [-1, 1]
                for c in [-1, 1]
            ]
        )
        for a, b, c, d in [
            [0, 1, 3, 2],
            [4, 6, 7, 5],
            [0, 4, 5, 1],
            [2, 3, 7, 6],
            [0, 2, 6, 4],
            [1, 5, 7, 3],
        ]:
            f.extend([[k + a, k + b, k + c, 8], [k + a, k + c, k + d, 8]])

    for i in [-1, 1]:
        part(0, i * 0.083, 0.033, 0.211, 0.084, 0.066)
    for i in [-1, 1]:
        part(-0.018, i * 0.083, 0.465, 0.122, 0.119, 0.801)
        part(0, i * 0.197, 1.07, 0.099, 0.076, 0.526)
    part(0, 0, 1.088, 0.211, 0.332, 0.605)
    part(0, 0, 1.404, 0.112, 0.099, 0.14)
    part(0, 0, 1.58, 0.19, 0.149, 0.24)
    a = math.radians(angle)
    s = math.sin(a)
    c = math.cos(a)
    t = np.array(v) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, z]
    assert abs(np.ptp(t[:, 2]) - 1.7) < 1e-6
    return np.column_stack(
        (t, np.tile([0, 0, 1, 0.084, 0.077, 0.071], (len(t), 1)))
    ).astype("f"), np.array(f, "i")


def ray(scene):
    c = scene["camera"]
    eye = np.array(c["eye"])
    d = np.array(c["look"]) - eye
    D = np.linalg.norm(d)
    d = d / D
    hits = []
    for n, (v, f) in scene["meshes"].items():
        a, b, h = v[f[:, :3], :3].transpose(1, 0, 2)
        u = b - a
        x = h - a
        z = np.cross(d, x)
        t = np.einsum("ij,ij->i", u, z)
        t[np.abs(t) < 1e-10] = np.nan
        off = eye - a
        e = np.cross(off, u)
        s = np.einsum("ij,ij->i", off, z) / t
        q = e @ d / t
        dist = np.einsum("ij,ij->i", x, e) / t
        ok = (s >= 0) & (q >= 0) & (s + q <= 1) & (dist > 0)
        if np.any(ok):
            i = int(np.argmin(np.where(ok, dist, np.inf)))
            hits.append((float(dist[i]), n, NAMES[f[i, 3]]))
    h = min(hits, default=(1e3, "clear", "sky"))
    print("centre", h, "to subject", round(D, 3))
    assert h[0] > 0.55 * D and h[1].startswith(("actor-", "oil-", "ground", "paving"))
    return h


def card(s):
    key = s["id"]
    c = s["camera"]
    if key in ("apart", "lamps"):
        subject = s["actors"][0 if key == "apart" else 3]
        c = dict(c, look=np.mean(subject["joints"][:2], 0).tolist())
    k = list(titles).index(key)
    hour = ["day", "day", "night"][k]
    pos = [[0, 1.2, 90], [0, -3, 90], [0, -7.5, 90]][k]
    lo = np.min([v[:, :3].min(0) for v, _ in s["meshes"].values()], 0)
    hi = np.max([v[:, :3].max(0) for v, _ in s["meshes"].values()], 0)
    return {
        "name": key,
        "kind": "place",
        "ja": titles[key],
        "words": [
            "丘 聞く 斜面 百人 hillside listeners crowd",
            "門前 石畳 離れる gate circle apart",
            "灯 夜 広場 thirty lamps night",
        ][k].split(),
        "module": "render.py",
        "call": f"load('{key}')",
        "world": "bible",
        "hours": [hour],
        "size_m": (hi - lo).tolist(),
        "ground": f"cards.ground(x,y,'{key}')",
        "stand": [pos],
        "views": [{**c, "hour": hour, "says": titles[key]}],
        "light": {
            "sun": s["light"]["sun"],
            "lamps": [a["center"] for a in s["light"]["lamps"]],
        },
        "never": ["顔の接写、群衆全体の歩行、人物や遺構の特定"],
        "from": "See 使った部品.csv and SOURCES.md for assembly rights, CMU and MIT notices.",
    }


def check(name, write=False, out=None):
    path = ROOT / (name + ".part.json")
    if write:
        path.write_text(
            json.dumps(card(load(name)), ensure_ascii=False, indent=2) + "\n"
        )
    row = json.loads(path.read_text())
    assert (
        row["name"] == name
        and row["module"] == "render.py"
        and row["call"] == f"load('{name}')"
    )
    scene = load(row["name"])
    assert row == card(scene)
    tri = floor(scene)
    scene["camera"] = row["views"][0]
    ray(scene)
    for x, y, angle in row["stand"]:
        z = ground(x, y, name)
        proxy = gauge(x, y, z, angle)
        pts = proxy[0][:16:2, :3]
        delta = max(abs(surface_z(tri, a, b) - c) for a, b, c in pts)
        print(name, "height", z, "foot mm", 1000 * float(delta), flush=True)
        assert delta < 0.01
        for k, mesh in scene["meshes"].items():
            if k not in ("ground", "paving"):
                assert not intersect(proxy, mesh), k
        if out:
            out.mkdir(exist_ok=True, parents=True)
            models = {n: (v, f) for n, (v, f) in scene["meshes"].items()}
            models["reference-person"] = proxy
            export(out / (name + ".glb"), models)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--probe", type=Path)
    p.add_argument("names", nargs="*")
    opt = p.parse_args()
    for n in opt.names or titles:
        check(n, opt.write, opt.probe)
