"""Convert a layout into the same solids for checks and preview rendering."""

import ctypes as C
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

from geometry import ROOT, combine, export
from parts_scene import courses, letters, ring, signet


@lru_cache(maxsize=1)
def source():
    with np.load(ROOT / "cast.npz", allow_pickle=False) as f:
        return {k: f[k] for k in f}


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-10)


def spin(angle):
    a = np.radians(angle)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def block():
    v = []
    f = []
    for i in range(3):
        for sign in [-1, 1]:
            s = len(v)
            axis = np.roll(np.eye(3), i, axis=1)
            for a, b in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
                v.append(
                    [
                        *((np.array([sign, a * sign, b]) @ axis) * 0.5),
                        *(axis[0] * sign),
                        1,
                        1,
                        1,
                    ]
                )
            f.extend([[s, s + 1, s + 2, 1], [s, s + 2, s + 3, 1]])
    return np.array(v, "f"), np.array(f, "i")


def turn(profile, k, n=16, colour=(1, 1, 1)):
    arr = []
    faces = []
    for j, (r, z) in enumerate(profile):
        a, h = profile[max(j - 1, 0)]
        b, l = profile[min(j + 1, len(profile) - 1)]
        for i in range(n):
            t = i * 2 * np.pi / n
            x, y = np.cos(t), np.sin(t)
            arr.append([r * x, r * y, z, x * (l - h), y * (l - h), a - b, *colour])
            if j:
                k0 = j * n + i
                k1 = j * n + (i + 1) % n
                faces.extend([[k0 - n, k1 - n, k0, k], [k1 - n, k1, k0, k]])
    for i in range(1, n - 1):
        s = len(arr) - n
        faces.extend([[0, i + 1, i, k], [s, s + i, s + i + 1, k]])
    v = np.array(arr, "f")
    v[:, 3:6] = unit(v[:, 3:6])
    return v, np.array(faces, "i")


def tree():
    g = source()
    v = g["trunk_v"]
    f = g["trunk_f"]
    groups = [(v, f)]
    rng = np.random.default_rng(717)
    p = v[v[:, 2] > 2.12, :3]
    centres = p[[p[:, 2].argmax()]]
    while len(centres) < 45:
        dist = np.linalg.norm(p[:, None, :] - centres[None, :, :], axis=-1).min(1)
        centres = np.vstack([centres, p[dist.argmax()]])
    for c in centres:
        for i in range(3):
            a, b = turn(
                [
                    (0.078, -0.37),
                    (0.48, -0.14),
                    (0.58, 0.19),
                    (0.32, 0.345),
                    (0.067, 0.48),
                ],
                3,
                7,
                [0.091, 0.149, 0.054],
            )
            a[:, :3] *= rng.uniform(0.61, 1.13, [1, 3])
            a[:, :3] += c + rng.uniform(-0.17, 0.17, 3)
            a[:, 6:9] *= rng.uniform(0.64, 1.45)
            groups.append((a, b))
    return combine(groups)


@lru_cache(maxsize=None)
def base(k):
    if k == "slope":
        rows = 40
        q = []
        t = []
        for i in range(30):
            y = i / 29
            for j in range(rows):
                x = j / (rows - 1)
                z = 6.312 * (1 - y**1.146) + y * (1 - y) * (
                    0.7 * np.sin(61 * x + 12 * y) + 2 * np.cos(21 * x + 3 * y)
                )
                q.append([100 * x - 50, 34 * y - 17, z, 0, 0.19, 1, 1, 1, 1])
                v0 = i * rows + j
                if i * j:
                    t.extend(
                        [
                            [v0 - rows - 1, v0 - rows, v0, 0],
                            [v0 - rows - 1, v0, v0 - 1, 0],
                        ]
                    )
        v, f = np.array(q, "f"), np.array(t, "i")
        v[:, 3:6] = unit(v[:, 3:6])
    elif k == "olive":
        v, f = tree()
    elif k == "steps":
        v, f = courses(block)
    elif k == "inscription":
        v, f = letters(block)
    elif k == "lining":
        v, f = ring(1.08, 1.486, 3.98, [0.313, 0.203, 0.119])
    elif k == "stonefloor":
        v, f = ring(1.4864, 37, 0.369, [0.442, 0.306, 0.212])
    elif k in ("seal", "seal2"):
        v, f = signet(turn, 5 if k == "seal" else 8)
    elif k == "cap":
        v, f = turn(
            [
                (0.0004, 0.066),
                (0.113, 0.066),
                (0.117, 0),
                (0.128, 0),
                (0.133, 0.008),
                (0.132, 0.034),
                (0.129, 0.047),
                (0.116, 0.052),
                (0.096, 0.123),
                (0.082, 0.138),
                (0.001, 0.141),
            ],
            7,
            28,
        )
        v[:, 1] *= 1.11
        v[:, 6:9] = [0.196, 0.048, 0.029]
        v[v[:, 2] < 0.05, 6:9] = [0.888, 0.538, 0.108]
    elif k == "block":
        v, f = block()
    elif k == "post":
        v, f = turn(
            [
                (0.59, 0),
                (0.59, 0.034),
                (0.45, 0.06),
                (0.401, 0.12),
                (0.359, 0.86),
                (0.48, 0.9),
                (0.596, 0.949),
                (0.596, 1),
            ],
            1,
            20,
        )
    elif k == "tube":
        v, f = turn([(0.5, 0), (0.5, 1)], 1)
    elif k == "blaze":
        v, f = turn(
            [
                (0.367, 0),
                (0.439, 0.094),
                (0.46, 0.21),
                (0.411, 0.29),
                (0.349, 0.4),
                (0.318, 0.467),
                (0.269, 0.566),
                (0.223, 0.651),
                (0.179, 0.731),
                (0.09, 0.84),
                (0.046, 0.92),
                (0.007, 1),
            ],
            5,
            34,
        )
        theta = np.arctan2(v[:, 1], v[:, 0])
        t = v[:, 2].copy()
        v[:, :2] *= (
            0.74 + 0.26 * np.sin(6 * theta + 3 * t) + 0.17 * np.sin(9 * theta + t)
        )[:, None]
        v[:, 0] += 0.083 * np.sin(13 * t) * t + 0.113 * t
        v[:, 1] += 0.084 * np.cos(13 * t) * t
        v[:, 2] *= 1 + (0.289 * np.sin(5 * theta) + 0.061 * np.cos(9 * theta)) * np.sin(
            np.pi * t
        )
    elif k == "scroll":
        v, f = turn(
            [
                (0.111, 0),
                (0.126, 0.081),
                (0.104, 0.086),
                (0.104, 0.92),
                (0.126, 0.925),
                (0.111, 1),
            ],
            4,
            14,
        )
    else:
        v = source()[k + "_v"]
        f = source()[k + "_f"]
    v = v.copy()
    if k == "skiff":
        # Keep the original inner hull and add an outward 27 mm skin at the gunwales.
        t = f[:, :3]
        n = len(v)
        e = np.vstack([t[:, [i, (i + 1) % 3]] for i in range(3)])
        _, idx, num = np.unique(
            np.sort(e, axis=1), axis=0, return_index=True, return_counts=True
        )
        a, b = e[idx[num == 1]].T
        w = v.copy()
        w[:, 0] += 0.027 * np.sign(w[:, 0])
        w[:, 2] -= 0.014
        w[:, 3:6] *= -1
        faces = np.vstack(
            [t, t[:, ::-1] + n, np.c_[b, a, a + n], np.c_[b, a + n, b + n]]
        )
        v = np.vstack([v, w])
        f = np.c_[faces, np.full(len(faces), 2, "i")].astype("i")
    v[:, 2] -= v[:, 2].min()
    return v, f


