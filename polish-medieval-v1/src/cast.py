"""Articulated scale figures, constructed in their actual poses. Measurements in metres."""

from craft import *

PLACED = []
PEOPLE = []


def init(seed=381):
    reset(seed)
    PLACED.clear()
    PEOPLE.clear()


@contextmanager
def group(n, p=(0, 0, 0), yaw=0, scale=1):
    """Bake the placement into an independent set of parts, recording the transform."""
    previous = set(parts)
    joints = set(markers)
    rot = spin(yaw * pi / 180)
    yield
    added = sorted(set(parts) - previous)
    assert added, n
    for k in added:
        if k in pivots:
            pivot, a, s = pivots[k]
            pivots[k] = ((scale * rot @ pivot + p).tolist(), a, s)
        for m, data in parts[k].items():
            for v, N, uv, c, f in data:
                v[:] = v @ rot.T * scale + p
                N[:] = N @ rot.T
    for k in set(markers) - joints:
        markers[k] = (scale * rot @ markers[k] + p).tolist()
    PLACED.append(
        dict(part=n, xyz_m=list(p), yaw_deg=yaw, scale=[scale] * 3, nodes=added)
    )


from motion import LEAD

BLACK = V([0.053, 0.043, 0.039])
IVORY = V([0.918, 0.787, 0.615])
RUST = V([0.418, 0.077, 0.038])
UMBER = V([0.187, 0.074, 0.038])
SLATE = V([0.047, 0.123, 0.18])


def bead(n, p, size, col, mat="Wool"):
    ell(n, p, size, mat, col, k=19)


def hood(n, c, v, role):
    # Generated cross-sections open below the brow and closed over the nape.
    collar = n + "Hood"
    K = 40
    rows = []
    for h, w, r, y, slit in [
        (1.193, 0.296, 0.207, 0.002, 0.12),
        (1.272, 0.315, 0.204, 0.018, 0.23),
        (1.399, 0.288, 0.172, 0.001, 0.24),
        (1.473, 0.147, 0.145, -0.021, 0.69),
        (1.529, 0.139, 0.179, -0.056, 0.79),
        (1.624, 0.134, 0.175, -0.061, 0.73),
        (1.693, 0.111, 0.14, -0.061, 0.4),
        (1.73, 0.074, 0.1, -0.057, 0),
        (1.761, 0.012, 0.028, -0.035, 0),
        (1.764, 0.002, 0.004, -0.017, 0),
    ]:
        a = np.linspace(-pi / 2 + slit, 1.5 * pi - slit, K)
        f = 0.008 * np.sin(12 * a + h * 13) if v > 1 else 0
        if h > 1.68:
            f = 0
        rows.append(
            np.c_[
                (w + f) * np.cos(a),
                y + (r + f) * np.sin(a),
                h + 0.061 * np.sin(a * 3 - 0.25) * max(0, (1.42 - h) / 0.234),
            ]
        )
    p = V(rows)
    hull(collar, "Wool", p, c)
    tube(collar, "Wool", p[0], 0.014, c * 0.71, 8)
    for j in (0, -1):
        tube(collar, "Wool", p[:, j], 0.013, c * 1.23, 9)
    if v >= 2:
        for i in range(2):
            ang = np.linspace(-1.5, 4.638, 61)
            r = 0.181 + i * 0.009
            q = np.c_[
                r * np.cos(ang),
                -0.03 + (r - 0.018) * np.sin(ang),
                1.419 - 0.037 * i + 0.023 * np.cos(ang * 3 + i),
            ]
            tube(collar, "Wool", q, 0.026, c * (0.88 + i * 0.261), 10)
    if role == "nurse":
        bead(n + "Coif", [0, -0.034, 1.562], [0.12, 0.13, 0.143], IVORY)
        bead(n + "Coif", [0, -0.034, 1.466], [0.145, 0.163, 0.051], IVORY)
        box(n + "Veil", [0, 0.137, 1.39], [0.249, 0.077, 0.498], "Wool", c, 0.03)


