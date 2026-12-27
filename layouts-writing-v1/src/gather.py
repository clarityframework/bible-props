"""Collect metre-scale proxies. Inputs are offline copies of the listed libraries."""

import json, os, sys
from pathlib import Path
import numpy as np
from mesh import ROOT, unit, spin
from readback import decode

paths = {k: Path(os.environ[k]) for k in ("WEAR", "SCRIBE", "LIB146", "LIB170")}
up = paths["LIB170"]
source = dict(np.load(up / "forms.npz", allow_pickle=False))
desc = json.loads((up / "forms.json").read_text())
data = {}
meta = {}
for k in (
    "warmer",
    "bearer",
    "walker",
    "figure",
    "stool",
    "jar",
    "urn",
    "pine",
    "grass",
    "block",
    "stand",
    "oil",
    "candle",
    "seat",
):
    meta[k] = desc[k]
    for t in ("_v", "_f"):
        data[k + t] = source[k + t]


def packet(k, pairs, center=None, reverse=False, size=None):
    n = 0
    allv = []
    allf = []
    for v, f in pairs:
        allv.append(v)
        allf.append(f + n)
        n += len(v)
    v = np.vstack(allv)
    f = np.vstack(allf).astype("i")
    p = v[:, :3]
    if reverse:
        p[:, :2] *= -1
        v[:, 3:5] *= -1
    if center is None:
        center = (p.min(0) + p.max(0))[:2] * 0.5
    p[:, :2] -= center
    p[:, 2] -= np.min(p[:, 2])
    if size is not None:
        s = np.array(size) / np.ptp(p, axis=0)
        p *= s
        v[:, 3:6] = unit(v[:, 3:6] / s)
    v[np.linalg.norm(v[:, 3:6], axis=1) < 0.5, 3:6] = [0, 0, 1]
    q = p[f]
    wrong = (q[:, :, 2].max(1) < 1.0e-6) & (
        np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] > 0
    )
    f[wrong] = f[wrong, ::-1]
    meta[k] = dict(
        size=np.ptp(p, axis=0).round(6).tolist(),
        low=p.min(0).round(6).tolist(),
        high=p.max(0).round(6).tolist(),
        faces=len(f),
    )
    data[k + "_v"] = np.float32(v)
    data[k + "_f"] = f
    print(k, len(f), meta[k]["size"], meta[k]["low"])


def cut(
    nodes,
    k,
    selected,
    default=1,
    person=False,
    body=False,
    c=None,
    reverse=False,
    do=None,
):
    take = []
    for name, g in nodes.items():
        if selected and name not in selected:
            continue
        for _, (v, f) in g.items():
            tag = 0
            rgb = v[:, 12:15].astype(float) * default
            if person:
                tag = 2
                if name.startswith("Body.") or any(
                    t in name
                    for t in (
                        "Neck",
                        "Face",
                        "Eye",
                        "Hair",
                        "Beard",
                        "Hand",
                        "Palm",
                        "Finger",
                        "Thumb",
                    )
                ):
                    tag = 1
                    if body:
                        rgb *= [0.644, 0.465, 0.42]
                elif body:
                    rgb = rgb * [0.32, 0.454, 0.387] + [0.018, 0.035, 0.045]
                if "Quill" in name:
                    tag = 6
            if c and name in c:
                rgb[:] = c[name]
            vv = np.c_[v[:, :6].astype(float), rgb, np.full(len(v), tag)]
            if name.endswith("Quill"):
                vv[:, 2] += 0.0053
            if do:
                vv, f = do(name, vv, f)
            take.append((vv, f))
    return take


def coarsen(name, p, f):
    step = 0.019
    idx = np.unique(
        np.c_[np.rint(p[:, :3] / step), p[:, 9]].astype("i"),
        axis=0,
        return_inverse=True,
    )[1].reshape(-1)
    q = np.zeros((idx.max() + 1, 10))
    np.add.at(q, idx, p)
    q /= np.bincount(idx)[:, None]
    q[:, 3:6] = unit(q[:, 3:6])
    f = idx[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 0] != f[:, 2]) & (f[:, 1] != f[:, 2])]
    f = f[np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]]
    ix, f = np.unique(f, return_inverse=True)
    return q[ix], f.reshape(-1, 3)


