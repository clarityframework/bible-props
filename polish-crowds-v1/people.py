"""Load the crowd profiles and retain their cloth, anatomy, gaze and measured response."""

import ctypes as C

import numpy as np
from numpy import cos, exp, pi, sin
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation

from direct import layout, score
from geometry import BASIS, ROOT, combine, compact
from parts import unit, yaw


# robe-1c-v6, dress/cut.py
def folds(a, t, seed, load=1.0):
    # Each fold is a shifted, tapered ridge with slack taken from one side.
    # Different shoulders, staggered origins, and delayed release at the hem.
    b = np.zeros(np.broadcast_shapes(np.shape(a), np.shape(t)))
    for i in range(13):
        root = i * (2 * pi / 13) + 0.14 * sin(5.3 * i + seed) + 0.16 * seed
        bias = 0.14 * sin(3.6 * i + 2.4 * seed)
        delta = a - root - bias * t - 0.044 * sin(4 * t + 1.31 * i + seed)
        width = 0.096 + 0.038 * cos(3.38 * i + seed) + 0.046 * t
        strength = (0.016 + 0.010 * cos(1.55 * i + seed)) * load
        g = 2 - 2 * cos(delta)
        b += strength * (
            exp(-g / width**2)
            - 0.44 * exp(-(2 - 2 * cos(delta - 0.16)) / (1.1 * width) ** 2)
        )
    return b


def source_cast(root):
    stand = np.load(root / "listening-crowd-v1/points/stand200.npz", allow_pickle=False)
    with np.load(root / "motion-people-v4/curves.npz", allow_pickle=False) as data:
        a = np.unwrap(data["22_04"][:, 5].astype(float))
        response = np.interp(
            np.linspace(0, len(a) - 1, 121), np.arange(len(a)), a - a[0]
        )
    rest = np.load(root / "seated-cloth-v1/motion/05-lean.npz", allow_pickle=False)
    return (
        stand,
        response,
        (rest["mantle_p"][24] @ BASIS.T, rest["mantle_f"], rest["mantle_rgb"]),
    )


def garment(raw, a):
    # Convert Y-up and +Z forward to right-handed +Z up, +Y forward.
    cloud, faces, colours = raw
    p = cloud.copy()
    p[:, :2] *= -1
    p[:, 0] *= a[4] * 0.97
    p[:, 2] = (p[:, 2] - p[:, 2].max()) * 0.91 + 0.636 * a[3] / 1.72
    p[:, 1] += 0.035
    n = normal(p, faces)
    c = colours / colours.mean() * a[22:25] * 0.91
    return np.c_[p, n, c].astype("f"), np.c_[
        faces, np.full(len(faces), 10, "i")
    ].astype("i")


def normal(p, tri):
    a, b, c = p[tri].transpose(1, 0, 2)
    n = np.zeros_like(p)
    v = np.cross(b - a, c - a)
    for i in range(3):
        np.add.at(n, tri[:, i], v)
    n[np.linalg.norm(n, axis=1) < 1e-10] = [0, 0, 1]
    return unit(n)


def mesh(a, keys, mode, detail, revision):
    if not hasattr(mesh, "run"):
        fun = C.CDLL(str(ROOT / "cast.so")).build
        fun.argtypes = [C.c_void_p] * 3 + [C.c_int] * 2 + [C.c_void_p] * 4
        fun.restype = C.c_int
        mesh.run = fun
    i = np.arange(64) * pi / 32
    t = np.linspace(0, 1, 17)[:, None]
    h = a[9] * 2.399
    base = (
        0.012 * sin(13 * i + 3.35 * t + h) + 0.006 * sin(19 * i - 5 * t + 0.72 * h)
    ) * (0.563 + 0.433 * cos(2 * i + t))
    arr = (0.7 * base + folds(i, 1 - t, a[33], 0.41)).astype("f")
    v = np.empty((24000, 12), "f")
    f = np.empty((48000, 4), "i")
    sizes = np.zeros(2, "i")
    j = np.zeros((55, 3), "f")

    def buf(a):
        assert a.flags.c_contiguous and a.dtype in (np.float32, np.int32)
        return C.c_void_p(a.ctypes.data)

    assert a.shape == (46,) and keys.shape == (28,)
    rc = mesh.run(
        buf(a), buf(keys), buf(arr), mode, detail, buf(v), buf(f), buf(sizes), buf(j)
    )
    if rc:
        raise RuntimeError("Actor buffer exceeded")
    v = v[: sizes[0]].copy()
    f = f[: sizes[1]].copy()
    mat = {14: 8, 15: 9, 16: 10, 17: 11, 23: 12, 24: 13}
    for n in np.unique(f[:, 3]):
        f[f[:, 3] == n, 3] = mat[n]
    v[:, 3:6] = unit(v[:, 3:6])
    if mode and revision >= 3:
        # Check the whole garment against both shins, thighs and pelvis, even on the hidden side.
        from measure import intersect

        def section(tag):
            return compact(v[:, :9], f[v[f[:, 0], 11] == tag])

        if intersect(section(1), section(15)):
            raise ValueError(("lower-body contact", a[9], a[33]))
    return v, f, j


