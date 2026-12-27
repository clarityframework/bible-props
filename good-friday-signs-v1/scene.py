"""Ray tracing for articulated surfaces, in metres with Z up."""

import ctypes as C
from functools import lru_cache
from pathlib import Path

import numpy as np

from mesh import V, Z, faces, unit
from stone import SURF, WOOD, Site

PAINT = {
    "flame": ("fff0af", 0.6, 11),
    "velvet": ("702d40", 0.89, 10),
    "thread": ("e6ad7d", 0.788, 3),
    "wine": ("8d3142", 0.852, 3),
    "woven": ("d3bf98", 0.82, 3),
    "ashcloth": ("787a71", 0.87, 3),
    "umber": ("6d3e23", 0.83, 1),
    "bronze": ("a27842", 0.29, 5),
    "wax": ("ffe4a5", 0.38, 7),
    "shade": ("34221c", 0.94, 1),
    "pitch": ("17151c", 0.96, 2),
    "copper": ("ac5e34", 0.28, 5),
    "water": ("356a78", 0.094, 6),
    "jar": ("bd693e", 0.738, 7),
    "rim": ("58332a", 0.77, 7),
    "skin": ("aa6f49", 0.75, 7),
    "hair": ("241610", 0.95, 2),
    "flax": ("b68c5b", 0.93, 8),
    "pearl": ("e6d2ae", 0.879, 0),
    "buff": ("c7a982", 0.9, 0),
    "crack": ("47372b", 0.934, 0),
    "lightrock": ("d0b283", 0.81, 0),
}
for k, (c, r, _) in SURF.items():
    PAINT.setdefault(
        k,
        (
            c,
            r,
            1
            if k in WOOD
            else 5
            if k in ["gold", "iron"]
            else 3
            if k in ["red", "indigo", "cloth"]
            else 0,
        ),
    )
MATERIALS = V(
    [
        [
            *(V(list(bytes.fromhex(c))) / 255) ** 2,
            r,
            0,
            m,
            int(key in ("lamp", "flame")),
        ]
        for key, (c, r, m) in PAINT.items()
    ],
    "f",
)
INDEX = {k: i for i, k in enumerate(PAINT)}


def xyz(*cols):
    return np.stack(np.broadcast_arrays(*cols), axis=-1)


class Set(Site):
    def __init__(self, seed=87):
        super().__init__("set", seed, 0.73, 0.2, 0)

    def grid(self, p, mat, local=None):
        n = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
        self.add(p, faces(*p.shape[:2]), mat, n)
        if local is not None:
            self.parts[-1].local = local.reshape(-1, 3)

    def pack(self):
        f = []
        v = []
        s = 0
        for part in self.parts:
            a = np.empty((len(part.p), 11), "f")
            a[:, :3] = part.p
            a[:, 3:6] = part.n
            a[:, 6] = INDEX[part.mat]
            a[:, 7] = part.tint
            a[:, 8:] = getattr(part, "local", part.p)
            v.append(a)
            f.append(part.f + s)
            s += len(a)
        return np.concatenate(v), np.concatenate(f).astype("i")


def group(*packed):
    v = []
    f = []
    s = 0
    for a, b in packed:
        v.append(a)
        f.append(b + s)
        s += len(a)
    return np.concatenate(v), np.concatenate(f)


@lru_cache(1)
def native():
    dll = C.CDLL(str(Path(__file__).with_name("libsun.so").resolve()))
    p = C.c_void_p
    i = C.c_int
    dll.render.argtypes = [p, i, p, i, p, p, i, i, i, i, i, p]
    dll.render.restype = i
    dll.develop.argtypes = [p, p, p, i, C.c_float]
    dll.develop.restype = None
    return dll


KEYS = {
    0: [-0.764, -0.618, 0.41],
    1: [-0.738, -0.595, 1.03],
    2: [-0.936, -0.19, 0.252],
    3: [0.4, -0.6, 0.3],
    4: [-0.91, -0.712, 0.615],
    6: [-0.93, -0.637, 0.375],
    7: [-0.722, -0.78, 0.463],
    8: [-0.622, -0.44, 0.73],
    9: [-0.622, -0.44, 0.73],
}


def camera(shot, w):
    eye, look, lens = shot
    fw = unit(V(look) - eye)
    rt = unit(np.cross(fw, Z))
    return [eye, fw, rt * 36 / lens / w, np.cross(rt, fw) * 36 / lens / w]


def render(geo, shot, hour, lights=(), cloud=(), width=768, aa=1, ns=3):
    if width % 16 or not 1 <= aa <= 4 or ns < 1:
        raise ValueError("settings")
    v, f = geo
    if not (
        v.dtype == "f"
        and v.shape[1] == 11
        and v.flags.c_contiguous
        and f.dtype == "i"
        and f.shape[1] == 3
        and f.flags.c_contiguous
        and f.min() >= 0
        and f.max() < len(v)
    ):
        raise ValueError("geometry")
    if len(cloud) % 2:
        raise ValueError("plume")
    cfg = V(
        [
            *camera(shot, width),
            [len(cloud) // 2, 0, len(lights)],
            unit(KEYS[hour]),
            *lights,
            *cloud,
        ],
        "f",
    )
    out = np.empty((width * 9 // 16, width, 3), "f" if hour in (8, 9) else "u1")
    ret = native().render(
        v.ctypes.data,
        len(v),
        f.ctypes.data,
        len(f),
        MATERIALS.ctypes.data,
        cfg.ctypes.data,
        hour,
        width,
        width * 9 // 16,
        aa,
        ns,
        out.ctypes.data,
    )
    if ret:
        raise RuntimeError(ret)
    return out


def expose(planes, power):
    day, lamp = planes
    if (
        day.dtype != "f"
        or lamp.dtype != "f"
        or day.shape != lamp.shape
        or not day.flags.c_contiguous
        or not lamp.flags.c_contiguous
    ):
        raise ValueError("light layers")
    out = np.empty_like(day, "u1")
    native().develop(
        day.ctypes.data, lamp.ctypes.data, out.ctypes.data, out.size // 3, power
    )
    return out