def glb(k):
    return decode(k, library=True)[0]


def scriptorium():
    lib = glb(paths["LIB146"] / "models/scriptorium.glb")
    c = dict(
        Binding=[0.183, 0.039, 0.014],
        Leaves=[0.645, 0.431, 0.232],
        Folio=[0.955, 0.829, 0.582],
        Desk=[0.265, 0.133, 0.061],
        Ends=[0.129, 0.059, 0.026],
        Shelf=[0.206, 0.091, 0.037],
    )
    for k, names in dict(
        desk="Desk",
        folio="Binding Folio Leaves Rubric Initial GoldLine",
        shelf="Ends Shelf Books",
        stack="Bound Pages Spine Rib",
        case="Binding Folio Leaves",
    ).items():
        packet(k, cut(lib, k, names.split(), c=c), reverse=True)
    for stem, k, xy in [
        ("Copyist", "copyist", [0.012, 0.54]),
        ("Reader", "monk", [1.492, -2.957]),
    ]:
        packet(
            k,
            cut(lib, k, [n for n in lib if n.startswith(stem)], person=True),
            reverse=True,
            center=xy,
        )
    packet(
        "kneel",
        cut(
            glb(ROOT / "out/kneel.glb"),
            "kneel",
            None,
            person=True,
            body=True,
            do=coarsen,
        ),
        center=[0, 0],
    )
    for k, stem in [("child", "child_1350"), ("parent", "worker_1350")]:

        def pose(name, v, f):
            p = v[:, :3]
            if k == "parent" and name in (
                "Body.arm",
                "Body.hand",
                "Sleeves",
                "Fastening",
            ):
                t = np.clip((1.38 - p[:, 2]) / 0.238, 0, 1)
                a = -1.126 * t * t * (3 - 2 * t)
                pivot = [0, -0.012, 1.37]
                p[:, 0] *= 1 - 0.55 * t * t
            elif name in ("Body.head", "Body.hair", "Coif"):
                a = -0.163 if k == "child" else 0.403
                pivot = [0, -0.04, 1.043 if k == "child" else 1.525]
                if name == "Body.hair":
                    v[:, 6:9] = [0.056, 0.019, 0.01]
                if name == "Coif":
                    v[:, 6:9] = [0.691, 0.492, 0.294]
            else:
                if name == "Tunic":
                    v[:, 6:9] = (
                        [0.055, 0.303, 0.277] if k == "child" else [0.468, 0.163, 0.049]
                    )
                if name == "Sleeves":
                    v[:, 6:9] = [0.181, 0.352, 0.328]
                return coarsen(name, v, f)
            p -= pivot
            for s in (0, 3):
                y, z = v[:, s + 1].copy(), v[:, s + 2].copy()
                v[:, s + 1] = y * np.cos(a) - z * np.sin(a)
                v[:, s + 2] = y * np.sin(a) + z * np.cos(a)
            p += pivot
            return coarsen(name, v, f)

        packet(
            k,
            cut(
                glb(ROOT / ("out/" + stem + ".glb")),
                k,
                None,
                person=True,
                body=True,
                do=pose,
            ),
            center=[0, 0],
        )


def paper():
    g = glb(paths["SCRIBE"] / "assets/tools.glb")
    packet(
        "inkpot",
        cut(
            g,
            "inkpot",
            ["Inkwell", "Inlay", "Liquid"],
            c=dict(
                Inkwell=[0.056, 0.034, 0.018],
                Inlay=[0.594, 0.366, 0.079],
                Liquid=[0.003, 0.002, 0.001],
            ),
        ),
    )
    packet(
        "calamus",
        cut(
            g,
            "calamus",
            ["Calamus", "Wet_nib", "Bands"],
            c=dict(
                Calamus=[0.53, 0.287, 0.104],
                Bands=[0.221, 0.043, 0.012],
                Wet_nib=[0.013, 0.008, 0.002],
            ),
        ),
    )
    g = glb(paths["SCRIBE"] / "assets/codex.glb")
    # Distant book. Preserve each half of the cover and clasp, then use the
    # original gathering extents for two closed paper blocks.
    pieces = cut(
        g,
        "book",
        ["Cover", "Spine", "Clasp", "Stud", "Hook"],
        default=[0.182, 0.061, 0.025],
    )
    v, f = next(iter(g["Gatherings"].values()))
    for side in (-1, 1):
        p = v[v[:, 0] * side > 0, :3]
        lo, hi = p.min(0), p.max(0)
        lo[2] = 0.012
        hi[2] = 0.028
        pieces.append(box(lo, hi, [0.889, 0.774, 0.573]))
    packet("book", pieces)
    g = glb(paths["SCRIBE"] / "assets/letter.glb")
    v, f = next(iter(g["Letter"].values()))
    w, d, h = np.ptp(v[:, :3], axis=0)
    packet(
        "letter",
        [box([-0.5 * w, -0.5 * d, 0], [0.5 * w, 0.5 * d, h], [0.876, 0.759, 0.518])],
    )


