import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

root = Path(sys.argv[1]).resolve()
src = root / "polish-crowds-v1"
sys.path.insert(0, str(src))
from direct import layout, score
from parts import load_glb, unit
from people import mesh

from geometry import combine, compact, layers

bag = {}


def decimate(v, f, h):
    if h == 0:
        return v, f
    mat = np.zeros(len(v), int)
    mat[f[:, :3]] = f[:, 3:4]
    key = np.c_[np.floor(v[:, :3] / h + 0.5), mat]
    idx, inv = np.unique(key.astype("i"), axis=0, return_inverse=True)
    j = inv.ravel()
    q = np.empty((len(idx), 9), "f")
    for k in range(9):
        q[:, k] = np.bincount(j, v[:, k]) / np.bincount(j)
    q[:, 3:6] = unit(q[:, 3:6] + [0, 0, 1e-7])
    q[:, 2] += (
        0.0025
        * (1 + np.cos(q[:, 0] * 25 + q[:, 1] * 17))
        * np.clip((0.02 - q[:, 2]) * 60, 0, 1)
    )
    t = j[f[:, :3]]
    b = np.sort(t, axis=1)
    ok = np.all(np.diff(b, axis=1) > 0, axis=1)
    u, i = np.unique(b[ok], axis=0, return_index=True)
    return compact(q, np.c_[t[ok], f[ok, 3]][i].astype("i"))


def add(name, v, f, h=0, feet=True):
    v = v[:, :9].copy()
    v[:, 2] -= v[:, 2].min()
    if not feet:
        v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) * 0.5
    q, t = decimate(v, f, h)
    q[:, 2] -= q[:, 2].min()
    q[:, 3:6] = unit(q[:, 3:6] + [0, 0, 1e-9])
    bag[name + "_v"] = q.astype("f")
    bag[name + "_f"] = t.astype("i")
    print(name, len(t), np.round(np.ptp(q[:, :3], 0), 2), flush=True)


def cast():
    raw = np.load(root / "listening-crowd-v1/points/stand200.npz")
    low = layout("ground", 200, 137)[0]
    seated = score(low, 0, np.arange(4) / 24, "quiet")
    for i, idx in enumerate([6, 23, 25, 44, 57, 64, 77, 81, 82, 97, 103, 110]):
        for how in ["stand", "sit"] + (
            ["call", "walk", "anger", "read", "work", "glean", "haul", "mend"]
            if i < 3
            else []
        ):
            down = how in ("sit", "mend")
            a = (low if down else raw["profiles"])[idx].copy()
            pose = (seated if down else raw["keys"])[0, idx].copy()
            if how == "walk":
                pose[11] -= 0.156
                pose[14] += 0.156
                pose[16] = 0.46
            if a[34] in [6, 9, 10]:
                a[34] = 0
            if how in ("call", "read", "anger"):
                a[6] = 0
                a[8] = 1
                pose[6] = 0.91
                pose[1] = 0.031
                pose[3] = 0.211 if how == "read" else 0.033
                a[34] = 11 if how == "call" else 2
            if how in ("glean", "work", "haul", "mend"):
                a[34] = 2 if how in ("mend", "work") else 0
                pose[3] = 0.356 if how != "glean" else 0.214
                pose[20] = 0.136 if how == "work" else 0.03
                pose[1] = 0.107
                pose[6] = 0.963
            v, f, j = mesh(a, pose, int(not down), 0, 1)
            if how in ("call", "anger", "read"):
                for pos in [1] if how == "call" else [0, 1]:
                    pivot = j[6 + pos]
                    side = 1 if pos else -1
                    mask = (v[:, 11] == pos + 2) | (
                        (v[:, 11] == 5) & (v[:, 0] * side > 0)
                    )
                    hand = j[10 + pos] - pivot
                    goal = np.array(
                        [side * 0.548, 0.58, 0.061]
                        if how == "call"
                        else [side * 0.17, 0.46, 0.45]
                        if how == "anger"
                        else [-0.1 * side, 0.33, -0.157]
                    )
                    r = Rotation.align_vectors(
                        goal / np.linalg.norm(goal), hand / np.linalg.norm(hand)
                    )[0].as_matrix()
                    v[mask, :3] = (v[mask, :3] - pivot) @ r.T + pivot
                    v[mask, 3:6] = v[mask, 3:6] @ r.T
            if how in ("glean", "haul", "work", "mend"):
                for side in [-1, 1]:
                    u = int(side == 1)
                    pos = j[6 + u]
                    mask = (v[:, 11] == u + 2) | (
                        (v[:, 11] == 5) & (v[:, 0] * side > 0)
                    )
                    hand = j[10 + u] - pos
                    goal = {
                        "glean": [0.048 * side, 0.88, 0.293 if side == 1 else -0.417],
                        "haul": [0.24 * side, 0.21, -0.95],
                        "work": [-0.089 * side, 0.76, -0.37],
                        "mend": [-0.14 * side, 0.66, -0.457],
                    }[how]
                    r = Rotation.align_vectors(
                        np.array(goal) / np.linalg.norm(goal),
                        hand / np.linalg.norm(hand),
                    )[0].as_matrix()
                    v[mask, :3] = (v[mask, :3] - pos) @ r.T + pos
                    v[mask, 3:6] = v[mask, 3:6] @ r.T
                if how in ("glean", "haul"):
                    pivot = np.zeros(3)
                    pivot[2] = v[:, 2].max() * (0.433 if how == "glean" else 0.477)
                    w = np.clip((v[:, 2] - pivot[2] + 0.131) / 0.324, 0, 1)[:, None]
                    w[(v[:, 11] == 3) | (v[:, 11] == 2) | (v[:, 11] == 5)] = 1
                    r = Rotation.from_euler(
                        "x", -81 if how == "glean" else -19, degrees=True
                    ).as_matrix()
                    v[:, :3] += w * ((v[:, :3] - pivot) @ r.T + pivot - v[:, :3])
                    v[:, 3:6] += w * (v[:, 3:6] @ r.T - v[:, 3:6])
            if how == "glean":
                z = v[:, 2].copy()
                t = np.clip(z / 0.598, 0, 1)
                v[:, 2] -= 0.136 * t
                v[:, 1] += 0.073 * np.sin(np.pi * t)
            v[:, 6:9] = v[:, 6:9] ** 0.82
            add(how + str(i), v, f, 0.029)