def local(obj):
    v, f = base(obj["model"])
    v = v.copy()
    scale = np.array(obj["scale"])
    m = spin(obj["yaw_deg"])
    v[:, :3] = v[:, :3] * scale @ m.T + obj["at"]
    v[:, 3:6] = unit(v[:, 3:6] / scale @ m.T)
    tint = np.array(obj["colour"])
    if "pose" in obj:
        ids = np.unique(f[np.isin(f[:, 3], [10, 12]), :3])
        v[ids, 6:9] = tint * (0.46 + v[ids, 6:9].mean(1, keepdims=True) * 1.18)
    else:
        v[:, 6:9] *= tint
    if "material" in obj:
        f = f.copy()
        f[:, 3] = obj["material"]
    return v, f


def assemble(shot):
    return {o["id"]: local(o) for o in shot["objects"]}


def project(c, xyz):
    eye = np.asarray(c["eye"])
    forward = unit(c["look"] - eye)
    right = unit(np.cross(forward, [0, 0, 1]))
    up = np.cross(right, forward)
    ray = np.asarray(xyz) - eye
    dep = ray @ forward
    return np.stack(
        [
            0.5 + c["lens"] / 36 * (ray @ right) / dep,
            0.5 - c["lens"] / 20.25 * (ray @ up) / dep,
            dep,
        ],
        axis=-1,
    )


@lru_cache(maxsize=1)
def renderer():
    lib = C.CDLL(str(ROOT / "proof.so"))
    a, p = C.c_int, C.c_void_p
    lib.expose.argtypes = [p, p, a, a, p, a, a, p, p]
    lib.expose.restype = None
    return lib


def picture(shot, meshes, width, side):
    c = shot["camera"]
    l = shot["light"]
    args = np.array(
        [
            *c["eye"],
            *c["look"],
            c["lens"],
            *l["to_source"],
            *l["rgb"],
            l["key"],
            l["night"],
            *l["origin"],
            l["power"],
            l["cloud"],
            l["haze"],
            l["exposure"],
        ],
        "f",
    )
    v, f = combine(meshes.values())
    ids = np.repeat(np.arange(1, len(meshes) + 1), [len(b) for a, b in meshes.values()])
    f = np.ascontiguousarray(np.c_[f, ids], dtype="i")
    v = np.ascontiguousarray(v, dtype="f")
    assert len(args) == 22 and np.isfinite(v).all() and f[:, :3].max() < len(v)
    data = np.empty((width * 9 // 16, width, 3), "u1")
    owner = np.empty(data.shape[:2], "uint16")
    renderer().expose(
        v.ctypes.data,
        f.ctypes.data,
        len(v),
        len(f),
        args.ctypes.data,
        width,
        side,
        data.ctypes.data,
        owner.ctypes.data,
    )
    return Image.fromarray(data), owner


def save(scene, folder, width=640, side=1, solids=False):
    meshes = assemble(scene)
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    key = folder / scene["id"]
    if solids:
        export(key.with_suffix(".glb"), meshes)
    im, mask = picture(scene, meshes, width, side)
    im.save(key.with_suffix(".jpg"), quality=94, subsampling=0)
    return im, mask