def box(lo, hi, c):
    p = (
        np.array(
            [
                [0, 0, 0],
                [1, 0, 0],
                [1, 1, 0],
                [0, 1, 0],
                [0, 0, 1],
                [1, 0, 1],
                [1, 1, 1],
                [0, 1, 1],
            ]
        )
        * (np.array(hi) - lo)
        + lo
    )
    tris = np.array(
        [
            [0, 3, 2, 1],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7],
        ]
    )
    q = p[tris]
    n = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]))
    return np.c_[
        q.reshape(-1, 3), np.repeat(n, 4, axis=0), np.tile(c, (24, 1)), np.zeros(24)
    ], np.arange(24).reshape(6, 4)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)


def vessel():
    # Open neck and one continuous clay wall.
    outline = [
        (0, 0),
        (0.12, 0),
        (0.16, 0.056),
        (0.201, 0.132),
        (0.262, 0.392),
        (0.274, 0.685),
        (0.269, 0.791),
        (0.239, 0.895),
        (0.154, 0.969),
        (0.133, 1.019),
        (0.152, 1.034),
        (0.153, 1.059),
        (0.137, 1.073),
        (0.113, 1.073),
        (0.105, 1.044),
        (0.115, 1.003),
        (0.118, 0.983),
        (0.213, 0.874),
        (0.239, 0.798),
        (0.238, 0.378),
        (0.17, 0.184),
        (0.122, 0.052),
        (0, 0.052),
    ]
    packet("pot", [lathe(outline, [0.623, 0.247, 0.102])])
    packet(
        "lid",
        [
            lathe(
                [
                    (0, 0),
                    (0.149, 0),
                    (0.16, 0.009),
                    (0.157, 0.034),
                    (0.128, 0.048),
                    (0.061, 0.056),
                    (0.043, 0.067),
                    (0.036, 0.08),
                    (0.046, 0.095),
                    (0.043, 0.113),
                    (0, 0.113),
                ],
                [0.413, 0.112, 0.028],
            )
        ],
    )
    packet(
        "stamp",
        [
            lathe(
                [(0, 0), (0.022, 0), (0.024, 0.003), (0.021, 0.007), (0, 0.007)],
                [0.49, 0.023, 0.012],
            )
        ],
    )


def lathe(curve, color):
    p = []
    f = []
    n = 32
    for i, (r, h) in enumerate(curve):
        for j in range(n):
            a = j * 2 * np.pi / n
            normal = np.array([np.cos(a), np.sin(a), 0.0])
            before = np.array(curve[max(0, i - 1)])
            after = np.array(curve[min(len(curve) - 1, i + 1)])
            dr, dz = after - before
            N = unit(normal * dz - [0, 0, dr])
            p.append(
                [
                    *(normal * r + [0, 0, h]),
                    *N,
                    *np.array(color) * (0.444 if i in (8, 9, 13, 15) else 1),
                    0,
                ]
            )
            if i:
                a = (i - 1) * n + j
                b = (i - 1) * n + (j + 1) % n
                if curve[i - 1][0] > 0:
                    f.append([a, b, b + n])
                if r > 0:
                    f.append([a, b + n, a + n])
    return np.array(p), np.array(f)


if __name__ == "__main__":
    scriptorium()
    paper()
    vessel()
    np.savez_compressed(ROOT / "forms.npz", **data)
    (ROOT / "forms.json").write_text(json.dumps(meta, indent=2) + "\n")
