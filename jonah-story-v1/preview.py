"""Embree preview in linear colour. Return instance IDs as well as RGB for visibility checks."""

import ctypes as C
import io

import numpy as np
from PIL import Image

from parts import ROOT, unit, vector

# Direct, zenith, bounced ambient, exposure, haze, warm point source intensity.
LIGHT = {
    "rain": (
        [0.354, 0.454, 0.593],
        [0.147, 0.243, 0.326],
        [0.103, 0.131, 0.175],
        0.91,
        0.0112,
        0.84,
    ),
    "tempest": (
        [0.611, 0.739, 0.868],
        [0.097, 0.175, 0.248],
        [0.186, 0.227, 0.259],
        0.86,
        0.0044,
        0.068,
    ),
    "day": (
        [1.7, 1.48, 1.20],
        [0.166, 0.357, 0.68],
        [0.284, 0.335, 0.406],
        0.87,
        0.0019,
        0.057,
    ),
    "dawn": (
        [1.947, 1.253, 0.61],
        [0.179, 0.331, 0.546],
        [0.172, 0.244, 0.345],
        0.89,
        0.0038,
        0.12,
    ),
    "indoor": (
        [3.35, 2.417, 1.446],
        [0.245, 0.471, 0.88],
        [0.297, 0.27, 0.247],
        1.15,
        0.0025,
        0.072,
    ),
    "lamps": (
        [0.316, 0.404, 0.818],
        [0.11, 0.165, 0.306],
        [0.193, 0.206, 0.291],
        1.036,
        0.0028,
        0.426,
    ),
    "modern": (
        [1.625, 1.303, 0.965],
        [0.399, 0.607, 0.879],
        [0.496, 0.563, 0.603],
        0.935,
        0.0017,
        0.152,
    ),
}


LIGHT.update(
    hold=(
        [3.921, 3.242, 2.41],
        [0.229, 0.461, 0.652],
        [0.232, 0.203, 0.174],
        1.12,
        0.0003,
        0,
    ),
    deep=(
        [0.246, 1.417, 1.299],
        [0.014, 0.298, 0.421],
        [0.061, 0.247, 0.251],
        0.95,
        0.002,
        0,
    ),
    inner=(
        [0.12, 0.23, 0.28],
        [0.054, 0.24, 0.31],
        [0.072, 0.054, 0.048],
        0.873,
        0.001,
        0.533,
    ),
    heat=(
        [2.986, 2.015, 1.112],
        [0.339, 0.385, 0.446],
        [0.451, 0.334, 0.246],
        0.984,
        0.0035,
        0.144,
    ),
)


def kind(name):
    key = name.rsplit("/", 1)[-1].lower()
    if key == "water":
        return 1
    if key in ["cloak", "tunic", "flax", "skin", "linen"]:
        return 2
    if key in ["freight", "elm", "plank", "cedar"]:
        return 3
    if key in ["gravel", "stone"]:
        return 4
    return {"surface": 5, "plankton": 6, "wet": 7, "grass": 8}.get(key, 0)


def draw(scene, width=512, aa=2, ao=4, light=""):
    direct, sky, fill, gain, haze, warm = LIGHT[light or scene.row["light"]]
    eye = scene.eye
    a = unit(scene.look - eye)
    x = unit(np.cross(a, [0, 0, 1]))
    y = np.cross(x, a)
    focal = float(scene.row["lens"]) / 18
    cam = np.array(
        [
            *eye,
            *x,
            *y,
            *(a * focal),
            *vector(scene.row["sun"]),
            *direct,
            *sky,
            *fill,
            gain,
            haze,
            warm,
            getattr(scene, "seconds", 0),
            {"deep": 1, "inner": 2, "heat": 3, "hold": 4}.get(
                light or scene.row["light"], 0
            ),
        ],
        "f",
    )
    lamps = np.ascontiguousarray(scene.lamps, "f").reshape(-1, 3)
    maps = []
    indices = {}
    mats = []
    geo = []

    def tex(data):
        if not data:
            return -1
        if data not in indices:
            indices[data] = len(maps)
            maps.append(
                np.asarray(
                    Image.open(io.BytesIO(data)).convert("RGB"), dtype="u1", order="C"
                )
            )
        return indices[data]

    for p in scene.parts.values():
        geo.append((p.v.ctypes.data, p.f.ctypes.data, len(p.v), len(p.f), len(mats)))
        for m in p.surfaces:
            mats.append(
                (
                    tex(m.color),
                    tex(m.bump),
                    m.gain,
                    m.rough,
                    m.metal,
                    m.glow,
                    kind(m.label),
                )
            )
    g = np.array(geo, np.dtype("u8,u8,i4,i4,i4", align=True))
    t = np.array(
        [(q.ctypes.data, q.shape[1], q.shape[0]) for q in maps],
        np.dtype("u8,i4,i4", align=True),
    )
    m = np.array(mats, np.dtype("i4,i4,f4,f4,f4,f4,i4", align=True))
    if min(aa, ao, width) < 1 or len(g) >= 65535 or width > 7680:
        raise ValueError("preview settings")
    rgb = np.empty((width * 9 // 16, width, 3), "u1")
    ids = np.empty(rgb.shape[:2], "u2")
    lib = C.CDLL(str(ROOT / "light.so"))
    args = [C.c_void_p(v.ctypes.data) for v in (g, m, t, lamps, cam, rgb, ids)]
    if lib.render(
        len(g), *args[:3], len(lamps), *args[3:5], width, len(rgb), aa, ao, *args[5:]
    ):
        raise RuntimeError("Embree")
    counts = np.bincount(ids.ravel(), minlength=1 + len(g))
    pixels = {k: int(counts[i]) for i, k in enumerate(scene.parts, 1)}
    return Image.fromarray(rgb), pixels
