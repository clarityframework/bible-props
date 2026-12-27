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


def face(n, c, cover, hair, soldier, edition):
    def smooth(tag, pos, r, m, t, k=16):
        ell(n + tag, pos, r, m, t, k=k)

    smooth("Head", [0, -0.028, 1.574], [0.087, 0.099, 0.126], "Seed", c, 22)
    smooth("Face", [0, -0.074, 1.539], [0.071, 0.065, 0.081], "Seed", c)
    smooth("Face", [0, -0.141, 1.557], [0.018, 0.019, 0.033], "Seed", c)
    for i in (-1, 1):
        smooth("Skin", [i * 0.084, -0.035, 1.553], [0.018, 0.021, 0.033], "Seed", c, 9)
        smooth("Eye", [i * 0.034, -0.131, 1.58], [0.013, 0.004, 0.004], "Seed", DARK, 8)
    smooth("Hair", [0, 0.033, 1.584], [0.099, 0.081, 0.107], "Wool", hair)
    if soldier:
        lathe(
            n + "Helmet",
            "Bronze",
            [0, -0.028, 1.58],
            [
                (0.123, 0),
                (0.118, 0.058),
                (0.094, 0.108),
                (0.059, 0.133),
                (0.001, 0.144),
            ],
            [0.417, 0.255, 0.111],
            23,
            stretch=(1, 1.11),
        )
        loop(
            n + "Helmet",
            [0, -0.027, 1.609],
            0.119,
            0.007,
            "Bronze",
            (0.562, 0.367, 0.192),
            ratio=1.1,
        )
        for i in (-1, 1):
            smooth(
                "Helmet",
                [i * 0.086, -0.084, 1.537],
                [0.016, 0.034, 0.073],
                "Bronze",
                (0.306, 0.187, 0.084),
                9,
            )
        box(
            n + "Helmet",
            [0, 0.086, 1.568],
            [0.219, 0.104, 0.016],
            "Bronze",
            0.477,
            0.004,
        )
    elif cover is not None:
        # Cloth turns over the crown then falls to either shoulder.
        a, t = np.meshgrid(np.linspace(-0.37, pi + 0.37, 27), np.linspace(0, 1, 23))
        u = np.interp(
            t,
            [0, 0.31, 0.47, 0.64, 0.8, 0.91, 1],
            [0.263, 0.199, 0.131, 0.112, 0.118, 0.084, 0.003],
        )
        u += 0.009 * np.cos(11 * a + 2 * t) * np.sin(pi * t)
        if edition >= 3:
            u = 0.151 - 0.055 * t - 0.079 * t**9 + 0.003 * np.cos(11 * a + 2 * t)
        P = np.stack(
            [
                u * np.cos(a),
                1.38 * u * np.sin(a) - 0.084 - 0.018 * t,
                0.984 + t * 0.754 - 0.096 * np.sin(a) * (1 - t) ** 2,
            ],
            2,
        )
        if edition >= 3:
            P[:, :, 2] = 1.393 + t * 0.321 - 0.091 * np.sin(a) * (1 - t)
            P[:, :, 1] += 0.056
        hull(n + "Veil", "Wool", P, cover)
        smooth("Veil", [0, -0.032, 1.639], [0.112, 0.129, 0.095], "Wool", cover, 21)
        for k in (0, -1):
            tube(n + "Veil", "Wool", P[:, k], 0.0093, cover)
        loop(
            n + "Veil",
            [0, -0.042, 1.641],
            0.118,
            0.008,
            "Wool",
            V(cover) * 0.59,
            ratio=1.31,
        )
    else:
        smooth("Hair", [0, -0.011, 1.636], [0.094, 0.115, 0.08], "Wool", hair)
        smooth("Beard", [0, -0.103, 1.479], [0.081, 0.063, 0.076], "Wool", hair)
        for i in range(15):
            a = R(-0.5, pi + 0.5)
            smooth(
                "Hair",
                [0.08 * cos(a), 0.097 * sin(a) - 0.011, R(1.57, 1.648)],
                [0.023, 0.025, 0.036],
                "Wool",
                V(hair) * R(0.668, 1.42),
                7,
            )


