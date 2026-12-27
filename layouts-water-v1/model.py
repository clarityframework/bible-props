"""Layout preview. Coordinates in metres, +Z up. No external assets at run time."""

from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation
from src.geometry import unit, write
from ctypes import CDLL, c_void_p, c_float, c_int

ROOT = Path(__file__).resolve().parent
kit = np.load(ROOT / "kit/pieces.npz", allow_pickle=False)
people = ("wool", "linen", "brother")


def ptr(a):
    return c_void_p(a.ctypes.data)


def mesh(v, f):
    p = np.asarray(v, "f")
    f = np.asarray(f, "i")
    a, b, c = p[f].transpose(1, 0, 2)
    n = np.zeros_like(p)
    for j in range(3):
        np.add.at(n, f[:, j], unit(np.cross(b - a, c - a)))
    return np.c_[p, unit(n), np.ones_like(p)], f


def rect(size):
    u, v, h = size
    p = []
    f = []
    corners = np.array(
        [[u * (i - 0.5), v * (j - 0.5), h * k] for k in range(2) for j in range(2) for i in range(2)]
    )
    for face in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)):
        a = len(p)
        p.extend(corners[list(face)])
        f.extend([[a, a + 1, a + 2], [a, a + 2, a + 3]])
    return mesh(p, f)


def post(size):
    x, y, z = size
    n = 12
    p = []
    f = []
    for a in np.arange(n) * np.pi * 2 / n:
        p.extend([[x * 0.5 * np.cos(a), y * 0.5 * np.sin(a), h] for h in (0, z)])
    for i in range(n):
        a = 2 * i
        b = 2 * ((i + 1) % n)
        f.extend([[a, b, b + 1], [a, b + 1, a + 1]])
        if i > 0 and i < n - 1:
            f.extend([[0, b, a], [1, a + 1, b + 1]])
    return mesh(p, f)


def net():
    # Cords follow a sagging upper rope down into the water.
    p = []
    f = []

    def point(u, t):
        return [
            (u - 0.5) * (2.09 + 1.2 * t),
            -0.165 - 1.34 * t,
            0.776 - 1.1 * t - 0.16 * np.sin(np.pi * u) * (1 - t),
        ]

    for horizontal, num in [(True, 12), (False, 25)]:
        for k in range(num + 1):
            for j in range(21):
                t = k / num
                u = j / 20
                if not horizontal:
                    t, u = u, t
                a = len(p)
                for shift in [-1, 1]:
                    p.append(
                        point(
                            u if horizontal else u + shift * 0.0035,
                            t + shift * (0.013 if k == 0 else 0.006) if horizontal else t,
                        )
                    )
                if j > 0:
                    f.extend([[a - 2, a - 1, a], [a, a - 1, a + 1]])
    return mesh(p, f)


@lru_cache(maxsize=14)
def sea(mode):
    x = np.linspace(-1, 1, 116)
    x = 18 * x + 87 * x**3 + 155 * x**9
    x, y = np.meshgrid(x, x)
    uv = np.stack([x, y], -1).astype("f")
    a = np.zeros(x.shape, "f")
    lib = CDLL(str(ROOT / "src/sea.so"))
    w = lib.waterline
    w.argtypes = [c_int, c_float, c_float, c_int, c_void_p, c_void_p]
    w.restype = None
    w(
        2 if mode == "storm" else (0 if mode in ("lake", "river") else 1),
        18.6,
        1.75,
        a.size,
        ptr(uv),
        ptr(a),
    )
    z = a.astype(float) * (0.46 if mode != "storm" else 1.55)
    if mode == "storm":
        for y0, h in [(-9, 3.65), (8.8, 5.5), (22, 4.5), (42, 5.8)]:
            t = y - y0 - 0.92 * np.sin(x * 0.25) - x * 0.105
            z += h * np.exp(-0.084 * t * t) * (0.81 + 0.25 * np.cos(x * 0.47))
        z *= np.clip((np.abs(y) - 2) * 0.3, 0, 1)
    else:
        z *= np.clip((np.abs(y) - 1) * 0.8, 0, 1)
    j = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()[:, None]
    k = x.shape[1]
    f = np.vstack([j + [0, 1, k], j + [1, k + 1, k]])
    return mesh(np.stack([x, y, z], -1).reshape(-1, 3), f)


@lru_cache(maxsize=128)
def shape(k, size):
    if k == "box":
        return rect(size)
    if k == "pole":
        return post(size)
    if k == "net":
        return net()
    if k in ("storm", "lake", "river", "sea"):
        return sea(k)
    return kit[k + "_v"], kit[k + "_f"]


def matrix(p):
    return (
        Rotation.from_euler(
            "xyz", [p.get("roll_deg", 0), p.get("pitch_deg", 0), p["yaw_deg"]], degrees=True
        )
        .as_matrix()
        .T
    )


def geometry(p):
    v, f = shape(p["asset"], tuple(p.get("dimensions", ())))
    v = v.copy()
    s = np.asarray(p["scale"])
    r = matrix(p)
    v[:, :3] = (v[:, :3] * s) @ r + p["at_m"]
    v[:, 3:6] = unit((v[:, 3:6] / s) @ r)
    v[:, 6:] *= p["tint_linear"]
    return np.ascontiguousarray(v, "f"), np.ascontiguousarray(f, "i")


def scene(d):
    return [(p, *geometry(p)) for p in d["objects"]]


def export(d, dest):
    data = []
    for p, v, f in scene(d):
        k = p["asset"]
        name = p["id"]
        mat = (
            "skin"
            if k in people
            else "water"
            if p["material"] == 1
            else "foliage"
            if p["material"] == 6
            else "linen"
            if k == "net"
            else "solid"
        )
        data.append((name, mat, v, f))
    write(dest, data, {})


def draw(d, w=640, spp=3):
    lib = CDLL(str(ROOT / "src/light.so"))
    lib.begin(0)
    meshes = scene(d)
    for p, v, f in meshes:
        lib.add(p["material"], len(v), ptr(v), len(f), ptr(f))
    lib.ready()
    c = d["camera"]
    light = d["light"]
    a = np.array(
        [
            c["eye_m"],
            c["look_m"],
            light["toward_sun"],
            [c["lens_mm"], light["key"], light["water_roughness"]],
            light["key_rgb"],
            light["fill_rgb"],
            light["horizon_rgb"],
            [d["water_m"], light["haze_per_m"], light["cloud"]],
            light["zenith_rgb"],
        ],
        "f",
    )
    h = round(w * c["aspect"][1] / c["aspect"][0])
    img = np.empty((h, w, 3), "u1")
    ids = np.full((h, w), -1, "i")
    lib.paint(w, h, spp, ptr(a), 1, ptr(img))
    lib.coverage(w, h, ptr(a), ptr(ids))
    return img, ids
