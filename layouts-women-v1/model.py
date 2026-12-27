"""Layout preview. Coordinates in metres, +Z up. No external assets at run time."""

from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation
from src.geometry import unit, write
from ctypes import CDLL, c_void_p, c_float, c_int

ROOT = Path(__file__).resolve().parent
kit = np.load(ROOT / "kit/pieces.npz", allow_pickle=False)
people = ("veil", "glean", "traveler", "bearer", "wait", "young", "royal", "linen", "sage", "kneel")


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


def lathe(profile, n=32, ellipse=1):
    v = []
    f = []
    c = []
    for j, (r, z, color) in enumerate(profile):
        for k in range(n):
            a = k * 2 * np.pi / n
            v.append([r * np.cos(a) * ellipse, r * np.sin(a), z])
            c.append(color)
            if j:
                u = j * n + k
                b = j * n + (k + 1) % n
                f.extend([(u - n, b - n, u), (u, b - n, b)])
    for j in range(1, n - 1):
        p = (len(profile) - 1) * n
        f.extend([(0, j + 1, j), (p, p + j, p + j + 1)])
    pts, f = mesh(v, f)
    pts[:, 6:] = c
    return pts, f


def swaddling():
    # One continuous, closed surface around the wrapped body and the hood.
    ring = 48
    rows = 83
    v = []
    f = []
    c = []
    for m, x in enumerate(np.linspace(-0.243, 0.234, rows)):
        head = np.exp(-(((x + 0.164) / 0.076) ** 2))
        r = np.interp(
            x,
            [-0.243, -0.233, -0.21, -0.166, -0.119, -0.096, -0.081, -0.04, 0.075, 0.177, 0.214, 0.234],
            [0.009, 0.046, 0.073, 0.086, 0.077, 0.066, 0.081, 0.106, 0.101, 0.083, 0.059, 0.013],
        )
        for j in range(ring):
            t = j * 2 * np.pi / ring
            y = r * np.sin(t)
            v1 = r * np.cos(t)
            fold = x + 0.47 * y + 0.022 * np.cos(x * 24)
            cloth = np.exp(-(((np.mod(fold, 0.097) - 0.015) / 0.014) ** 2))
            face = ((x + 0.161) / 0.059) ** 2 + (y / 0.053) ** 2
            dy = 1 + 0.065 * cloth if x > -0.087 else 1
            z = 0.114 + v1 * dy + 0.058 * head
            color = [0.661, 0.544, 0.377]
            if x > -0.08:
                color = [0.467, 0.132, 0.051] if 0.021 < fold % 0.097 < 0.032 else [0.776, 0.652, 0.437]
            if face < 1 and v1 > 0:
                z += 0.011 * np.exp(-(((x + 0.158) / 0.013) ** 2) - (y / 0.009) ** 2)
                color = [0.53, 0.257, 0.124]
                if abs(x + 0.169) < 0.0038 and 0.009 < abs(y) < 0.027:
                    color = [0.118, 0.049, 0.023]
                if abs(x + 0.138) < 0.004 and abs(y) < 0.012:
                    color = [0.33, 0.077, 0.048]
            elif x < -0.081:
                color = [0.632, 0.518, 0.374] if face > 1.29 else [0.155, 0.061, 0.025]
            v.append([x, dy * y, z])
            c.append(color)
            if m:
                a = m * ring + j
                b = m * ring + (j + 1) % ring
                f.extend([(a - ring, a, b), (a - ring, b, b - ring)])
    for j in range(1, ring - 1):
        q = (rows - 1) * ring
        f.extend([(0, j, j + 1), (q, q + j + 1, q + j)])
    v = np.array(v)
    v[:, 2] -= v[:, 2].min()
    pts, idx = mesh(v, f)
    pts[:, 6:] = c
    return pts, idx


