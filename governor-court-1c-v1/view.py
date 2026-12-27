"""CPU lighting for generated architecture. Requires OpenMP and Embree 4."""

import argparse
import ctypes as C
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image


from mesh import V, Z, rz, unit
from stone import SURF, WOOD, Site


def solar(light):
    # Clock labels refer to reference shots. Use prescribed elevation and a common declination.
    from math import radians, sin, cos, acos

    lat, decl = radians(31.8), radians(5.8)
    h = radians([13, 64, 16][light])
    a = acos(np.clip((sin(decl) - sin(lat) * sin(h)) / (cos(lat) * cos(h)), -1.0, 1.0))
    a = (a if light < 2 else -a) - radians(54)
    return [sin(a) * cos(h), cos(a) * cos(h), sin(h)]


def pack(*models, opening=1.0):
    v = []
    f = []
    ix = 0
    keys = list(SURF)
    mats = []
    for name, (c, r, _) in SURF.items():
        mode = (
            6
            if name == "water"
            else 1
            if name in WOOD
            else 2
            if name
            in ("soil", "silt", "mud", "iron", "forge", "clay", "grass", "olive", "leaf", "handle")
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
            if part.node in getattr(m, "hinges", {}):
                center = m.hinges[part.node]
                r = rz(m.angles[part.node] * opening)
                a[:, :3] = center + (part.p - center) @ r.T
                a[:, 3:6] = part.n @ r.T
            a[:, 6] = keys.index(part.mat)
            a[:, 7] = part.tint
            v.append(a)
            f.append(part.f + ix)
            ix += len(a)
    return np.concatenate(v), np.ascontiguousarray(np.concatenate(f), "i"), V(mats, "f")


def draw(geo, shot, light=0, width=1920, aa=2, rays=5, lights=()):
    v, f, m = geo
    eye, target, fov = shot
    lamp = 0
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
            solar(light),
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
