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


def dressed(k):
    # The reduced stand-ins omit the skin right under the sleeve.
    # Continue the woven cuff from the measured palm into the original sleeve.
    v, f = kit[k + "_v"], kit[k + "_f"]
    for sign in [-1, 1]:
        c, t = post((0.052, 0.043, 0.086))
        h = c[:, 2] / 0.086
        c[:, 0] += 0.138 - 0.036 * h
        c[:, 1] += sign * ((0.271 if k == "wool" else 0.312) - 0.008 * h)
        c[:, 2] += 0.816
        c[:, 6:] = [0.156, 0.112, 0.084] if k == "wool" else [0.49, 0.387, 0.261]
        f = np.vstack((f, t + len(v)))
        v = np.vstack((v, c))
    return v, f


def grass():
    # Grow connected blades from the measured crown. Short upper tufts alone
    # become detached if magnified at the near plane.
    v = kit["dry_v"]
    root = v[v[:, 2] < -0.022]
    rng = np.random.default_rng(96)
    p = []
    f = []
    c = []
    for _ in range(236):
        a = rng.choice(root)
        x, y = a[:2]
        h = 0.098 + 0.142 * rng.random()
        tip = [x * 1.35 + 0.11, y * 1.28, h]
        w = rng.uniform(0.003, 0.008)
        m = len(p)
        p.extend(
            [
                [x - w, y - w, -0.002],
                [x + w, y + w, -0.002],
                [x * 1.14 + 0.02 - w, y * 1.07, h * 0.72],
                [x * 1.14 + 0.02 + w, y * 1.07, h * 0.72],
                tip,
            ]
        )
        c.extend([a[6:]] * 5)
        f.extend([(m, m + 1, m + 2), (m + 1, m + 3, m + 2), (m + 2, m + 3, m + 4)])
    points, idx = mesh(p, f)
    points[:, 6:] = c
    return points, idx


def hill():
    x, y = np.meshgrid(np.linspace(-1, 1, 35), np.linspace(-1, 1, 31))
    h = (1 - x * x) * (1 - y * y)
    z = h * (
        0.88
        + 0.127 * np.cos(x * 7 + 2 * y)
        + 0.078 * np.sin(y * 12 + x * 21)
        + 0.03 * np.sin(x * 42 - y * 18)
    )
    p = np.stack([x * 0.5, y * 0.5, z], -1).reshape(-1, 3)
    a = np.arange(x.size).reshape(x.shape)[:-1, :-1].reshape(-1, 1)
    grid = np.arange(x.size).reshape(x.shape)
    rim = np.r_[grid[0, :-1], grid[:-1, -1], grid[-1, :0:-1], grid[:0:-1, 0]]
    base = np.c_[np.roll(rim, -1), rim, np.full_like(rim, len(p))]
    pts, idx = mesh(np.vstack((p, [0, 0, -0.057])), np.vstack([a + [0, 1, 36], a + [0, 36, 35], base]))
    pts[:, 6:] = [0.106, 0.102, 0.078]
    return pts, idx


def cloth():
    cols, rows = 57, 23
    p = []
    faces = []
    for j in range(rows):
        v = j / (rows - 1)
        for k in range(cols):
            u = k / (cols - 1)
            p.append(
                [
                    3.37 * u + 0.15 * v * u * np.cos(8.8 * u),
                    0.31 * np.sin(9.2 * u) * u + 0.2 * v * u,
                    -1.19 * v + 0.62 * u - 0.21 * u * v + 0.14 * u * np.sin(15 * u + 3 * v),
                ]
            )
            a = j * cols + k
            if k * j:
                faces.extend([(a - cols - 1, a - cols, a), (a - cols - 1, a, a - 1)])
    points, idx = mesh(p, faces)
    points[:, 6:] = [0.735, 0.476, 0.251]
    points[np.tile((np.arange(cols) % 53 == 2) | (np.arange(cols) % 55 == 0), rows), 6:] = [
        0.241,
        0.063,
        0.044,
    ]
    return points, idx


