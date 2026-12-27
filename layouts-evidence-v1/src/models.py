from base import *
from functools import lru_cache
from PIL import Image
from io import BytesIO
from ink import sheet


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


def rock(rx, ry, h, c, s=1):
    a, t = np.meshgrid(np.arange(32) * pi / 16, np.linspace(-pi / 2, pi / 2, 16))
    r = np.cos(t) * (1 + 0.063 * np.cos(3 * a + s) * np.cos(4 * t) + 0.03 * np.sin(8 * a - s))
    v = np.stack([rx * r * cos(a), ry * r * sin(a), h * (0.5 + 0.5 * sin(t))], 2)
    v[..., 2] = np.maximum(v[..., 2], h * 0.11) - h * 0.11
    return [chunk(v, grid(*a.shape, True), c, 3)]


def pottery():
    a, t = np.meshgrid(np.arange(192) * pi / 96, np.linspace(0, 1, 60))
    r = 0.150 + t * (0.117 + 0.029 * sin(6 * a) + 0.015 * sin(13 * a))
    h = np.maximum(
        0.0001,
        0.149
        * (1 - t) ** 1.23
        * (1 + 0.15 * cos(3 * a) + 0.031 * sin(23 * a + 15 * t) + 0.044 * sin(13 * a + 41 * t))
        + 0.022 * sin(t * pi),
    )
    h[-1] = 0
    return [chunk(np.stack([r * cos(a), r * sin(a), h], 2), grid(*h.shape, True), [0.295, 0.156, 0.079], 3)]


def roll():
    a, y = np.meshgrid(
        np.arange(48) * pi / 24,
        [-0.133, -0.132, -0.129, -0.081, -0.008, -0.007, 0.007, 0.008, 0.088, 0.129, 0.132, 0.133],
    )
    r = np.array([0.009, 0.031, 0.032, 0.032, 0.032, 0.033, 0.033, 0.032, 0.032, 0.032, 0.031, 0.009])[:, None]
    v = np.stack([r * cos(a), y, 0.033 + r * sin(a)], 2)
    c = np.broadcast_to([0.65, 0.43, 0.21], v.shape).copy()
    c[5:7] = [0.18, 0.042, 0.012]
    c[[0, -1]] = [0.06, 0.018, 0.006]
    for k in [1, -2]:
        c[k] *= 1 - 0.22 * sin(9 * a[k, :, None])
    f = grid(*a.shape, True)
    q = chunk(v, f, c.reshape(-1, 3), 4)
    out = [q]
    for sign in [-1, 1]:
        t, u = np.meshgrid(np.arange(48) * pi / 24, np.linspace(0, 0.031, 24))
        y = sign * (0.132 - 0.0027 * (1 - u / 0.031))
        p = np.stack([u * cos(t), y, 0.033 + u * sin(t)], 2)
        col = V([0.82, 0.61, 0.33]) * (0.63 + 0.28 * cos(u * 2140 - t) + 0.086 * np.sin(9 * t))[:, :, None]
        out.append(chunk(p, grid(*u.shape, True), col.reshape(-1, 3), 4))
    return out


def coronet():
    # Continuous open semicircle. Two complementary fractures.
    n = 161
    a = np.linspace(0, pi, n)
    h = 0.043 + 0.038 * (0.5 + 0.5 * cos(10 * a)) ** 3 + 0.003 * sin(27 * a)
    u = np.array(
        [
            0,
            0.002,
            0.008,
            0.011,
            0.017,
            0.027,
            0.03,
            0.033,
            0.036,
            0.74,
            0.94,
            1,
            1,
            0.94,
            0.74,
            0.04,
            0.026,
            0.009,
            0,
            0,
        ]
    )
    r = np.array(
        [
            0.104,
            0.105,
            0.105,
            0.102,
            0.102,
            0.102,
            0.103,
            0.105,
            0.105,
            0.101,
            0.102,
            0.103,
            0.096,
            0.096,
            0.096,
            0.096,
            0.096,
            0.096,
            0.096,
            0.104,
        ]
    )
    t = np.where(u[:, None] > 0.5, u[:, None] * h, u[:, None] + a * 0)
    t[15] = 0.036
    ang = a[None, :] + np.sin(562 * t) * 0.031 * np.abs(cos(a[None, :])) ** 75
    p = np.stack([r[:, None] * cos(ang), r[:, None] * sin(ang), t], 2)
    col = np.broadcast_to([0.78, 0.40, 0.072], p.shape).copy()
    col[[3, 6, 9, 14]] *= 0.65
    col[5] *= (0.8 + 0.2 * cos(70 * a))[:, None]
    f = grid(*t.shape)
    f = np.concatenate(
        [f, *[np.array([[i, i + 1, 0] for i in range(1, len(u) - 2)]) * n + b for b in (0, n - 1)]]
    )
    out = [chunk(p, f, col.reshape(-1, 3), 5, 0.29, 0.84)]
    for i in range(1, 10):
        a = pi * i / 10
        v, f, m = rock(0.007, 0.004, 0.013, [0.043, 0.19, 0.14] if i % 2 else [0.5, 0.033, 0.015])[0]
        v[:, :3] = (v[:, :3] + [0, 0.105, 0.017]) @ yaw(18 * i - 90)
        v[:, 3:6] = v[:, 3:6] @ yaw(18 * i - 90)
        out.append((v, f, (None, None, 0.24, 0.25, 5)))
    return out


