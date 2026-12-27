"""Small scale clothed figures. Local +X is forward, +Y is left."""

from forms import *
from functools import lru_cache

PALETTE = V(
    [
        [0.043, 0.142, 0.163],
        [0.204, 0.046, 0.031],
        [0.265, 0.129, 0.057],
        [0.089, 0.129, 0.06],
        [0.302, 0.199, 0.13],
        [0.063, 0.086, 0.123],
        [0.432, 0.237, 0.083],
        [0.476, 0.396, 0.313],
        [0.187, 0.078, 0.09],
        [0.071, 0.176, 0.168],
    ]
)
HAIR = V(
    [
        [0.029, 0.014, 0.009],
        [0.061, 0.029, 0.011],
        [0.085, 0.051, 0.027],
        [0.032, 0.022, 0.019],
        [0.261, 0.217, 0.161],
    ]
)
WHITE = V([0.88, 0.836, 0.702])
INK = V([0.026, 0.023, 0.027])


def rings(s, n, rows, col, f=0.025, lean=0, count=24, k=CLOTH):
    h, x, rx, ry = V(rows).T
    a, z = np.meshgrid(lin(0, 2 * pi, count), h)
    ripple = 1 + f * (sin(9 * a + z * 0.48) + 0.618 * sin(7 * a + 0.63 - z * 1.4))
    X0 = x[:, None] + rx[:, None] * ripple * cos(a)
    p = xyz(X0, ry[:, None] * ripple * sin(a), z + lean * cos(a))
    shade = (0.944 + 0.066 * sin(9 * a + z * 0.48))[..., None]
    s.grid(n, k, p, a * 0.153, z, col * shade)


def rope(s, n, a, b, w, c, k=CLOTH):
    s.bar(n, a, b, w, c, k, 7)


def path(s, n, ps, w, c, k=CLOTH):
    for a, b in zip(ps, ps[1:]):
        rope(s, n, V(a), V(b), w, c, k)


