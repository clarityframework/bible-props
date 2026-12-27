"""A clothed adult in local +Y. Anatomical landmarks travel with the surface."""

from kit import *

X, Y, Z = np.eye(3)
D = (-1, 1)
JOINT = {}
MOVING = {}
STYLE = {
    "ward": ("885940", "3d424a", "332824"),
    "tea": ("405562", "464044", "2f2621"),
    "wake": ("202128", "212125", "664939"),
    "rail": ("89644d", "423e3a", "251c17"),
    "chapel": ("485c49", "88755c", "c1bfb2"),
    "sedan": ("344156", "343036", "29221e"),
}


def dye(value):
    return (np.frombuffer(bytes.fromhex(value), "u1") / 255) ** 1.83


skin = V([0.631, 0.347, 0.226])


def oval(n, mat, p, r, c, k=16, m=0):
    a, b = np.meshgrid(np.linspace(0, 2 * pi, k + 1), np.linspace(-1.57073, 1.57073, k // 2 + 1))
    q = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], 2)
    add(
        n,
        mat,
        q * r,
        grid(*a.shape),
        np.stack([a * 0.087, b * 0.127], 2),
        c,
        unit(q / r).reshape(-1, 3),
        m,
        p,
    )


def span(n, mat, p, q, r, t, c, tex=0):
    p, q = V(p), V(q)
    L = np.linalg.norm(q - p)
    a, z = np.meshgrid(np.linspace(0, 2 * pi, 25), np.linspace(0, 1, 23))
    size = (r + (t - r) * z) * (1 + 0.091 * np.sin(z * pi))
    size += tex * (
        0.0043 * np.sin(17 * z + 2 * np.sin(4 * a) + a)
        + 0.0035 * np.sin(23 * z + 3 * a)
        + 0.0021 * np.cos(11 * a + z * 3)
    )
    x = np.stack([size * np.cos(a), size * np.sin(a), L * z], 2)
    add(n, mat, x, grid(*a.shape), np.stack([a * r, z * L], 2), c, rot=frame(q - p), pos=p)


def face(origin, mat, k, r, shade):
    brown = V([0.123, 0.055, 0.029])
    hair = shade

    def point(u, v, w):
        return origin + mat @ V([u, v, w])

    # Curved jaw, cheek, brow and cranium sections.
    rows = V(
        [
            [-0.118, 0.025, 0.036, 0.049],
            [-0.109, 0.051, 0.055, 0.039],
            [-0.086, 0.067, 0.079, 0.021],
            [-0.061, 0.078, 0.09, 0.009],
            [-0.032, 0.087, 0.098, 0.001],
            [-0.004, 0.089, 0.101, -0.004],
            [0.017, 0.09, 0.103, -0.003],
            [0.052, 0.09, 0.1, -0.005],
            [0.077, 0.083, 0.089, -0.012],
            [0.099, 0.065, 0.071, -0.018],
            [0.12, 0.033, 0.038, -0.017],
            [0.125, 0.0006, 0.001, -0.01],
        ]
    )
    z, w, d, y = rows.T
    a = np.linspace(0, pi * 2, 49)
    xx = w[:, None] * np.cos(a)
    yy = y[:, None] + d[:, None] * np.sin(a)
    zz = np.broadcast_to(z[:, None], xx.shape)
    h = np.stack((xx, yy, zz), 2)
    add("Head", "Face", h, grid(*xx.shape), h[:, :, :2], skin, rot=mat, pos=origin)
    for s in D:
        oval(
            "Head", "Face", point(s * 0.087, -0.012, -0.032), [0.016, 0.023, 0.034], skin * 0.89, 14, mat
        )
        oval("Head", "Face", point(s * 0.1, -0.007, -0.033), [0.004, 0.012, 0.02], skin * 0.56, 12, mat)
        brow = []
        lid = []
        for t in np.linspace(0, 1, 8):
            j = 0.014 + 0.041 * t
            v = 0.097 - 0.202 * j - 0.009 * t * t
            brow.append(point(s * j, v + 0.002, 0.004 + 0.005 * sin(t * pi)))
            lid.append(point(s * j, v, -0.012 - 0.004 * sin(t * pi)))
        tube("Head", "Face", brow, 0.0037, hair, 7)
        tube("Head", "Face", lid, 0.00191, brown, 6)
        if k == "chapel":
            ring(
                "Head", "Steel", point(s * 0.036, 0.094, -0.015), 0.03, brass, 0.0018, mat @ axis(pi / 2)
            )
            tube(
                "Head",
                "Steel",
                [
                    point(s * 0.065, 0.092, -0.013),
                    point(s * 0.095, 0.028, -0.005),
                    point(s * 0.094, -0.02, 0.004),
                ],
                0.0022,
                ink,
                6,
            )
    oval(
        "Head", "Face", point(0, 0.103, -0.025), [0.013, 0.017, 0.029], skin * 0.974, 12, mat @ axis(0.39)
    )
    oval("Head", "Face", point(0, 0.111, -0.042), [0.018, 0.013, 0.01], skin, 14, mat)
    tube(
        "Head",
        "Face",
        [point(-0.024, 0.095, -0.066), point(0, 0.101, -0.064), point(0.024, 0.095, -0.066)],
        0.0028,
        brown,
        6,
    )

    def hood(a, v):
        phi = (-0.518 + 1.023 * np.sin(a)) * (1 - v) + v * 1.568
        expand = 0.009 if k in ("chapel", "sedan") else 0.0
        return np.stack(
            [
                (0.098 + expand) * np.cos(a) * np.cos(phi),
                (0.115 + expand) * np.sin(a) * np.cos(phi) - 0.012,
                (0.139 + expand) * np.sin(phi),
            ],
            -1,
        )

    a, b = np.meshgrid(np.linspace(0, 2 * pi, 69), np.linspace(0, 1, 19))
    h = hood(a, b)
    add("Head", "Knit", h, grid(*a.shape), np.stack([0.097 * a, 0.15 * b], 2), hair, rot=mat, pos=origin)
    if r >= 3:
        for i in range(4):
            y = -0.034 - i * 0.012
            oval(
                "Head",
                "Knit",
                point(0.0, y, 0.059),
                [0.091, 0.063, 0.073],
                hair * (0.72 + 0.061 * i),
                18,
                mat,
            )
    if k == "rail":
        oval("Head", "Knit", point(-0.018, -0.122, 0.011), [0.082, 0.079, 0.085], hair, 24, mat)
        ring("Head", "Knit", point(-0.017, -0.128, 0.012), 0.079, umber, 0.005, mat @ axis(pi / 2))
    if r:
        for j in range(123):
            aa = j * 2.398
            v = np.linspace(-0.046, 0.949, 15)
            line = hood(aa + 0.518 * v, v)
            line *= 1.018 + 0.018 * sin(8 * aa)
            tube(
                "Head",
                "Knit",
                origin + line @ mat.T,
                0.0014 + 0.00063 * sin(7 * aa),
                hair * (1 + 0.387 * cos(aa * 13)),
                5,
            )


