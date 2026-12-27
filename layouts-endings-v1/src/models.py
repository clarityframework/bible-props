from base import *
from functools import lru_cache
from PIL import Image
from io import BytesIO


def chunk(v, f, c, kind=0, r=0.75, m=0, tex=None, uv=None, n=None):
    z = makeverts(V(v).reshape(-1, 3), V(f).reshape(-1, 3), c, n)
    if uv is not None:
        z[:, 6:8] = uv
    return z, np.ascontiguousarray(f, "i"), (tex, None, r, m, kind)


def cube(s, c, kind=2, tex=None):
    v = []
    f = []
    uv = []
    n = []
    for k in range(3):
        u = (k + 1) % 3
        w = (k + 2) % 3
        for side in [-1, 1]:
            b = len(v)
            for i, j in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                p = np.zeros(3)
                p[u] = i - 0.5
                p[w] = j - 0.5
                p[k] = side * 0.5
                v.append(p * s + [0, 0, s[2] * 0.5])
                uv.append([0.002 + 0.996 * i, 0.998 - 0.996 * j])
                n.append(np.eye(3)[k] * side)
            f.extend((V([[0, 1, 2], [0, 2, 3]])[:, ::side] + b).tolist())
    return (
        [chunk(v, f, c, kind, n=n)]
        if tex is None
        else [
            chunk(v[:-4], f[:-2], c, kind, n=n[:-4]),
            chunk(v[-4:], V(f[-2:]) - 20, [1, 1, 1], kind, tex=tex, uv=uv[-4:], n=n[-4:]),
        ]
    )


def grid(a, b, wrap=False):
    i = np.arange((a - 1) * b).reshape(-1, b)
    j = np.roll(i, -1, axis=1)
    if not wrap:
        i = i[:, :-1]
        j = j[:, :-1]
    return np.stack([i, j, j + b, i, j + b, i + b], axis=2).reshape(-1, 3)


def column():
    # A shallow base, tapered shaft and two rings.
    z, r = V(
        [
            [0, 0.50],
            [0.062, 0.499],
            [0.087, 0.435],
            [0.092, 0.405],
            [0.125, 0.396],
            [0.136, 0.34],
            [0.83, 0.3],
            [0.86, 0.336],
            [0.873, 0.335],
            [0.881, 0.311],
            [0.935, 0.405],
            [0.95, 0.495],
            [1, 0.495],
        ]
    ).T
    u, t = np.meshgrid(np.arange(18) * pi / 9, z)
    xyz = np.stack([cos(u) * r[:, None], sin(u) * r[:, None], t], 2)
    f = grid(*u.shape, True)
    j = np.arange(1, 17)
    cap = np.c_[j * 0, j, j + 1]
    return [chunk(xyz, np.vstack([f, cap[:, ::-1], cap + 18 * (len(z) - 1)]), [0.43, 0.333, 0.202], 3)]


def cypress():
    out = []
    z = np.array([0, 0.36, 0.78, 1.0, 1.12, 1.56, 2.6, 4.2])
    t, h = np.meshgrid(np.arange(8) * pi / 4, z)
    r = 0.125 - 0.019 * h
    out.append(chunk(np.stack([r * cos(t), r * sin(t), h], 2), grid(*t.shape, True), [0.065, 0.035, 0.018], 2))
    rng = np.random.default_rng(1506)
    for t in range(12):
        q = t * 2.4
        a, h = np.meshgrid(np.arange(12) * pi / 6, np.linspace(0, pi, 11))
        R = sin(h) ** 0.87 * (0.36 - 0.012 * t) * rng.uniform(0.86, 1.15, size=a.shape)
        x = R * cos(a) + (0.22 - 0.015 * t) * cos(q)
        y = R * sin(a) + (0.22 - 0.015 * t) * sin(q)
        height = (
            1.72
            + t * 0.256
            + cos(h) * (0.87 + sin(q) * 0.20)
            + sin(h) * 0.10 * rng.uniform(-1, 1, size=a.shape)
        )
        out.append(
            chunk(
                np.stack([x, y, height], 2),
                grid(*a.shape, True),
                V([0.038, 0.055, 0.021]) * (0.66 + 0.064 * t),
                14,
            )
        )
    allv = []
    allf = []
    k = 0
    for v, f, m in out[1:]:
        allv.append(v)
        allf.append(f + k)
        k += len(v)
    return [out[0], (np.vstack(allv), np.vstack(allf), out[-1][2])]


def codex():
    out = []
    for lo, h, w, d, c, kind in [
        (0, 0.009, 0.227, 0.296, [0.096, 0.028, 0.01], 11),
        (0.009, 0.044, 0.216, 0.282, [0.57, 0.361, 0.152], 4),
        (0.053, 0.009, 0.227, 0.296, [0.163, 0.039, 0.013], 11),
    ]:
        v, f, m = cube([w, d, h], c, kind)[0]
        v[:, 2] += lo
        out.append((v, f, m))
    return out


@lru_cache(None)
def texture(k):
    name, i = k.split("@")
    raw = np.load(ROOT / "data" / (name + ".npz"))["i" + i]
    return np.asarray(Image.open(BytesIO(raw.tobytes())).convert("RGB")).copy()


@lru_cache(None)
def model(key):
    if key == "column":
        return column()
    if key == "tree":
        return cypress()
    if key == "book":
        return codex()
    surfaces = dict(
        slab=([0.26, 0.175, 0.096], 6),
        soil=([0.192, 0.112, 0.052], 7),
        road=([0.39, 0.258, 0.134], 7),
        lintel=([0.397, 0.305, 0.187], 3),
        wall=([0.375, 0.281, 0.171], 8),
        shadow=([0.024, 0.014, 0.01], 8),
        door=([0.123, 0.063, 0.025], 9),
        wood=([0.154, 0.070, 0.027], 2),
        mat=([0.183, 0.055, 0.025], 5),
        water=([0.038, 0.103, 0.131], 10),
        light_house=([0.45, 0.33, 0.209], 20),
        house=([0.34, 0.268, 0.181], 21),
        roof=([0.292, 0.175, 0.081], 3),
    )
    if key in surfaces:
        c, m = surfaces[key]
        return cube((1, 1, 1), c, m)
    z = dict(np.load(ROOT / "data" / (key + ".npz")))

    def file(n):
        return None if n < 0 else key + "@" + str(n)

    return [
        (z[f"v{j}"], z[f"f{j}"], (file(t), file(n), r, m, k))
        for j, (t, n, r, m, k) in enumerate(json.loads(str(z["info"])))
    ]


@lru_cache(None)
def scale_info(key):
    v = np.concatenate([v[:, :3] for v, *_ in model(key)])
    low, hi = v.min(0).astype("d"), v.max(0).astype("d")
    core = (low + hi) * 0.5
    core[2] = low[2]
    return core, hi - low


def expand(o):
    key = o["asset"]
    off, extent = scale_info(key)
    scale = V(o["size_m"]) / extent
    rot = yaw(o["yaw_deg"])
    for v, f, mat in model(key):
        v = v.copy()
        v[:, :3] = (v[:, :3] - off) * scale @ rot + o["base_m"]
        v[:, 3:6] = unit((v[:, 3:6] / scale) @ rot)
        v[:, 11:14] = v[:, 11:14] @ rot
        v[:, 8:11] *= o.get("tint", [1, 1, 1])
        yield v, f, mat