def vessel(k):
    white = [0.736, 0.535, 0.278]
    dark = [0.19, 0.045, 0.019]
    ochre = [0.484, 0.231, 0.067]
    if k == "oil":
        return lathe(
            [
                (0.032, 0, dark),
                (0.038, 0.007, ochre),
                (0.048, 0.027, white),
                (0.056, 0.047, dark),
                (0.059, 0.053, ochre),
                (0.059, 0.109, ochre),
                (0.051, 0.125, white),
                (0.022, 0.15, ochre),
                (0.021, 0.182, dark),
                (0.031, 0.184, ochre),
                (0.031, 0.193, ochre),
                (0.015, 0.194, dark),
                (0.014, 0.214, dark),
            ]
        )
    if k == "letter":
        return lathe(
            [
                (0.043, 0, white),
                (0.043, 0.129, white),
                (0.045, 0.132, dark),
                (0.045, 0.154, dark),
                (0.043, 0.152, white),
                (0.043, 0.308, white),
                (0.042, 0.313, ochre),
                (0.035, 0.311, white),
                (0.031, 0.301, dark),
            ]
        )
    if k == "creel":
        return lathe(
            [
                (0.127, 0, dark),
                (0.162, 0.025, ochre),
                (0.199, 0.22, ochre),
                (0.208, 0.223, white),
                (0.206, 0.244, ochre),
                (0.183, 0.244, dark),
                (0.121, 0.054, ochre),
            ],
            42,
            2.08,
        )
    if k == "wrap":
        return swaddling()
    if k == "bale":
        return lathe(
            [
                (0.174, 0, ochre),
                (0.172, 0.14, white),
                (0.18, 0.154, dark),
                (0.18, 0.18, dark),
                (0.172, 0.2, white),
                (0.182, 0.582, white),
                (0.188, 0.593, dark),
                (0.188, 0.62, dark),
                (0.174, 0.638, white),
                (0.169, 0.81, white),
            ],
            16,
        )
    raise KeyError(k)


def hanging():
    p = []
    f = []
    colors = []
    for j in range(41):
        h = j / 40
        for m in range(71):
            t = m / 70
            a = len(p)
            p.append(
                [
                    1.08 * t,
                    0.068 * np.sin(31 * t + 0.68 * h) + 0.044 * np.cos(23 * t + 0.5 * h),
                    -1.776 * h - 0.056 * np.sin(11 * t) * h**6,
                ]
            )
            colors.append([0.67, 0.42, 0.16] if m in (2, 68) or j in (36, 38) else [0.184, 0.018, 0.218])
            if j * m:
                f.extend([(a - 72, a - 71, a), (a - 72, a, a - 1)])
    v, f = mesh(p, f)
    v[:, 6:] = colors
    return v, f


def grain(bundle):
    rng = np.random.default_rng(435)
    p = []
    f = []
    colors = []
    for _ in range(53 if bundle else 91):
        x, y = rng.uniform(-1, 1, 2) * ([0.078, 0.049] if bundle else [0.562, 0.36])
        h = rng.uniform(0.51, 0.79) * (0.47 if bundle else 1)
        u = 0.12 * rng.random() + (0.175 if bundle else 0.0)
        shade = rng.uniform(0.68, 1.3)
        for j, (rise, r) in enumerate(
            [
                (-0.012, 0.0035),
                (0.53, 0.004),
                (1, 0.004),
                (1.036, 0.016),
                (1.125, 0.012),
                (1.184, 0.0008),
            ]
        ):
            for k in range(3):
                q = len(p)
                phi = k * 2 * np.pi / 3
                p.append([x + u * rise**2 + r * np.cos(phi), y + r * np.sin(phi), rise * h])
                colors.append(np.array([0.384, 0.254, 0.04] if j < 3 else [0.731, 0.444, 0.113]) * shade)
                if j:
                    b = q - 2 if k == 2 else q + 1
                    f.extend([(q - 3, b - 3, b), (b, q, q - 3)])
    v, f = mesh(p, f)
    v[:, 6:] = colors
    return v, f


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
    if k == "young":
        # Ease the near sleeve inwards so the palms meet before the two cuffs.
        v = kit["young_v"].copy()
        v[:, 1] += (
            0.027 * np.exp(-(((v[:, 2] - 0.901) / 0.062) ** 2)) * np.clip((-v[:, 1] - 0.32) * 12, 0, 1)
        )
        return v, kit["young_f"]
    if k == "linen":
        return dressed(k)
    if k == "dry":
        return grass()
    if k == "hill":
        return hill()
    if k == "hanging":
        return hanging()
    if k in ("oil", "letter", "creel", "wrap", "bale"):
        return vessel(k)
    if k in ("wheat", "sheaf"):
        return grain(k == "sheaf")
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
            if k in ("hanging", "wrap")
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
            light.get("lamp_m", [0, 0, 0]),
            [light.get("lamp_W", 0), light.get("beam_width_m", 0), light.get("roof_m", 0)],
            light.get("beam_base_m", [0, 0, 0]),
        ],
        "f",
    )
    h = round(w * c["aspect"][1] / c["aspect"][0])
    img = np.empty((h, w, 3), "u1")
    ids = np.full((h, w), -1, "i")
    lib.paint(w, h, spp, ptr(a), 1, ptr(img))
    lib.coverage(w, h, ptr(a), ptr(ids))
    return img, ids