def places(name):
    # x, y, ground plane, yaw from local +Y, sitting, lamp, role
    rng = np.random.default_rng(9704)
    if name == "hill":
        for r, n in enumerate([15, 16, 14, 13, 13, 11, 10, 8]):
            for c in range(n):
                x = (
                    (c - (n - 1) / 2) * 1.035
                    + (0.214 if r % 2 else -0.231)
                    + rng.uniform(-0.047, 0.047)
                )
                y = -1.2 * r - 0.176 + rng.uniform(-0.045, 0.045)
                yield (
                    x,
                    y,
                    r * 0.239,
                    np.degrees(np.arctan2(x, 6.14 - y)) * 0.758 + rng.uniform(-6, 6),
                    True,
                    False,
                    "listener",
                )
        yield -0.32, 3.53, 0, 163, False, False, "speaker"
    elif name == "apart":
        center = np.array([-0.31, 3.16])
        yield *center, 0, 187, False, False, "speaker"
        for j, (x, y) in enumerate(
            [
                (-2.34, 3.67),
                (-1.43, 4.53),
                (-0.20, 4.89),
                (1.24, 4.46),
                (1.69, 3.34),
                (1.28, 2.20),
                (0.224, 1.45),
                (-1.08, 1.51),
                (-2.23, 2.26),
                (-2.43, 1.07),
                (2.38, 2.48),
                (-0.11, 0.31),
            ]
        ):
            yield (
                x,
                y,
                0,
                np.degrees(np.arctan2(x - center[0], center[1] - y))
                + rng.uniform(-9, 9),
                False,
                False,
                "circle",
            )
        yield 2.32, -3.53, 0, 29, False, False, "apart"
    else:
        for r, (n, rad) in enumerate([(6, 1.46), (11, 2.68), (13, 3.91)]):
            for i, h in enumerate(
                np.linspace(-1.87, 1.87, n) + rng.uniform(-0.047, 0.047, n)
            ):
                radius = rad + 0.097 * sin(7 * h + 1.52 * r)
                x = sin(h) * radius
                y = -2.095 - cos(h) * radius
                yield (
                    x,
                    y,
                    0,
                    np.degrees(h) + rng.uniform(-14, 14),
                    False,
                    (i + 2 * r) % 3 == 0,
                    "watch",
                )


def orient(head, anchor, az, track):
    # Use neck-local origins so even the translation keys stay physically meaningful.
    track = gaussian_filter1d(track, 1.75, axis=0, mode="nearest")
    rot = yaw(az)
    p = Rotation.from_euler(
        "xyz", np.c_[-track[:, 2], track[:, 1], -track[:, 0]]
    ).as_matrix()
    p = rot @ p @ p[0].T @ rot.T
    return (
        np.tile(anchor @ BASIS, (121, 1)),
        Rotation.from_matrix(BASIS.T @ p @ BASIS).as_quat(),
    )