@lru_cache(None)
def texture(k):
    if k in ["map", "pageA", "pageB", "stone", "register"]:
        return sheet(k)
    name, i = k.split("@")
    raw = np.load(ROOT / "data" / (name + ".npz"))["i" + i]
    return np.asarray(Image.open(BytesIO(raw.tobytes())).convert("RGB")).copy()


@lru_cache(None)
def model(key):
    if key in ["map", "pageA", "pageB", "stone", "register"]:
        dims = {
            "map": (0.442, 0.297, 0.0014),
            "stone": (0.544, 0.318, 0.071),
            "register": (0.268, 0.536, 0.0032),
        }.get(key, (0.16, 0.228, 0.0027))
        return cube(
            dims,
            [0.35, 0.332, 0.279] if key == "stone" else [0.44, 0.267, 0.113],
            3 if key == "stone" else 4,
            key,
        )
    if key == "scroll":
        return roll()
    if key == "soil":
        return pottery()
    if key == "crown":
        return coronet()
    if key == "chip":
        return rock(0.021, 0.014, 0.016, [0.094, 0.116, 0.13])
    if key == "chalk":
        return rock(0.026, 0.016, 0.026, [0.46, 0.386, 0.28], 3)
    if key == "clod":
        return rock(0.04, 0.032, 0.057, [0.21, 0.091, 0.031], 5)
    if key in ("seal", "halfseal"):
        # Two small complementary pieces with a zig-zag fracture.
        t, u = np.meshgrid(np.linspace(-0.5, 0.5, 49) * pi, np.linspace(0, 1, 30))
        side = -1 if key == "seal" else 1
        x = 0.016 * side * cos(t) * u + 0.0011 * (1 - u) * sin(29 * t) * cos(t)
        y = 0.016 * sin(t)
        ring = np.hypot(x, y) / 0.016
        z = 0.0038 + 0.0015 * np.exp(-(((ring - 0.86) / 0.092) ** 2)) + 0.00058 * cos(t * 7) * sin(u * pi * 2)
        v = np.stack([x, y, z], 2)
        f = grid(*x.shape)
        base = v.copy()
        base[:, :, 2] = 0
        k = x.size
        ids = np.arange(k).reshape(x.shape)
        cycle = np.r_[ids[0, :-1], ids[:-1, -1], ids[-1, :0:-1], ids[:0:-1, 0]]
        end = np.roll(cycle, -1)
        p = np.vstack([v.reshape(-1, 3), base.reshape(-1, 3)])
        return [
            chunk(
                p,
                np.concatenate(
                    [f, f[:, ::-1] + k, np.c_[cycle, end, cycle + k], np.c_[end, cycle + k, end + k]]
                ),
                [0.47, 0.014, 0.004],
                5,
                0.31,
            )
        ]
    if key == "strip":
        return cube((0.176, 0.007, 0.006), [0.194, 0.101, 0.048])
    if key == "wood":
        return cube((1, 1, 1), [0.102, 0.044, 0.018], 2)
    if key == "earth":
        return cube((1, 1, 1), [0.146, 0.073, 0.033], 3)
    if key == "slate":
        return cube((1, 1, 1), [0.059, 0.076, 0.081], 3)
    if key == "felt":
        return cube((1, 1, 1), [0.062, 0.014, 0.013], 4)
    if key == "tile":
        return cube((1, 1, 1), [0.202, 0.133, 0.088], 3)
    if key == "rail":
        return cube((1, 1, 1), [0.041, 0.014, 0.007], 2)
    if key == "waxbit":
        return rock(0.009, 0.006, 0.0028, [0.38, 0.019, 0.005], 4)
    z = dict(np.load(ROOT / "data" / (key + ".npz")))
    out = []
    for j, (x, y, r, m, t) in enumerate(json.loads(str(z["info"]))):

        def file(n):
            return None if n < 0 else key + "@" + str(n)

        out.append((z["v" + str(j)], z["f" + str(j)], (file(x), file(y), r, m, 0)))
    return out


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