def palm(side, n, p, direction, up, roundno):
    f = unit(direction)
    t = unit(np.cross(f, up))
    u = np.cross(t, f)
    m = V([t, f, u]).T
    oval("Hand surface", "Hand", p + f * 0.045, [0.044, 0.058, 0.019], skin, 20, m)
    JOINT[n + "Hand"] = p
    for j, (tag, span_) in enumerate(
        zip(("Index", "Middle", "Ring", "Pinky"), (0.074, 0.082, 0.075, 0.058))
    ):
        k = (j - 1.5) * 0.0192 * (-side)
        v = p + f * (0.084 - 0.003 * abs(j - 1.5)) + k * t
        radius = 0.0095 - 0.00059 * max(0, j - 1)
        for i, (l, a) in enumerate(zip((0.442, 0.327, 0.231), (0.045, 0.27, 0.511))):
            JOINT[n + tag + str(i + 1)] = v
            w = v + span_ * l * unit(f * cos(a) - u * sin(a) + k * t * 2.92)
            pole("Hand surface", "Hand", v, w, radius, skin, 12, radius * 0.963)
            oval("Hand surface", "Hand", w, [radius] * 3, skin, 12)
            if i == 2 and roundno:
                oval(
                    "Hand surface",
                    "Hand",
                    w - 0.005 * f + 0.008 * u,
                    [radius * 0.649, 0.007, 0.0017],
                    skin * [1.1, 1.11, 1.25],
                    10,
                    m @ axis(-0.4),
                )
            v = w
            radius *= 0.932
        JOINT[n + tag + "4"] = v
    a = p + 0.033 * f + side * 0.026 * t
    b = a + 0.037 * f + side * 0.028 * t - u * 0.008
    c = b + 0.031 * f - side * 0.001 * t - u * 0.016
    for j, (l, h) in enumerate([(a, b), (b, c)]):
        pole("Hand surface", "Hand", l, h, 0.016 - j * 0.004, skin, 12, 0.013 - j * 0.003)
        oval("Hand surface", "Hand", h, [0.013 - j * 0.002] * 3, skin, 14)