def head(n, v, role, c, skin):
    f = n + "Face"
    bead(n + "Neck", [0, -0.035, 1.417], [0.079, 0.084, 0.14], skin, "Seed")
    bead(f, [0, -0.045, 1.576], [0.089, 0.119, 0.117], skin, "Seed")
    bead(f, [0, -0.096, 1.531], [0.074, 0.073, 0.08], skin, "Seed")
    bead(f, [0, -0.172, 1.541], [0.015, 0.017, 0.025], skin, "Seed")
    for s in (-1, 1):
        bead(f, [0.086 * s, -0.045, 1.54], [0.015, 0.011, 0.031], skin, "Seed")
        bead(n + "Eye", [0.036 * s, -0.154, 1.562], [0.014, 0.004, 0.003], DARK, "Seed")
        if v >= 2:
            tube(
                n + "Hair",
                "Wool",
                [
                    [0.021 * s, -0.162, 1.578],
                    [0.034 * s, -0.159, 1.582],
                    [0.057 * s, -0.145, 1.577],
                ],
                0.0036,
                DARK,
            )
    if role not in ("nurse", "reader"):
        bead(n + "Beard", [0, -0.113, 1.471], [0.073, 0.064, 0.055], DARK)
    if role in ("torch", "nurse", "reader", "watch"):
        hood(n, c, v, role)
    elif role == "pilgrim":
        bead(n + "Hair", [0, 0.019, 1.536], [0.119, 0.101, 0.098], DARK)
        disk(n + "Hat", [0, -0.025, 1.626], 0.273, 0.023, "Wool", UMBER)
        lathe(
            n + "Hat",
            "Wool",
            [0, -0.025, 1.646],
            [(0.143, 0), (0.12, 0.068), (0.094, 0.103), (0.001, 0.121)],
            UMBER,
        )
        loop(n + "Hat", [0, -0.025, 1.666], 0.138, 0.013, "Wool", CREAM)
        if v > 1:
            for a in np.linspace(-0.96, 0.96, 8):
                pole(
                    n + "Hat",
                    "Chalk",
                    [0, 0.11, 1.68],
                    [0.036 * sin(a), 0.112, 1.68 + 0.042 * cos(a)],
                    0.007,
                    CREAM,
                    7,
                    0.01,
                )
    else:
        bead(n + "Neck", [0, -0.014, 1.49], [0.077, 0.072, 0.116], skin, "Seed")
        bead(n + "Coif", [0, -0.024, 1.626], [0.112, 0.128, 0.104], IVORY)
        for s in [-1, 1]:
            tube(
                n + "Coif",
                "Wool",
                [
                    [s * 0.09, -0.041, 1.623],
                    [s * 0.086, -0.058, 1.485],
                    [0.013 * s, -0.093, 1.442],
                ],
                0.022,
                IVORY,
            )