@lru_cache(None)
def figure(style, action, pose, female, j, era):
    s = Model(62 + j)
    n = "shape"
    skin = V(
        [
            [0.451, 0.211, 0.117],
            [0.289, 0.126, 0.064],
            [0.566, 0.298, 0.165],
            [0.219, 0.086, 0.04],
            [0.488, 0.255, 0.136],
            [0.365, 0.161, 0.08],
        ]
    )[j % 6]
    hair = HAIR[j % len(HAIR)]
    robe = PALETTE[j % 10].copy()
    mantle = WHITE * (0.766 if j % 3 else 0.51) if j % 4 else PALETTE[(j + 3) % 10]
    shoe = V([0.047, 0.022, 0.014])
    special = style in ["minister", "priest", "monk", "reader"]
    modern = era == "modern"
    if modern:
        robe = robe * V([0.59, 0.724, 0.884])
    if style in ("alb", "bride", "priest"):
        robe = WHITE
    if style == "disciple":
        robe = WHITE * 0.78
        mantle = red
    if style == "groom":
        robe = INK if modern else PALETTE[0]
    if style == "minister":
        robe = INK
    if style == "monk":
        robe = V([0.07, 0.04, 0.024])
    veil = (female and not modern) or style == "bride"
    suit = modern and not female and style not in ("alb", "priest", "minister")
    dress = not suit
    seated = pose == "sit"
    kneel = pose == "kneel"
    lie = pose == "recline"
    origin = 0.944 if pose == "stand" else (0.545 if seated else (0.511 if kneel else 0.249))

    def oval(o, dim, c, size=10, k=CLOTH):
        s.ball(n, o, dim, c, size, k)

    if pose == "stand":
        for u in (-1, 1):
            y = u * 0.106
            oval([0.042, y, 0.045], [0.138, 0.053, 0.044], shoe, 12)
            s.bar(
                n,
                [0.003, y, 0.047],
                [0, y * 0.73, 0.823 if dress else 0.955],
                0.056 if dress else 0.073,
                robe * 0.896,
                CLOTH,
                11,
                0.09,
            )
        if dress:
            rings(
                s,
                n,
                [
                    (0.102, 0.018, 0.174, 0.219),
                    (0.136, 0.018, 0.171, 0.217),
                    (0.42, 0.013, 0.15, 0.186),
                    (0.831, 0, 0.144, 0.176),
                    (0.961, 0, 0.129, 0.173),
                ],
                robe,
                0.057,
                count=32,
            )
            rings(
                s,
                n,
                [(0.13, 0.018, 0.176, 0.222), (0.149, 0.018, 0.174, 0.221)],
                robe * 0.489,
                0.057,
                count=32,
            )
    elif seated:
        for u in (-1, 1):
            y = u * 0.096
            oval([0.427, y, 0.045], [0.128, 0.058, 0.044], shoe)
            s.bar(n, [0.393, y, 0.06], [0.365, y, 0.51], 0.062, robe, CLOTH, 10, 0.087)
            s.bar(n, [0.365, y, 0.527], [0, y, 0.544], 0.085, robe, CLOTH, 10, 0.098)
            oval([0.35, y, 0.513], [0.089, 0.087, 0.096], robe)
        rings(
            s,
            n,
            [
                (0.441, 0.081, 0.119, 0.126),
                (0.46, 0.135, 0.249, 0.168),
                (0.582, 0.133, 0.282, 0.185),
                (0.653, 0.052, 0.151, 0.179),
                (0.691, 0, 0.113, 0.149),
            ],
            robe,
        )
        if dress:
            rings(
                s,
                n,
                [
                    (0.105, 0.376, 0.121, 0.201),
                    (0.207, 0.362, 0.121, 0.194),
                    (0.447, 0.364, 0.132, 0.191),
                    (0.555, 0.303, 0.165, 0.182),
                    (0.621, 0.222, 0.149, 0.158),
                ],
                robe,
                0.044,
            )
    elif kneel:
        for u in (-1, 1):
            y = u * 0.11
            oval([-0.38, y, 0.069], [0.112, 0.057, 0.068], shoe)
            s.bar(n, [-0.378, y, 0.084], [0.064, y, 0.102], 0.063, robe, CLOTH, 10, 0.095)
            oval([0.063, y, 0.098], [0.102, 0.093, 0.097], robe)
            s.bar(n, [0.055, y, 0.102], [0, y, 0.56], 0.093, robe, CLOTH, 10, 0.103)
        if dress:
            rings(
                s,
                n,
                [
                    (0.002, -0.082, 0.282, 0.238),
                    (0.079, -0.087, 0.284, 0.226),
                    (0.311, -0.047, 0.21, 0.192),
                    (0.59, 0.004, 0.139, 0.172),
                ],
                robe,
                0.034,
            )
    else:
        # Left side supported by a bolster on the low couch. Legs away from the food.
        for u in (-1, 1):
            p = V([-0.89 + 0.072 * u, u * 0.071, 0.125])
            oval(p, [0.147, 0.054, 0.059], shoe)
            s.bar(n, p, [0, 0.088 * u, 0.243], 0.061, robe, CLOTH, 9, 0.121)
        oval([-0.412, 0, 0.21], [0.489, 0.203, 0.14], robe, 14)
        oval([-0.089, 0, 0.239], [0.211, 0.2, 0.149], robe)
    # A tilted torso for reclining, otherwise a slight bow of the head.
    root = V([0.0, 0.0, origin])
    pitch = 0.828 if lie else (0.138 if kneel else (0.074 if seated else 0.018))
    rot = V([[cos(pitch), 0, -sin(pitch)], [0, 1, 0], [sin(pitch), 0, cos(pitch)]])
    t = Model(j + 111)

    def ell(o, dim, c, r=10):
        t.ball(n, o, dim, c, r, CLOTH)

    a = 0.933 if female else 1.0
    rings(
        t,
        n,
        [
            (-0.072, 0, 0.138, 0.18 * a),
            (0.03, 0, 0.146, 0.173 * a),
            (0.116, 0, 0.121, 0.155 * a),
            (0.294, 0.014, 0.138, 0.181 * a),
            (0.396, 0.002, 0.104, 0.201 * a),
            (0.441, 0, 0.081, 0.124),
            (0.468, 0, 0.071, 0.084),
        ],
        robe,
        0.04,
        count=32,
    )
    if not special and not suit:
        rings(t, n, [(0.086, 0, 0.149, 0.182 * a), (0.117, 0, 0.146, 0.18 * a)], robe * 0.39, 0.015)
    if style == "monk":
        rings(
            t,
            n,
            [(0.306, -0.03, 0.168, 0.221), (0.398, -0.032, 0.147, 0.236), (0.482, -0.04, 0.132, 0.141)],
            robe * 0.59,
            0.051,
        )
        rings(t, n, [(0.088, 0, 0.135, 0.17), (0.102, 0, 0.134, 0.17)], stone, 0.016)
    if style == "priest":
        for u in (-1, 1):
            for i in range(2):
                y = u * (0.063 + 0.034 * i)
                x = 0.141 if not i else 0.023
                if not i:
                    t.brick(n, [x, y, 0.209], [0.028, 0.081, 0.442], red, CLOTH)
                    t.brick(n, [0.156, y, 0.057], [0.005, 0.082, 0.014], gold, GOLD)
            path(
                t,
                n,
                [
                    [0.144, u * 0.058, 0.411],
                    [0.047, u * 0.106, 0.438],
                    [-0.093, u * 0.087, 0.417],
                    [-0.148, u * 0.064, 0.113],
                ],
                0.04,
                red,
            )
    elif suit or style == "minister":
        t.brick(n, [0.111, 0, 0.362], [0.022, 0.081, 0.113], WHITE, CLOTH)
        if style != "minister":
            path(t, n, [[0.121, 0, 0.416], [0.148, 0, 0.345], [0.168, 0, 0.24]], 0.017, red)
        for u in (-1, 1):
            path(
                t,
                n,
                [[0.054, u * 0.103, 0.434], [0.14, u * 0.081, 0.355], [0.157, 0, 0.236]],
                0.023,
                robe * 0.684,
            )
    elif not modern and style != "monk":
        rings(
            t,
            n,
            [
                (0.214, 0.008, 0.18, 0.213),
                (0.293, 0.008, 0.183, 0.217),
                (0.397, 0.005, 0.158, 0.228),
                (0.454, 0.003, 0.119, 0.18),
                (0.471, 0, 0.071, 0.092),
            ],
            mantle,
            0.022,
            -0.013,
            count=32,
        )
        rings(
            t,
            n,
            [(0.221, 0.008, 0.183, 0.217), (0.236, 0.008, 0.184, 0.219)],
            mantle * 0.521,
            0.022,
            -0.013,
            count=32,
        )
    t.bar(n, [0, 0, 0.411], [0.013, 0, 0.559], 0.061, skin, CLOTH, 12, 0.059)
    # Head, eyes, brows, lips and hair are built around a jaw-to-crown contour.
    h = Model(j + 48)
    rings(
        h,
        n,
        [
            (0.482, 0.069, 0.024, 0.028),
            (0.51, 0.038, 0.075, 0.065),
            (0.55, 0.029, 0.091, 0.079),
            (0.607, 0.025, 0.102, 0.09),
            (0.663, 0.016, 0.105, 0.092),
            (0.71, 0.018, 0.086, 0.077),
            (0.741, 0.013, 0.052, 0.05),
            (0.747, 0.013, 0.002, 0.002),
        ],
        skin,
        0.002,
        count=18,
    )
    for u in (-1, 1):

        def mark(p, d, c, i=8):
            h.ball(n, p, d, c, i, CLOTH)

        mark([0.004, u * 0.089, 0.582], [0.021, 0.014, 0.036], skin)
        mark([0.121, u * 0.033, 0.596], [0.0051, 0.012, 0.0038], void * 0.494)
        mark([0.116, u * 0.034, 0.616], [0.005, 0.018, 0.004], hair)
    mark([0.126, 0, 0.573], [0.018, 0.014, 0.028], skin * 0.926)
    mark([0.119, 0, 0.536], [0.006, 0.022, 0.0034], skin * V([0.6, 0.36, 0.28]))
    if not female and style != "child" and (era != "modern" and j % 4 != 2 or j % 6 == 1):
        rings(
            h,
            n,
            [
                (0.444, 0.063, 0.026, 0.024),
                (0.49, 0.05, 0.072, 0.071),
                (0.529, 0.03, 0.087, 0.079),
                (0.57, 0.013, 0.085, 0.09),
            ],
            hair,
            0.043,
            -0.012,
        )
    rings(
        h,
        n,
        [
            (0.56, -0.045, 0.064, 0.087),
            (0.618, -0.011, 0.108, 0.1),
            (0.67, 0.011, 0.12, 0.102),
            (0.717, 0.013, 0.106, 0.095),
            (0.751, 0.012, 0.065, 0.056),
            (0.764, 0.009, 0.002, 0.002),
        ],
        hair,
        0.024,
        0.02,
    )
    if female:
        mark([-0.074, 0.0, 0.628], [0.081, 0.091, 0.109], hair, 12)
    if veil:
        mat = WHITE if style == "bride" else mantle * 0.866
        rings(
            h,
            n,
            [
                (0.648, 0, 0.13, 0.122),
                (0.697, 0, 0.126, 0.117),
                (0.753, -0.016, 0.084, 0.078),
                (0.768, -0.026, 0.002, 0.002),
            ],
            mat,
            0.025,
        )
        ang, ht = np.meshgrid(lin(0.881, 2 * pi - 0.881, 23), [0.247, 0.431, 0.562, 0.69])
        R = V([0.247, 0.221, 0.141, 0.126])[:, None] * (1 + 0.06 * cos(12 * ang))
        h.grid(n, CLOTH, xyz(R * cos(ang) - 0.063 * (0.69 - ht) * 4, R * sin(ang), ht), ang * 0.1, ht, mat)
        if style == "bride":
            h.band(n, [0, 0, 0], 0.128, 0.694, 0.016, gold, GOLD, 24)
    if not veil:
        for i in range(13):
            ang = 1.64 + 0.239 * i
            mark(
                [-0.013 + 0.067 * cos(ang), 0.076 * sin(ang), 0.594 + 0.057 * abs(sin(ang))],
                [0.041, 0.029, 0.047],
                hair * (0.836 + 0.157 * cos(i * 3)),
                8,
            )
    if style == "minister" and era == "modern":
        t.brick(n, [0.065, 0, 0.469], [0.018, 0.073, 0.037], WHITE, CLOTH)
    for _, k, v, f, _ in h.items():
        shift = (j % 3 - 1) * 0.063
        v[:, :3] = (v[:, :3] - [0, 0, 0.49]) @ yaw(shift) + [0.012, 0, 0.49]
        v[:, 3:6] = v[:, 3:6] @ yaw(shift)
        t.add(n, k, (v, f))
    for _, k, v, f, _ in t.items():
        v[:, :3] = v[:, :3] @ rot + root
        v[:, 3:6] = v[:, 3:6] @ rot
        s.add(n, k, (v, f))
    for u in (-1, 1):
        shoulder = root + V([0, 0.194 * a * u, 0.385]) @ rot
        elbow = root + V([0.056, 0.232 * u, 0.111]) @ rot
        hand = root + V([0.216, 0.051 * u, 0.212]) @ rot
        if action in ("bless", "offer", "read"):
            elbow = root + [0.145, 0.221 * u, 0.227]
            hand = root + [
                0.436,
                0.122 * u,
                0.473 if action == "bless" else 0.292 if action == "read" and not seated else 0.146,
            ]
            if action == "bless" and u == -1:
                hand = root + [0.231, -0.069, 0.067]
        if action == "fold":
            hand = root + [0.211, 0.039 * u, 0.074]
        if action == "prayer":
            hand = root + [0.219, 0.03 * u, 0.341]
        if lie:
            elbow = root + [0.133, 0.241 * u, -0.132 if u == 1 else 0.029]
            hand = root + ([0.457, 0.159, -0.153] if u == 1 else [0.493, -0.031, 0.146])
        cloth = robe * 0.918
        s.bar(n, shoulder, elbow, 0.095, cloth, CLOTH, 11, 0.078)
        oval(shoulder, [0.088, 0.081, 0.098], cloth)
        oval(elbow, [0.081, 0.078, 0.08], cloth)
        wrist = hand + 0.179 * (elbow - hand)
        s.bar(n, elbow, wrist, 0.079, cloth, CLOTH, 11, 0.066)
        s.bar(n, wrist + 0.116 * (elbow - wrist), wrist, 0.071, robe * 0.594, CLOTH, 11)
        s.bar(n, wrist, hand, 0.039, skin, CLOTH, 10, 0.035)
        oval(hand, [0.06, 0.028, 0.06 if action == "prayer" else 0.03], skin)
        oval(hand + [0.001, -0.024 * u, 0.025], [0.031, 0.012, 0.015], skin, 8)
        if action != "prayer":
            for finger in range(4):
                base = hand + [0.032, (finger - 1.5) * 0.0124, 0.002]
                end = base + [0.042 - 0.006 * abs(finger - 1.1), 0.001, -0.009]
                s.bar(n, base, end, 0.007, skin, CLOTH, 6, 0.0058)
    return [(k, v, f) for _, k, v, f, _ in s.items()]


def outfit(scene, row, era):
    key = row["id"]
    for k, v, f in figure(
        row["style"], row["action"], row["pose"], row["group"] == "woman", row["tone"], era
    ):
        scene.add(key, k, (v, f))
    scene.at(key, row["base"], np.radians(row["yaw_deg"]), row["scale"])
