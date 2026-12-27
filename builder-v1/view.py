"""CPU lighting for generated architecture. Requires OpenMP and Embree 4."""

import argparse
import ctypes as C
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

from buildings import EXAMPLES, make
from mesh import V, Z, rz, unit
from stone import SURF, WOOD, Site


def tree(s, p, height, seed):
    rng = np.random.default_rng(seed)
    p = V(p)
    t = p + [0.091, 0.118, height * 0.386]
    s.rod(p, t, height * 0.045, "oak", 8, height * 0.021)
    for angle in np.arange(6) * 1.047:
        b = t + height * V(
            [0.304 * np.cos(angle), 0.31 * np.sin(angle), rng.uniform(0.143, 0.378)]
        )
        s.rod(t - 0.104 * height * Z, b, height * 0.027, "oak", 6, height * 0.009)
        for _ in range(5):
            c = b + rng.normal(0, 0.115 * height, 3)
            s.rod(b, c, height * 0.008, "cedar", 5, height * 0.002)
            u = rng.normal(size=(67, 3)) * [0.114, 0.105, 0.119] * height + c
            d = rng.normal(size=u.shape) * [0.024, 0.019, 0.019] * height
            e = rng.normal(size=u.shape) * [0.026, 0.029, 0.032] * height
            v = np.stack([u + d, u + e, u - d, u - e], axis=1)
            f = np.array([[0, 1, 2], [0, 2, 3]]) + np.arange(len(v))[:, None, None] * 4
            s.add(v, f, rng.choice(["olive", "green"]))


def landscape(sc, rng):
    angle, radius = np.meshgrid(
        np.linspace(0, 2 * np.pi, 474), np.linspace(56, 245, 67)
    )
    x = radius * np.cos(angle)
    y = radius * np.sin(angle)
    peak = (
        np.cos(6 * angle + 0.028 * radius)
        + 0.59 * np.sin(13 * angle + 0.086 * radius)
        + 0.321 * np.sin(31 * angle + 0.16 * radius)
    )
    height = 1.4 + peak * 2.77 + 0.067 * radius + 0.132 * rng.standard_normal(x.shape)
    sc.panel(
        np.stack([x, y, height * np.clip((radius - 58) / 32, 0, 1) - 0.39], 2), "sandy"
    )


def surround(s):
    rng = np.random.default_rng(501)
    sc = Site("Landscape", 309, 0.84, 0.01, 1)
    x0, x1, y0, y1 = s.bound
    if s.root not in ("well", "cistern"):
        sc.box([0, 0, -0.368], [340, 340, 0.69], "soil")
    else:
        r = 0.92 if s.root == "well" else 2.54
        sc.spin([0, 0, -0.03], Z, [(0, r), (0, 210)], "soil", 64)
    landscape(sc, rng)
    for i in range(74):
        x = rng.uniform(x0 - 1, x1 + 1)
        y = y0 - rng.uniform(0.011, 0.52)
        if abs(x) < 1.88:
            continue
        rad = rng.uniform(0.033, 0.142)
        sc.oval(
            [x, y, -0.016],
            [rad, 0.82 * rad, 0.61 * rad],
            rng.choice(["stone", "sandy", "slate"]),
            rz(rng.random() * 3.142),
            7,
            4,
            0.74,
        )
    # Roadside chips and dry stems stop at the footprint.
    for i in range(365):
        x, y = rng.uniform([-16, -18], [16, 16])
        if x0 < x < x1 and y0 < y < y1:
            continue
        r = 10 ** rng.uniform(-1.78, -0.712)
        sc.oval(
            [x, y, -0.014],
            [r, 0.664 * r, r * 0.448],
            rng.choice(["stone", "sandy", "slate"]),
            rz(rng.random() * 3),
            6,
            4,
            0.78,
        )
        if i % 9 == 0:
            for k in range(16):
                tip = rng.normal(size=2) * 0.113
                h = rng.uniform(0.08, 0.31)
                sc.rod(
                    [x, y, -0.056],
                    [x + tip[0], y + tip[1], h],
                    0.012,
                    "reed" if k % 3 else "olive",
                    4,
                    0.002,
                )
    for i, p in enumerate(
        [
            (x0 - 1.811, y1 + 0.22, -0.09),
            (x1 + 2.93, y1 - 1, -0.05),
            (x0 - 2.466, y0 + 0.47, -0.06),
        ]
    ):
        tree(sc, p, rng.uniform(2.41, 3.74), 33 + i)
    return sc


def pack(*models):
    v = []
    f = []
    ix = 0
    keys = list(SURF)
    mats = []
    for name, (c, r, _) in SURF.items():
        mode = (
            1
            if name in WOOD
            else 2
            if name == "soil"
            else 3
            if name in ("aqua", "marble", "gold")
            else 0
        )
        mats.append(
            [
                *(V(tuple(bytes.fromhex(c))) / 255.0) ** 2,
                r,
                0,
                mode,
                int(name == "lamp"),
            ]
        )
    for m in models:
        for part in m.parts:
            a = np.empty((len(part.p), 8), "f")
            a[:, :3] = part.p
            a[:, 3:6] = part.n
            a[:, 6] = keys.index(part.mat)
            a[:, 7] = part.tint
            v.append(a)
            f.append(part.f + ix)
            ix += len(a)
    return np.concatenate(v), np.ascontiguousarray(np.concatenate(f), "i"), V(mats, "f")


def draw(geo, shot, light=0, width=1920, aa=2, rays=5, lights=()):
    v, f, m = geo
    eye, target, fov, lamp = shot
    eye = V(eye)
    d = unit(target - eye)
    right = unit(np.cross(d, Z))
    pitch = 2 * np.tan(np.deg2rad(fov * 0.5)) / width
    cfg = V(
        [
            eye,
            d,
            right * pitch,
            np.cross(right, d) * pitch,
            [lamp, 0.00068 if len(lights) else 0.00291, float(len(lights))],
            eye + 0.61 * d + Z * 0.51,
            *lights,
        ],
        "f",
    )
    h = round(width * 9 / 16)
    image = np.empty((h, width, 3), "u1")
    renderer = C.CDLL(str(Path(__file__).with_name("libsun.so").resolve())).render
    p = C.c_void_p
    i = C.c_int
    renderer.argtypes = [p, i, p, i, p, p, i, i, i, i, i, p]
    start = perf_counter()
    code = renderer(
        v.ctypes.data,
        len(v),
        f.ctypes.data,
        len(f),
        m.ctypes.data,
        cfg.ctypes.data,
        light,
        width,
        h,
        aa,
        rays,
        image.ctypes.data,
    )
    if code:
        raise RuntimeError("Rendering failure " + str(code))
    return Image.fromarray(image), perf_counter() - start


def views(s):
    return {"out": (s.view, s.centre, 54, 0), "in": (s.inside, s.target, 82, 2.37)}


def shoot(k, folder, width=1920, aa=2, rays=5):
    s = make(*EXAMPLES[k])
    geo = pack(s, surround(s))
    for name, shot in views(s).items():
        im, t = draw(geo, shot, width=width, aa=aa, rays=rays)
        im.save(folder / (k + "-" + name + ".jpg"), quality=91, optimize=True)
        print(k, name, round(t, 3), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("kinds", nargs="*")
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--aa", type=int, default=2)
    p.add_argument("--rays", type=int, default=5)
    a = p.parse_args()
    a.folder.mkdir(parents=True, exist_ok=True)
    for k in a.kinds or EXAMPLES:
        shoot(k, a.folder, a.width, a.aa, a.rays)