def garment(n, c, v, role, stride):
    short = role in ("stone", "worker")
    m = "Wool"
    name = n + "Robe"
    a, t = np.meshgrid(np.linspace(-pi, pi, 60), np.linspace(0, 1, 42))
    low = 0.579 if short else (0.292 if role == "pilgrim" else 0.111)
    z = low + t * (1.453 - low)
    w = np.interp(
        z,
        [0, 0.65, 0.887, 1.026, 1.238, 1.377, 1.453],
        [0.288, 0.224, 0.193, 0.166, 0.207, 0.225, 0.068],
    )
    d = (
        np.interp(z, [0, 0.65, 1.026, 1.32, 1.453], [0.219, 0.171, 0.14, 0.151, 0.089])
        + abs(stride) * (0.92 if role != "torch" else 0.74) * (1 - t) ** 1.63
    )
    f = 0.013 * np.sin(11 * a + 0.61 * np.sin(5 * t))
    if v > 1:
        f += 0.0086 * np.sin(19 * a + 1.348 * t) + 0.013 * np.cos(
            52 * z + 2 * np.sin(4 * a)
        ) * np.exp(-(((z - 1.085) / 0.082) ** 2))
    p = np.stack(
        [
            (w + f) * np.cos(a),
            (d + f) * np.sin(a) - 0.054 * t**2,
            z + 0.019 * (1 - t) ** 2 * np.sin(5 * a + 0.68),
        ],
        2,
    )
    hull(name, m, p, c)
    tube(name, m, p[0], 0.009, c * 0.7)
    if v >= 2:
        tube(name, m, p[1], 0.005, c * 1.588)
    for j in range(2):
        loop(
            n + "Belt",
            [0, -0.024, 1.013 + j * 0.018],
            0.177,
            0.014,
            "Reed",
            CREAM if role in ("torch", "watch") else 0.32,
            ratio=0.856,
        )
    if v > 1:
        for j in range(2):
            tube(
                n + "Belt",
                "Reed",
                [
                    [0.127, -0.143, 1.04],
                    [0.145, -0.158, 0.947],
                    [0.182, -0.154, 0.826],
                    [0.18 + j * 0.012, -0.167, 0.71 + j * 0.047],
                ],
                0.009,
                0.648,
                7,
            )
    if role == "pilgrim":
        # Broad travel mantle with a free opening for the staff.
        a, t = np.meshgrid(np.linspace(-1.12, 3.57, 59), np.linspace(0, 1, 32))
        w = 0.389 - 0.071 * t - 0.22 * t**12 + 0.021 * np.sin(15 * a + 0.654 * t)
        p = np.stack(
            [
                w * np.cos(a),
                0.018 + w * np.sin(a) * 0.878,
                0.504 + 0.976 * t + 0.09 * np.cos(a * 2) * (1 - t),
            ],
            2,
        )
        hull(n + "Cloak", m, p, SLATE)
        tube(n + "Cloak", m, p[0], 0.009, SLATE * 0.438)
        for j in [1, 2, 3]:
            tube(n + "Cloak", m, p[-j - 1], 0.024, SLATE * (1 + j * 0.128))
        if v >= 2:
            box(
                n + "Pack",
                [0.148, 0.347, 1.042],
                [0.342, 0.17, 0.247],
                "Wool",
                UMBER,
                0.057,
            )
            box(
                n + "Pack",
                [0.15, 0.41, 1.095],
                [0.353, 0.085, 0.167],
                "Wool",
                RUST,
                0.019,
            )
            tube(
                n + "Belt",
                "Reed",
                [
                    [-0.156, -0.135, 1.399],
                    [-0.195, 0.058, 1.483],
                    [-0.173, 0.252, 1.366],
                    [0.039, 0.361, 1.143],
                ],
                0.024,
                0.382,
            )
            bead(
                n + "Belt", [0.146, 0.453, 1.044], [0.023, 0.011, 0.023], GOLD, "Bronze"
            )


def hand(n, side, i, b, w, c, joint, bent=False):
    d = unit(w - b)
    u = unit(np.cross([1, 0, 0], d))
    mid = w + d * 0.065
    pole(n + "Hand", "Seed", w, mid, 0.028, c, 12, 0.034)
    bead(n + "Palm", mid, [0.024, 0.034, 0.029], c, "Seed")
    for j, key in enumerate(("Index", "Middle", "Ring", "Pinky")):
        path = [mid + u * (0.027 - 0.018 * j)]
        for k, length in enumerate([0.029, 0.022, 0.019]):
            a = (0.23 + 0.31 * k) if not bent else (0.33 + 0.904 * k)
            path.append(path[-1] + length * (d * cos(a) - i * V([1.0, 0, 0]) * sin(a)))
        for l, x in enumerate(path):
            joint(side + key + str(l + 1), x)
        tube(n + "Finger", "Seed", path, 0.009, c, 8)
    tube(
        n + "Thumb",
        "Seed",
        [w, w + 0.034 * d + 0.042 * u, mid + 0.041 * u - [i * 0.033, 0, 0]],
        0.012,
        c,
        8,
    )
    return mid