def actor(k, location, angle, level):
    coat, denim, hair = map(dye, STYLE[k])
    joint = JOINT
    joint.clear()
    MOVING.clear()
    root = V(location)
    car = k == "sedan"
    clean = k == "chapel"
    seated = k not in ("wake", "chapel")
    z = 0.596 if car else 0.548 if seated else 0.958
    floor = 0.2445 if car else 0
    pitch = {"ward": 0.287, "tea": 0.11, "wake": -0.015, "rail": 0.049, "chapel": 0.265, "sedan": 0.097}[
        k
    ]
    shift = 0.438 if not car else 0.37
    H = 0.402 if car else 0.465
    n = V([0.0, 0.0, z])
    joint["Hips"] = n
    shoulder = n + V([0, pitch * H, H])
    with at(root, angle):
        for side in D:
            # Looking towards +Y, anatomical left is -X.
            label = "Right" if side == 1 else "Left"
            hip = n + side * 0.091 * X
            knee = V(
                [
                    side * (0.103 if car else 0.127),
                    shift if seated else 0.045,
                    0.558 if car else 0.532 if seated else 0.503,
                ]
            )
            ankle = V(
                [
                    side * (0.109 if car else 0.141),
                    (0.486 if car else 0.47) if seated else -0.009 + side * 0.04,
                    floor + 0.093,
                ]
            )
            joint[label + "Thigh"] = hip
            joint[label + "Knee"] = knee
            joint[label + "Foot"] = ankle
            joint[label + "Toe"] = ankle + 0.155 * Y - 0.061 * Z
            span("Trousers", "Coat", hip, knee, 0.09, 0.073, denim, level > 0.5)
            oval("Trousers", "Coat", knee, [0.074, 0.075, 0.078], denim, 21)
            span("Trousers", "Coat", knee, ankle, 0.073, 0.059, denim, level > 0)
            shoe = ankle + 0.054 * Y - 0.047 * Z
            oval("Shoes", "Ink", shoe, [0.064, 0.148, 0.046], V(ink) * 0.64, 24)
            oval("Shoes", "Ink", shoe - 0.028 * Z, [0.066, 0.149, 0.018], V(ink) * 0.39, 24)
            oval("Shoes", "Ink", ankle - 0.009 * Z, [0.061, 0.072, 0.065], V(ink) * 0.7, 16)
        oval("Trousers", "Coat", n, [0.191, 0.141, 0.101 if not car else 0.091], denim, 26)
        # Shaped knit jacket with shoulder cap and asymmetric bunching at the waist.
        a, v = np.meshgrid(np.linspace(0, 2 * pi, 69), np.linspace(0, 1, 46))
        w = np.interp(
            v, [0, 0.13, 0.43, 0.68, 0.859, 0.938, 1], [0.184, 0.199, 0.179, 0.205, 0.224, 0.189, 0.073]
        )
        d = np.interp(v, [0, 0.166, 0.633, 0.86, 1], [0.115, 0.144, 0.154, 0.139, 0.074])
        cr = 0.0049 * np.cos(11 * a + v * 2.4) + 0.0057 * np.sin(21 * v + 1.7 * np.sin(a * 4.0))
        if level >= 1:
            cr += 0.013 * np.sin(44 * v + 4 * np.cos(3 * a)) * (1 - v) ** 2 + 0.0055 * np.sin(
                9 * a - 7 * v
            )
        w += cr
        d += cr
        rise = v * (H + 0.097) - 0.065
        p = np.stack([w * np.cos(a), d * np.sin(a) + pitch * rise, z + rise], 2)
        add("Jacket coat", "Knit", p, grid(*a.shape), np.stack([a * 0.165, v * 0.529], 2), coat)
        for line in (p[:, 17], p[-2], p[2]):
            tube("Jacket coat", "Coat", line, 0.0041, coat * 0.484, 7)
        collar = shoulder + 0.036 * Z
        span("Neck", "Face", shoulder - 0.019 * Z, collar + [0, 0.041, 0.098], 0.061, 0.06, skin)
        tilt = {
            "ward": -0.731,
            "rail": -0.023,
            "chapel": -0.488,
            "sedan": -0.617,
            "tea": -0.327,
            "wake": -0.163,
        }[k]
        glance = {"ward": 0.238, "rail": 1.073, "chapel": 0.165, "sedan": -0.168}.get(k, 0)
        head = collar + V(
            [
                0,
                0.093 if k in ("ward", "chapel", "sedan") else 0.036,
                0.103 if k in ("ward", "sedan") else 0.143,
            ]
        )
        face(head, spin(glance) @ axis(tilt) @ roll(0.124 if k == "ward" else 0.022), k, level, hair)
        if k == "rail":
            oval("Scarf", "Knit", collar, [0.175, 0.171, 0.087], wine, 26)
            for i in range(4):
                line = V(
                    [
                        [0.16 * cos(a), 0.153 * sin(a), 0.014 * i + 0.014 * sin(2 * a)]
                        for a in np.linspace(0, 2 * pi, 52)
                    ]
                )
                tube("Scarf", "Knit", collar + line, 0.021, V(wine) * (0.69 + 0.1 * i), 11)
        for s in D:
            label = "Right" if s == 1 else "Left"
            b = shoulder + V([s * 0.187, 0, -0.047])
            e = V([s * 0.228, 0.089, z + 0.121])
            w = V([s * 0.122, 0.321, z + 0.151])
            if k == "sedan":
                e = V([s * 0.184, 0.065, 0.739])
                w = V([s * 0.032, 0.255, 0.894])
            if k == "tea":
                e = V([s * 0.213, 0.097, 0.792])
                w = V([s * 0.176, 0.351, 0.799])
            if k == "rail":
                e = V([s * 0.221, 0.058, 0.705])
                w = V([s * 0.124, 0.298, 0.651])
            if k == "ward":
                e = V([s * 0.236, 0.14, 0.719])
                w = V([s * 0.122, 0.361, 0.684])
            if k == "wake":
                e = V([s * 0.209, 0.031, 1.108])
                w = V([s * 0.206, 0.101, 0.837])
            if clean:
                e = V([s * 0.235, 0.206, 1.096])
                w = V([s * 0.174, 0.408, 0.994])
            joint[label + "UpperArm"] = b
            joint[label + "Elbow"] = e
            oval("Sleeve", "Knit", b, [0.08, 0.084, 0.081], coat, 20)
            span("Sleeve", "Knit", b, e, 0.079, 0.064, coat, level > 0)
            oval("Sleeve", "Knit", e, [0.065] * 3, coat, 18)
            f = unit(w - e)
            span("Sleeve", "Knit", e, w - 0.021 * f, 0.064, 0.044, coat, level > 0)
            span("Sleeve", "Knit", w - 0.044 * f, w - 0.005 * f, 0.049, 0.04, coat * 0.766)
            oval("Hand surface", "Hand", w + 0.002 * f, [0.029, 0.024, 0.055], skin, 18, frame(f))
            u = X * s if k in ("wake", "sedan") else Z
            aim = V([-0.049 * s, 0.244, 1]) if car else f
            if clean:
                aim = unit(f + 0.221 * Z)
            if k == "wake":
                aim = unit(f + 0.149 * Y)
            palm(s, label, w, aim, u, level)
        if k == "chapel":
            oval("Jacket coat", "Knit", n + 0.054 * Z, [0.193, 0.146, 0.102], coat, 22)
        if level >= 3:
            for i in range(2):
                v = p[-3 - i * 2]
                tube("Jacket coat", "Knit", v, 0.008, coat * 0.62, 8)
            if clean:
                for i in range(4):
                    oval(
                        "Jacket coat",
                        "Oak",
                        p[9 + i * 6, 17] + Y * 0.003,
                        [0.008, 0.006, 0.008],
                        umber,
                        10,
                    )
        if k == "ward":
            t, a = np.meshgrid(np.linspace(-1, 1, 55), np.linspace(-0.04, 1, 48))
            over = np.clip((a - 0.529) * 2.124, 0, 1)
            fy = np.minimum(a, 0.53) + 0.042 * over + 0.011 * np.sin(11 * t + 0.31 * a)
            fz = (
                0.647
                - 0.481 * over
                - 0.047 * t**6
                - 0.018 * np.exp(-14 * t * t)
                + 0.011 * np.cos(13 * t + 5 * a)
            )
            if level:
                fz += 0.006 * np.sin(22 * t + 3 * a) + 0.004 * np.cos(31 * a + t * 4)
            if level >= 3:
                fz += 0.009 * np.cos(18 * t + 2 * a) * over + 0.018 * np.cos(10 * t - 3 * a) * np.exp(
                    -100 * (a - 0.116) ** 2
                )
                fy += 0.021 * np.sin(11 * t + 3 * a) * over
            q = np.stack([t * (0.241 + 0.033 * a), fy, fz], 2)
            fabric("Blanket", q, "Cotton", V([0.371, 0.55, 0.557]), 1, 0.004, ([-2, -3, -7], ivory))
    for key, val in joint.items():
        joint[key] = spin(angle) @ V(val) + root
    return joint.copy()