def dress(name, root, bowl, revision):
    stand, signal, raw = source_cast(root)
    seat = layout("ground", 200, 137)[0]
    seated = score(seat, 0, np.arange(121) / 24, "quiet")
    standing = stand["profiles"]
    standing_motion = stand["keys"][:121]
    shapes = {}
    tracks = {}
    roster = []
    fixtures = []
    rng = np.random.default_rng(221)
    slots = list(places(name))
    used = set()
    sitting = set()
    for k, (x, y, z, bearing, low, lamp, role) in enumerate(slots):
        pool = seat if low else standing
        omit = {
            q["type"]
            for q in roster
            if np.linalg.norm(np.array(q["at"][:2]) - [x, y]) < 2.51
        }
        avail = sitting if low else used
        opts = [
            j
            for j, a in enumerate(pool)
            if a[9] not in omit and j not in avail and a[34] not in (6, 9, 10)
        ]
        if role == "speaker":
            opts = [
                j
                for j in opts
                if pool[j, 6] == 0 and pool[j, 3] > 1.73 and pool[j, 8] > 0
            ]
        pick = int(rng.choice(opts))
        avail.add(pick)
        a = pool[pick].copy()
        keys = (seated if low else standing_motion)[:, pick].copy()
        if lamp:
            a[34] = 11
        if role == "speaker":
            keys[:, 6] = 0.68
            keys[:, 25] = 0
        if role == "apart":
            keys[:, 1] += 0.68 * signal[: len(keys)]
        face = role == "apart" or (name == "apart" and k % 3 == 0) or role == "speaker"
        R = yaw(bearing)
        pos = np.array([x, y, z])
        if revision >= 2:
            a[19:22] *= np.array([0.87, 0.79, 0.73]) * (0.88 + 0.25 * cos(a[33]))
            a[22:25] *= 0.79 + 0.32 * sin(a[33])
        if revision >= 1:
            for slot in [19, 22]:
                tint = a[slot : slot + 3]
                tint[:] = (0.82 * tint + 0.18 * tint.mean()) * [1.08, 0.99, 0.89]
        quality = (
            2 if face or (lamp and name == "lamps") else 1 if not low or k > 75 else 0
        )
        v, f, j = mesh(a, keys[0], int(not low), quality, revision)
        n = f"actor-{k:03}"
        moving = name == "apart"
        body = v[f[:, 0], 11] != 12 if moving else np.ones(len(f), bool)
        out = compact(v[:, :9], f[body])
        if low and k % 7 == 1:
            out = combine([out, garment(raw, a)])
        if lamp:
            palm = np.flatnonzero((v[:, 11] == 3) & (v[:, 1] > j[11, 1] + 0.011))
            top = palm[np.argmax(v[palm, 2])]
            support = v[top, :3]
            off = support + [0, 0.009, 0.000015]
            points, m = bowl
            w = points.copy()
            rot = yaw(90)
            w[:, :3] = w[:, :3] @ rot.T * 0.687 + off
            w[:, 3:6] = w[:, 3:6] @ rot.T
            wick = off + np.array([0, 0.13, 0.137]) * 0.687
            fixtures.append(
                dict(
                    owner=n,
                    node="oil-" + n,
                    source="basalt.glb/Oil",
                    origin=[-1.51, -5.754, 1.121],
                    at=(pos + R @ off).tolist(),
                    yaw_deg=bearing + 90,
                    scale=0.687,
                    center=(pos + R @ wick).tolist(),
                    rest=(pos + R @ support).tolist(),
                )
            )
            shapes["oil-" + n] = (w, m.copy())
        shapes[n] = out
        if moving:
            head = n + "-look"
            shapes[head] = compact(v[:, :9], f[~body])
            tracks[head] = orient(head, pos + R @ j[18], bearing, keys[:, 1:4])
        for label in [n, "oil-" + n, n + "-look"]:
            if label not in shapes:
                continue
            vertices = shapes[label][0]
            vertices[:, :3] = vertices[:, :3] @ R.T + pos
            vertices[:, 3:6] = vertices[:, 3:6] @ R.T
        roster.append(
            dict(
                node=n,
                role=role,
                source="ground200" if low else "stand200",
                profile=pick,
                type=int(a[9]),
                height_m=float(a[3]),
                at=pos.tolist(),
                yaw_deg=bearing,
                scale=1,
                soles=(j[14:16] @ R.T + pos).tolist(),
                joints=(j[: 19 if low else 55] @ R.T + pos).tolist(),
                lamp=lamp,
            )
        )
    return shapes, tracks, roster, fixtures
