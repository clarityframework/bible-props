"""CPU lighting for generated architecture. Requires OpenMP and Embree 4."""

import argparse
import ctypes as C
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

from mesh import V, Z, rz, unit
from stone import METAL, SURF, WOOD, Site, TEXTURES


def pack(*models):
    v = []
    f = []
    ix = 0
    keys = list(SURF)
    mats = []
    pixels = [np.ones((1, 3), "u1")]
    used = 1
    for name, (c, r, _) in SURF.items():
        mode = 1 if name in WOOD else 2 if name == "soil" else 3 if r < 0.42 else 0
        offset, w, h = 0, 0, 0
        if name in TEXTURES:
            img = TEXTURES[name]
            h, w = img.shape[:2]
            offset = used
            used += w * h
            pixels.append(img.reshape(-1, 3))
        mats.append(
            [
                *(V(tuple(bytes.fromhex(c))) / 255.0) ** 2,
                r,
                METAL.get(name, 0),
                mode,
                int(name == "lamp"),
                offset,
                w,
                h,
            ]
        )
    for m in models:
        for part in m.parts:
            a = np.empty((len(part.p), 10), "f")
            a[:, 8:] = getattr(part, "uv", 0)
            a[:, :3] = part.p
            a[:, 3:6] = part.n
            a[:, 6] = keys.index(part.mat)
            a[:, 7] = part.tint
            v.append(a)
            f.append(part.f + ix)
            ix += len(a)
    return (
        np.concatenate(v),
        np.ascontiguousarray(np.concatenate(f), "i"),
        V(mats, "f"),
        np.ascontiguousarray(np.concatenate(pixels), "u1"),
    )


def draw(geo, shot, light=0, width=1920, aa=2, rays=5, lights=()):
    v, f, m, tex = geo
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
    renderer.argtypes = [p, i, p, i, p, p, p, i, i, i, i, i, p]
    start = perf_counter()
    code = renderer(
        v.ctypes.data,
        len(v),
        f.ctypes.data,
        len(f),
        m.ctypes.data,
        tex.ctypes.data,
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


def probes(geo, queries):
    """Array of (origin, direction) pairs in metres. Returns first hits."""
    v, f = geo[:2]
    arr = np.ascontiguousarray(queries, "f").reshape(-1, 2, 3)
    depth = np.empty(len(arr), "f")
    index = np.empty(len(arr), "i")
    entry = C.CDLL(str(Path(__file__).with_name("libsun.so").resolve())).probes
    p = C.c_void_p
    i = C.c_int
    entry.argtypes = [p, i, p, i, p, i, p, p]
    rc = entry(
        v.ctypes.data,
        len(v),
        f.ctypes.data,
        len(f),
        arr.ctypes.data,
        len(arr),
        depth.ctypes.data,
        index.ctypes.data,
    )
    if rc != 0:
        raise RuntimeError("depth failure " + str(rc))
    return depth, index