def extract(p, names, colour, kind):
    seq = []
    for key in names:
        a, b = p.nodes[key]
        v, f = compact(p.v, p.f[a:b])
        v = v[:, :9].copy()
        v[:, 6:9] = colour
        f[:, 3] = kind
        seq.append((v, f))
    return combine(seq)


def objects():
    bp = root / "galilee-village-v1/models"
    p = load_glb(bp / "quay.glb", "quay")
    v, f = extract(p, ["Skiff"], [0.247, 0.116, 0.052], 2)
    add("skiff", v, f, 0, False)
    p = load_glb(bp / "chalk.glb", "chalk")
    v, f = extract(p, ["Well_coping"], [0.484, 0.402, 0.302], 1)
    add("well", v, f, 0, False)
    p = load_glb(bp / "farm.glb", "field")
    v, f = extract(p, ["Barley0-000"], [0.837, 0.523, 0.177], 3)
    v[:, 1] += 0.286 * v[:, 2] ** 2
    add("barley", v, f, 0, False)
    p = load_glb(root / "animals-v2/glb/sheep.glb", "sheep")
    v, f = combine(
        [
            extract(
                p,
                [key],
                [0.721, 0.668, 0.513]
                if key in ("body", "tail", "neck")
                else [0.196, 0.123, 0.076],
                7,
            )
            for key in p.nodes
        ]
    )
    add("sheep", v, f, 0.026, False)
    for name, num, h, tint in [
        ("bowl", "03", 0.009, [0.477, 0.167, 0.073]),
        ("cup", "07", 0.005, [0.465, 0.21, 0.094]),
        ("basket", "08", 0.003, [0.516, 0.317, 0.144]),
        ("bread", "12", 0.004, [0.921, 0.552, 0.228]),
        ("figs", "13", 0.005, [0.313, 0.134, 0.08]),
        ("net", "27", 0.003, [0.347, 0.214, 0.103]),
        ("rope", "29", 0.005, [0.448, 0.283, 0.126]),
        ("sack", "32", 0.017, [0.53, 0.393, 0.227]),
        ("bucket", "99", 0.008, [0.206, 0.121, 0.056]),
        ("urn", "04", 0.017, [0.57, 0.235, 0.11]),
        ("brazier", "19", 0.024, [0.32, 0.172, 0.073]),
        ("table", "20", 0.018, [0.257, 0.146, 0.061]),
        ("lamp", "15", 0.006, [0.65, 0.32, 0.142]),
        ("seat", "21", 0.021, [0.23, 0.127, 0.071]),
        ("log", "44", 0.045, [0.216, 0.103, 0.047]),
        ("sheet", "papyrus", 0.016, [0.86, 0.68, 0.398]),
    ]:
        path = root / (
            f"household-v2/near/{num}.glb"
            if num.isdigit()
            else "writing-v1/assets/papyrus.glb"
        )
        g = load_glb(path, name)
        v, f = extract(g, g.nodes, tint, 2 if name in ("table", "seat", "log") else 4)
        add(name, v, f, h, False)


def tree():
    for parent, n, v, m in layers(root / "olive-grove-v4/assets/grove.glb"):
        if parent != "Olive 07" or "Wood" not in m:
            continue
        if n == "Structure":
            t = m["Wood"]
            v, f = compact(v, np.c_[t, np.full(len(t), 2, "i")])
            print("wood", v.shape, np.round(v.min(0)[:3], 2), np.round(v.max(0)[:3], 2))
            z = v[:, 2].min()
            v[:, :2] -= v[v[:, 2] < z + 0.21, :2].mean(0)
            v[:, 6:9] = [0.154, 0.081, 0.043]
            add("trunk", v, f, 0.045)
            break


cast()
objects()
tree()
np.savez_compressed("cast.npz", **bag)