def grapes():
    # A low-trained vine. Leaves share the centres of short lateral shoots.
    v = []
    f = []
    tints = []

    def emit(p, tris, tint):
        start = len(v)
        v.extend(p)
        f.extend([[a + start, b + start, c + start] for a, b, c in tris])
        tints.extend([tint] * len(p))

    def shoot(a, b, r):
        a = np.array(a)
        b = np.array(b)
        w = unit(b - a)
        u = unit(np.cross(w, [0, 1, 0.12]))
        q = np.cross(w, u)
        corners = [r * (u * np.cos(phi) + q * np.sin(phi)) for phi in np.arange(5) * np.pi * 2 / 5]
        p = [z + c for z in (a, b) for c in corners]
        tri = []
        for k in range(5):
            m = (k + 1) % 5
            tri.extend([(k, m, m + 5), (k, m + 5, k + 5)])
        emit(p, tri, [0.137, 0.051, 0.014])

    shoot([0, 0, -0.1], [0.12, 0, 0.89], 0.053)
    rng = np.random.default_rng(235)
    for side in [-1, 1]:
        p = np.array([0.12, 0, 0.83])
        for k in range(9):
            end = np.array(
                [side * (k + 1) * 0.112, 0.059 * np.cos(4 * k), 0.94 + 0.122 * np.sin(k * 0.54)]
            )
            shoot(p, end, 0.018)
            for j in range(4):
                a = j * 1.57 + 0.6 * np.sin(k)
                tip = end + np.array(
                    [0.057 * np.sin(k + 2 * j), 0.219 * np.cos(a), 0.21 * np.sin(a) + 0.09]
                )
                shoot(end, tip, 0.009)
                u = np.array([0.174, 0.031 * np.sin(k), 0.071 * np.sin(j + k)])
                b = np.array([0.007, 0.16 * np.cos(a), 0.155 * np.sin(a)])
                color = rng.choice(
                    [
                        [0.21, 0.036, 0.008],
                        [0.463, 0.146, 0.011],
                        [0.673, 0.28, 0.017],
                        [0.19, 0.15, 0.028],
                    ]
                )
                leaf = [tip] + [
                    tip + (u * np.cos(t) + b * np.sin(t)) * rng.uniform(0.84, 1.18) - [0, 0, 0.034]
                    for t in np.arange(7) * 2 * np.pi / 7
                ]
                emit(leaf, [(0, t + 1, (t + 1) % 7 + 1) for t in range(7)], color)
            if k in (2, 5, 8):
                emit(
                    [
                        end + [0.089 * np.cos(a), 0.071 * np.sin(a), -0.117]
                        for a in np.arange(6) * np.pi / 3
                    ]
                    + [end, end - [0, 0, 0.285]],
                    [t for m in range(6) for t in [(m, (m + 1) % 6, 6), (7, (m + 1) % 6, m)]],
                    [0.095, 0.025, 0.062],
                )
            p = end
    points, tri = mesh(v, f)
    points[:, 6:] = tints
    return points, tri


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
    if k in ("wool", "linen"):
        return dressed(k)
    if k == "dry":
        return grass()
    if k == "hill":
        return hill()
    if k == "cloth":
        return cloth()
    if k == "vine":
        return grapes()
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
            if k == "cloth"
            else "solid"
        )
        data.append((name, mat, v, f))
    write(dest, data, {})


def draw(d, w=640, spp=3):
    lib = CDLL(str(ROOT / "src/light.so"))
    lib.begin(int(d["code"][:2]))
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
            [light["rain"], light["wet"], light["eclipse_radius_deg"]],
            [light["wind_deg"], light["cloud_scale_m"], light["seed"]],
        ],
        "f",
    )
    h = round(w * c["aspect"][1] / c["aspect"][0])
    img = np.empty((h, w, 3), "u1")
    ids = np.full((h, w), -1, "i")
    lib.paint(w, h, spp, ptr(a), 1, ptr(img))
    lib.coverage(w, h, ptr(a), ptr(ids))
    return img, ids