def grip_vertical(n, w, side, skin, joint, r):
    center = w + V([0.024, -0.095, 0.022])
    axis = center.copy()
    palm = axis + [-r - 0.021, 0.012, 0]
    pole(n + "Hand", "Seed", w, palm, 0.028, skin, 14, 0.021)
    bead(n + "Palm", palm, [0.019, 0.026, 0.041], skin, "Seed")
    for j, key in enumerate(("Index", "Middle", "Ring", "Pinky")):
        P = [
            center + [(r + 0.012) * cos(a), (r + 0.012) * sin(a), 0.027 - 0.018 * j]
            for a in [3.07, 4.112, 5.118, 6.16]
        ]
        tube(n + "Finger", "Seed", P, 0.008, skin, 9)
        for l, q in enumerate(P):
            joint(side + key + str(l + 1), q)
    tube(
        n + "Thumb",
        "Seed",
        [
            w,
            axis + [0, r + 0.026, 0.023],
            axis + [r + 0.012, r + 0.013, 0.034],
            axis + [r + 0.018, 0.002, 0.031],
        ],
        0.011,
        skin,
        9,
    )
    return center


def person(n, p, yaw=0, v=1, role="watch", c=BLACK, stride=0, h=1.7):
    PEOPLE.append(n)
    scale = h / 1.70
    skin = V([0.622, 0.331, 0.183]) * R(0.813, 0.962)

    def joint(k, p):
        markers[(k + "_" + n if k == "Hips" else n + "_" + k)] = V(p)

    lamp = None
    with group(n, p, yaw, scale):
        joint("Hips", [0, 0, 0.894])
        head(n, v, role, c, skin)
        garment(n, c, v, role, stride)
        for i, side in [(-1, "Right"), (1, "Left")]:
            x = i * 0.096
            y = i * stride
            hip = [x, 0, 0.894]
            knee = [x, y * 0.51 - 0.036, 0.493]
            ankle = [x, y, 0.098]
            for k, q in [
                ("Hip", hip),
                ("Knee", knee),
                ("Ankle", ankle),
                ("Toe", [x, y - 0.158, 0.03]),
            ]:
                joint(side + k, q)
            boot = n + "Boot" + side[0]
            leg = n + "Leg" + side[0]
            if role != "torch":
                pole(leg, "Seed", hip, knee, 0.072, 0.15, 11, 0.049)
                pole(leg, "Seed", knee, ankle, 0.052, 0.143, 10, 0.035)
            else:
                pole(leg, "Seed", [x, y, 0.278], ankle, 0.043, 0.115, 11, 0.037)
            box(
                boot,
                [x, y - 0.045, 0.015],
                [0.113, 0.247, 0.03],
                "Timber",
                0.231,
                0.009,
                wear=0,
            )
            bead(boot, [x, y - 0.049, 0.056], [0.057, 0.122, 0.046], UMBER)
            lathe(
                boot,
                "Wool",
                [x, y, 0],
                [(0.054, 0.055), (0.052, 0.101), (0.047, 0.138)],
                UMBER,
                13,
            )
            a = V([i * 0.183, -0.03, 1.361])
            b = V([i * 0.247, -0.044, 1.096])
            w = V([i * 0.279, -0.162, 0.853])
            grip = False
            if role == "torch" and i == -1:
                b = V([-0.291, -0.042, 1.101])
                w = V([-0.354, -0.267, 1.213])
                grip = True
            if role == "pilgrim" and i == -1:
                b = V([-0.277, -0.099, 1.13])
                w = V([-0.353, -0.326, 1.166])
                grip = True
            if role in ("reader", "nurse"):
                b = V([i * 0.216, -0.121, 1.086])
                w = V([i * 0.142, -0.399, 1.011 if role == "reader" else 0.969])
            if role == "stone":
                b = V([i * 0.302, -0.073, 1.096])
                w = V([i * 0.276, -0.315, 1.014])
                grip = True
            gripName = n + "Grip" + side[0] if role == "torch" else n
            for k, q in [("Shoulder_joint", a), ("Elbow", b), ("Hand", w)]:
                joint(side + k, q)
            pole(n + "Sleeve", "Wool", a, b, 0.089, c, 24, 0.074)
            bead(n + "Sleeve", a, [0.092, 0.104, 0.089], c)
            bead(n + "Sleeve", b, [0.076, 0.076, 0.075], c)
            pole(
                gripName + "Sleeve",
                "Wool",
                b,
                w,
                0.069,
                c,
                19,
                0.056 if role == "worker" else 0.076,
            )
            if v > 1:
                pole(
                    gripName + "Sleeve",
                    "Wool",
                    w - 0.017 * unit(w - b),
                    w,
                    0.078,
                    c * 0.63,
                    19,
                    0.077,
                )
            if grip and role in ("pilgrim", "torch"):
                mid = grip_vertical(
                    gripName,
                    w,
                    side,
                    skin,
                    joint,
                    0.0196 if role == "pilgrim" else 0.014,
                )
            else:
                mid = hand(gripName, side, i, b, w, skin, joint, grip)
            if role == "torch" and grip:
                x, y, z = mid + [0, 0, -0.128]
                disk(n + "Candlestick", [x, y, z], 0.094, 0.018, "Bronze", 0.566)
                disk(
                    n + "Candlestick", [x, y, z + 0.014], 0.014, 0.194, "Bronze", 0.528
                )
                disk(n + "Candlestick", [x, y, z + 0.205], 0.068, 0.015, "Bronze", 0.74)
                disk(n + "Wax", [x, y, z + 0.219], 0.024, 0.183, "Stucco", CREAM)
                flame = n + "Flame"
                lathe(
                    flame,
                    "WickLight",
                    [x, y, z + 0.401],
                    [(0.001, 0), (0.011, 0.013), (0.008, 0.032), (0.001, 0.058)],
                    GOLD,
                )
                lamp = V([x, y, z + 0.441])
            if role == "pilgrim" and grip:
                x, y, z = mid
                sealed(
                    n + "Staff",
                    "Timber",
                    [x, y, 0],
                    [x, y, 1.832],
                    0.017,
                    0.662,
                    16,
                    0.021,
                )
                bead(n + "Staff", [x, y, 1.838], [0.032, 0.032, 0.043], 0.71, "Timber")
            if role == "reader" and i == -1:
                base = mid + [0.014, -0.039, 0.037]
                down = V([-0.061, -0.581, 0.93])
                sealed(n + "Quill", "Reed", down, base, 0.0015, 0.402, 9, 0.004)
                tip = base + unit(base - down) * 0.26
                sealed(n + "Quill", "Reed", base, tip, 0.004, CREAM, 8, 0.001)
                for a in np.linspace(0.241, 0.96, 24):
                    for s in (-1, 1):
                        sealed(
                            n + "Quill",
                            "Reed",
                            base + (tip - base) * a,
                            base
                            + (tip - base) * (a + 0.049)
                            + V([s * 0.019 * sin(pi * a), 0, 0]),
                            0.00148,
                            IVORY,
                            4,
                        )
        if role == "stone":
            box(
                n + "Block",
                [0, -0.391, 1.014],
                [0.46, 0.247, 0.229],
                "Lime",
                0.98,
                0.012,
            )
    if lamp is not None:
        q = (spin(yaw * pi / 180) @ lamp * scale + p).tolist()
        LAMPS.append(dict(part=n + "Wax", xyz=q, power=0.862))


def sealed(n, m, a, b, r, c, k, r2=None):
    l = np.linalg.norm(V(b) - a)
    lathe(
        n,
        m,
        V(a),
        [(1e-9, 0), (r, 0), (r if r2 is None else r2, l), (1e-9, l)],
        c,
        k,
        frame(V(b) - a),
    )