def person(
    n,
    p,
    yaw=0,
    h=1.7,
    robe=(0.65, 0.525, 0.345),
    mantle=(0.232, 0.137, 0.098),
    head=None,
    stride=0,
    soldier=False,
    bear=False,
    wind=False,
    edition=1,
):
    c = V([0.501, 0.254, 0.138]) * R(0.776, 1.087)
    hair = V([0.066, 0.039, 0.026]) * R(0.571, 1.516)
    length = 0.651 if soldier else (0.132 if head else 0.244)
    PEOPLE.append(n)

    def joint(k, p):
        markers[(k + "_" + n if k == "Hips" else n + "_" + k)] = V(p)

    joint("Hips", [0, 0, 0.894])
    with group(n, p, yaw, h / 1.70):
        face(n, c, head, hair, soldier, edition)
        pole(n + "Neck", "Seed", [0, 0, 1.296], [0, -0.044, 1.556], 0.068, c, 14)
        # The limbs finish under the cloth. Body and sleeve are not coincident skins.
        for i, s in [(-1, "Right"), (1, "Left")]:
            x = i * 0.096
            y = stride * i
            leg = [x, 0, 0.894]
            knee = [x, y * 0.54 - 0.037, 0.493]
            ankle = [x, y, 0.098]
            for key, pt in [
                ("Hip", leg),
                ("Knee", knee),
                ("Ankle", ankle),
                ("Toe", [x, y - 0.158, 0.03]),
            ]:
                joint(s + key, pt)
            pole(n + "Leg", "Seed", leg, knee, 0.074, c, 10, 0.052)
            pole(n + "Leg", "Seed", knee, ankle, 0.052, c, 10, 0.035)
            ell(n + "Leg", knee, [0.054, 0.061, 0.063], "Seed", c, 9)
            ell(
                n + "Foot",
                [x, y - 0.044, 0.061],
                [0.049, 0.112, 0.039],
                "Seed",
                c,
                k=13,
            )
            box(
                n + "Sandals",
                [x, y - 0.044, 0.013],
                [0.113, 0.249, 0.026],
                "Timber",
                0.266,
                0.008,
                wear=0,
            )
            for b in (-0.089, -0.033):
                tube(
                    n + "Sandals",
                    "Reed",
                    [
                        [x - 0.05, y + b, 0.026],
                        [x - 0.037, y + b, 0.079],
                        [x + 0.028, y + b, 0.087],
                        [x + 0.052, y + b, 0.024],
                    ],
                    0.009,
                    0.267,
                    6,
                )
            a = V([i * 0.173, 0, 1.368])
            b = V([i * 0.238, 0.05 - 0.72 * y, 1.103])
            w = V([i * 0.249, -0.064 - 0.796 * y, 0.875])
            if bear:
                b = V([i * 0.298, 0.026, 1.101])
                w = V([i * 0.382, -0.064, 0.846])
            if bear and edition == 1:
                b = V([i * 0.242, 0.071, 1.085])
                w = V([i * 0.28, -0.065, 0.859])
            for key, pt in [("Shoulder_joint", a), ("Elbow", b), ("Hand", w)]:
                joint(s + key, pt)
            pole(n + "Sleeve", "Wool", a, b, 0.088, robe, 16, 0.067)
            ell(n + "Sleeve", a, [0.086, 0.093, 0.081], "Wool", robe, k=14)
            pole(n + "Arm", "Seed", b, w, 0.05, c, 10, 0.032)
            ell(n + "Arm", b, [0.056, 0.053, 0.054], "Seed", c)
            # Palm plane contains wrist direction and finger row.
            if bear and edition > 1:
                # The grip closes around the nearer rail, with four knuckles outside.
                center = V([i * 0.34, -0.064, 0.775])
                pole(
                    n + "Hand",
                    "Seed",
                    w,
                    center + [i * 0.039, 0, 0.019],
                    0.027,
                    c,
                    11,
                    0.019,
                )
                ell(
                    n + "Hand",
                    center + [i * 0.046, 0, 0.03],
                    [0.016, 0.041, 0.024],
                    "Seed",
                    c,
                    k=16,
                )
                for j, finger in enumerate(["Index", "Middle", "Ring", "Pinky"]):
                    path = [
                        center
                        + V([i * 0.0324 * cos(t), 0.026 - 0.017 * j, 0.0324 * sin(t)])
                        for t in (0.31, -0.61, -1.477, -2.323)
                    ]
                    for l, q in enumerate(path):
                        joint(s + finger + str(l + 1), q)
                    tube(n + "Finger", "Seed", path, 0.0087, c, 8)
                tube(
                    n + "Thumb",
                    "Seed",
                    [
                        w,
                        center + [i * 0.012, -0.035, 0.039],
                        center + [-i * 0.019, -0.035, 0.028],
                    ],
                    0.011,
                    c,
                    8,
                )
                continue
            d = unit(w - b)
            u = unit(np.cross([1, 0, 0], d))
            pole(n + "Hand", "Seed", w, w + 0.077 * d, 0.033, c, 10, 0.036)
            for j, finger in enumerate(["Index", "Middle", "Ring", "Pinky"]):
                start = w + d * 0.061 + u * (0.027 - 0.018 * j)
                path = [start]
                for z, q in enumerate([0.029, 0.024, 0.019]):
                    angle = 0.19 + (0.27 if not bear else 0.68) * z
                    path.append(
                        path[-1] + q * (d * cos(angle) - i * V([1, 0, 0]) * sin(angle))
                    )
                for l, q in enumerate(path):
                    joint(s + finger + str(l + 1), q)
                tube(n + "Finger", "Seed", path, 0.009, c, 6)
            pole(
                n + "Thumb",
                "Seed",
                w + 0.017 * d + u * 0.019,
                w + d * 0.075 + u * 0.043,
                0.013,
                c,
                7,
            )
        a, t = np.meshgrid(np.linspace(0, tau, 43), np.linspace(0, 1, 37))
        z = length + (1.45 - length) * t
        w = np.interp(
            z,
            [0, 0.57, 0.884, 1.04, 1.17, 1.371, 1.45],
            [0.317, 0.241, 0.195, 0.162, 0.198, 0.221, 0.08],
        )
        wd = np.interp(
            z,
            [0, 0.721, 1.0, 1.35, 1.45],
            [0.215 + abs(stride), 0.16 + 0.43 * abs(stride), 0.142, 0.154, 0.09],
        )
        grain = (0.008 + 0.009 * (1 - t)) * np.sin(
            13 * a + 1.3 * np.sin(7 * t) + 0.39 * np.cos(17 * t - a)
        )
        if edition >= 2:
            grain += 0.009 * np.sin(a * 8 + z * 4.1) + 0.019 * np.cos(
                z * 49 + 1.379 * np.sin(a * 3)
            ) * np.exp(-(((z - 1.091) / 0.113) ** 2))
        P = np.stack(
            [
                (w + grain) * np.cos(a),
                (wd + grain) * np.sin(a) - 0.025 + 0.39 * stride * np.cos(a) * (1 - t),
                z + 0.021 * np.sin(a * 5 + 0.4) * (1 - t),
            ],
            2,
        )
        if bear and edition >= 3:
            P[:, :, 0] *= 0.785
            P[:, :, 1] *= 0.779
        hull(n + "Tunic", "Wool", P, robe)
        for j in (0, -1):
            tube(n + "Tunic", "Wool", P[j], 0.011, V(robe) * 0.69, 5)
        if edition >= 2:
            tube(n + "Tunic", "Wool", P[1], 0.008, CREAM, 5)
        for k in (-1, 0, 1):
            loop(
                n + "Belt",
                [0, -0.024, 1.031 + k * 0.017],
                0.143 if bear and edition >= 3 else 0.182,
                0.011,
                "Wool",
                (0.193, 0.093, 0.042),
                ratio=0.875,
            )
        if soldier:
            # Early imperial garment with small chain links suggested by the woven relief.
            lathe(
                n + "Tunic",
                "Wool",
                [0, -0.023, 0],
                [
                    (0.228, 0.836),
                    (0.219, 1.0),
                    (0.189, 1.05),
                    (0.245, 1.289),
                    (0.227, 1.383),
                    (0.085, 1.466),
                ],
                [0.236, 0.218, 0.202],
                36,
                stretch=(1, 0.806),
            )
            for i in range(-3, 4):
                box(
                    n + "Belt",
                    [0.041 * i, -0.194, 1.008],
                    [0.038, 0.021, 0.065],
                    "Bronze",
                    (0.494, 0.284, 0.068),
                    0.005,
                )
        if mantle is not None:
            # A half mantle gathered on one shoulder, hanging over the back.
            a, t = np.meshgrid(
                np.linspace(-0.356, pi + 0.405, 29), np.linspace(0, 1, 27)
            )
            bottom = 0.491 if soldier else 0.363
            b = 0.359 - 0.098 * t + 0.015 * np.sin(12 * a + 3.417 * t) - 0.212 * t**19
            if edition > 1:
                b += 0.042 * t + 0.024 * np.cos(4 * a + 2 * t) * np.sin(pi * t)
            r = (
                0.229
                - 0.025 * t
                + 0.018 * np.sin(9 * a + 4 * t)
                + abs(stride) * 0.729 * (1 - t)
            )
            P = np.stack(
                [
                    b * np.cos(a),
                    r * np.sin(a)
                    + 0.016
                    - 0.048 * t
                    + (0.062 * t if edition > 1 else 0),
                    bottom
                    + t * (1.452 - bottom)
                    + (0.081 * np.cos(2 * a) + 0.167 * np.sin(a * 0.93)) * (1 - t) ** 3,
                ],
                2,
            )
            if edition >= 3:
                # Put the folded mantle outside the arm envelope. The hem follows the trailing foot.
                a, t = np.meshgrid(
                    np.linspace(-0.776, pi + 0.68, 43), np.linspace(0, 1, 44)
                )
                z = 0.349 + 1.146 * t + 0.11 * np.cos(a * 2 + 0.343) * (1 - t) ** 2
                if soldier:
                    z += 0.257 * (1 - t)
                B = np.interp(
                    z,
                    [0.3, 0.84, 1.192, 1.377, 1.456, 1.495],
                    [0.374, 0.367, 0.358, 0.343, 0.286, 0.073],
                )
                D = np.interp(
                    z,
                    [0.3, 0.97, 1.169, 1.37, 1.459, 1.495],
                    [0.324 + abs(stride) * 0.97, 0.311, 0.333, 0.281, 0.21, 0.129],
                )
                plait = (
                    0.015 * np.cos(13 * a - 0.65 * t)
                    + 0.011 * np.sin(9 * a + 0.89 * np.sin(t * 4))
                    + 0.012 * np.cos(17 * a + 1.9 * t)
                ) * (1 - t**8)

                def turn(x):
                    return np.sign(x) * np.abs(x) ** 0.784

                x = (B + plait) * turn(np.cos(a))
                y = (D + plait) * turn(np.sin(a)) + 0.029 - 0.064 * t**4
                P = np.stack([x, y, z], 2)
            tag = n + "Cloak"
            hull(tag, "Wool", P, mantle)
            tube(tag, "Wool", P[0], 0.011, V(mantle) * 0.619)
            tube(tag, "Wool", P[:, -1], 0.013, V(mantle) * 0.84)
            if wind:
                pivots[tag] = ([0, 0, 1.495 if edition >= 3 else 1.409], 0, 1)
            if edition >= 2:
                for j in (1, 2):
                    tube(
                        tag, "Wool", P[j], 0.006, CREAM if j == 1 else V(mantle) * 0.337
                    )
                for j in (0, 1, 2):
                    path = [
                        [-0.239, -0.04, 1.339 + j * 0.031],
                        [-0.071, -0.193, 1.264 + j * 0.044],
                        [0.131, -0.179, 1.333 + j * 0.035],
                        [0.241, -0.073, 1.341 + j * 0.029],
                    ]
                    tube(n + "Sash", "Wool", path, 0.031, V(mantle) * (1 + j * 0.11), 9)
                ell(
                    n + "Sash",
                    [0.148, -0.199, 1.361],
                    [0.026, 0.012, 0.031],
                    "Bronze",
                    0.861,
                    0,
                    10,
                )
