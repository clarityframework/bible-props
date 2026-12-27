"""CPU lighting for generated architecture. Requires OpenMP and Embree 4."""

import argparse
import ctypes as C
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image


from mesh import V, Z, rz, unit
from stone import SURF, WOOD, Site


def pack(*models):
    v = []
    f = []
    ix = 0
    keys = list(SURF)
    mats = []
    for name, (c, r, _) in SURF.items():
        mode = (
            7 + int(name[-1])
            if name in ("leaf0", "leaf1", "leaf2", "leaf3")
            else 6
            if name == "river"
            else 5
            if name == "grass"
            else 4
            if name.startswith("glass_")
            else 1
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
            a = np.zeros((len(part.p), 10), "f")
            a[:, :3] = part.p
            a[:, 3:6] = part.n
            a[:, 6] = keys.index(part.mat)
            a[:, 7] = part.tint
            if hasattr(part, "uv"):
                a[:, 8:] = part.uv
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
            [lamp, 0.00197 if len(lights) else 0.00476, float(len(lights))],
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
    renderer.argtypes = [p, i, p, i, p, p, i, i, i, i, i, p, p]
    from quill import page, W, H

    ink = np.zeros((4, H, W, 3), "u1")
    for number in set(v[:, 6].astype(int)):
        mode = int(m[number, 5])
        if mode >= 7:
            ink[mode - 7] = page(*divmod(mode - 7, 2))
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
        ink.ctypes.data,
    )
    if code:
        raise RuntimeError("Rendering failure " + str(code))
    return Image.fromarray(image), perf_counter() - start
