"""Tailored silhouettes. Coordinates for the table pair are a measured pose, in metres."""

from mesh import *

offer = json.loads((ROOT / "src/offer.json").read_text())
dyes = ["92704e", "e5d6b2", "967045", "874433", "537870", "bca781", "e1cba6", "773c34", "eddfc2"]


def person(s, p, yaw, h=1.70, style=0, act="still", seated=False, veil=False, gaze=0, pace=0, pair=None):
    p = V(p, dtype=float)
    M = T(np.radians(yaw - 90))
    u = h / 1.70
    idx = len(s.figures)
    label = str(idx)
    s.figures.append(
        dict(
            id=idx,
            base=p,
            yaw_deg=yaw,
            height_m=h,
            style=style,
            act=act,
            veil=veil,
            gaze_deg=gaze,
            pose="sit" if seated else "stand",
        )
    )
    if seated:
        s.seat.append([*p[:2], p[2] + 0.44, yaw])
    else:
        s.stand.append([*p[:2], yaw])

    def P(x, y, z):
        return p + V([x * u, y * u, z * u]) @ M

    def joint(n, q, m=False):
        s.joints.append((n + "_" + label if n == "hips" else label + "_" + n, q, m))

    body = "body_" + label
    robe = "robe_" + label
    hair = "hair_" + label
    skin = ["ae6744", "c17d57", "965636", "b27453", "cd9163", "8a5138"][(idx + s.i) % 6]
    locks = "91867a" if style in (5, 6) else ["32211b", "2c211b", "533527"][idx % 3]
    c = dyes[style]
    b = ["623e2f", "743745", "6b3926", "c89853", "d6b784", "51483d", "7b3636", "b38b45", "c3a76e"][style]
    base = 0.545 if seated else 0.905 * u
    hip = p + base * Z
    collar = hip + (0.53 * Z + 0.027 * Y @ M) * u
    pelvis = hip
    shoulders = [collar + (d * 0.19 * X - 0.052 * Z) @ M * u for d in (1, -1)]
    if pair is not None:
        a = V(offer["pose"][pair]) + [0, 1.312, 0]
        pelvis = a[0]
        collar = a[1]
        shoulders = a[7:9]
    joint("hips", pelvis)
    legs = []
    for l, d in enumerate((1, -1)):
        side = "right_" if d == 1 else "left_"
        start = hip + 0.105 * d * X @ M * u
        q = d * pace
        knee = P(0.108 * d, (0.375 if seated else 0.033 + 0.52 * q), 0.47)
        ankle = P(0.118 * d, 0.407 if seated else q, 0.074)
        toe = P(0.124 * d, 0.553 if seated else q + 0.154, 0.037)
        if seated:
            knee[2] = p[2] + 0.535
        if pair is not None:
            knee, ankle, toe = a[9 + l], a[11 + l], a[13 + l]
        legs.append((knee, ankle))
        for name, pt in zip(["leg", "knee", "foot", "toe"], [start, knee, ankle, toe]):
            joint(side + name, pt)
        s.rod(body, 4, skin, knee, ankle, 0.062 * u, 0.037 * u)
        s.egg(body, 4, skin, (toe + ankle) * 0.5, [0.051 * u, 0.129 * u, 0.041 * u], 16, M)
        if act != "water":
            s.egg(
                "sandal_" + label,
                1,
                "583827",
                (toe + ankle) * 0.5 + Z * (p[2] + 0.017 - (toe[2] + ankle[2]) * 0.5),
                [0.057 * u, 0.141 * u, 0.017],
                18,
                M,
            )
            for f in (0.33, 0.79):
                s.egg(
                    "sandal_" + label,
                    1,
                    "68452e",
                    ankle * (1 - f) + toe * f + 0.012 * Z,
                    [0.055 * u, 0.014 * u, 0.037 * u],
                    12,
                    M,
                )
        else:
            s.egg(body, 4, skin, (toe + ankle) * 0.5 - 0.013 * Z, [0.052 * u, 0.121 * u, 0.042 * u], 14, M)
    sh = pelvis

    def cloth(pts, color, name=robe, depth=0.08):
        n = 72
        x, y, th = circle(n).T
        w = []
        for o, width, deep, fac in pts:
            r = 1 + fac * depth * (1.73 if s.v >= 2 else 1) * (
                0.6 * sin(10 * th + o[2] * 3 + idx)
                + 0.4 * sin(17 * th + o[2] * 2)
                + 0.5 * sin(6 * th - o[2] * 3)
            )
            w.append(o + np.c_[width * x * r, deep * y * r, np.zeros(n)] @ M * u)
        s.tube(name, 3, color, V(w))

    if seated:
        k = sum(j[0] for j in legs) * 0.5
        ank = sum(j[1] for j in legs) * 0.5
        cloth(
            [
                (ank + 0.049 * Z, 0.216, 0.142, 1.2),
                (ank + 0.14 * Z, 0.224, 0.135, 1.3),
                (k - 0.07 * Z, 0.202, 0.119, 0.72),
                (k + 0.018 * Z, 0.193, 0.105, 0.48),
                (k + 0.083 * Z, 0.166, 0.066, 0.15),
            ],
            c,
        )
        s.egg(robe, 3, c, (hip + k) / 2, [0.218 * u, np.linalg.norm(k - hip) * 0.5 + 0.108, 0.106], 22, M)
        bottom = [(hip - 0.10 * Z, 0.163, 0.125, 0.2), (hip, 0.187, 0.153, 0.52)]
        s.block("stool", 1, "65432e", p + 0.403 * Z, [0.526, 0.433, 0.074], 0.014, M)
        for d in (-1, 1):
            for e in (-1, 1):
                q = p + V([d * 0.209, e * 0.165, 0]) @ M
                s.turn(
                    "stool",
                    1,
                    "674632",
                    q,
                    [
                        (0, 0.03),
                        (0.055, 0.041),
                        (0.068, 0.028),
                        (0.32, 0.028),
                        (0.33, 0.044),
                        (0.37, 0.042),
                    ],
                    12,
                )
    else:
        hem = (
            [0.414, 0.107, 0.422, 0.285, 0.097, 0.099, 0.101, 0.135, 0.115][style]
            if act != "water"
            else 0.215
        )
        bottom = [
            (P(0, 0, hem), 0.253, 0.191 + abs(pace) * 0.59, 1.27),
            (P(0, 0.002, hem + 0.033), 0.25, 0.19 + abs(pace) * 0.57, 1.25),
            (P(0, 0.023, 0.573), 0.229, 0.189 + abs(pace) * 0.21, 0.91),
            (P(0, 0, 0.83), 0.199, 0.155, 0.64),
        ]
    top = [
        (pelvis + Z * 0.083 * u, 0.165, 0.124, 0.58),
        (pelvis + Z * 0.133 * u, 0.196, 0.15, 0.84),
        (0.59 * collar + 0.41 * pelvis, 0.191, 0.141, 0.52),
        (collar - 0.076 * Z * u, 0.229, 0.128, 0.66),
        (collar - 0.022 * Z * u, 0.212, 0.105, 0.44),
        (collar + 0.012 * Z * u, 0.091, 0.082, 0.36),
    ]
    cloth(bottom + top, c)
    if not seated:
        q, w, d, f = bottom[0]
        cloth([(q + 0.015 * Z, w + 0.003, d + 0.003, f), (q + 0.029 * Z, w + 0.003, d + 0.003, f)], b)
    cloth(
        [(pelvis + 0.06 * Z * u, 0.181, 0.15, 0.22), (pelvis + 0.103 * Z * u, 0.179, 0.142, 0.16)], "644332"
    )
    # A bias-cut wrap crosses the back under the raised arm.
    if style in (0, 1, 3, 4, 5, 6, 7) and not (s.v >= 4 and veil):
        x, y, th = circle(48).T
        rows = []
        for f in np.linspace(0, 1, 11):
            line = 0.49 * x + 0.5
            z = (0.139 + 0.294 * line + 0.122 * f + 0.014 * sin(f * 11 + th)) * u
            centre = pelvis + (collar - pelvis) * [1, 1, 0] * (z / 0.54 / u)[:, None]
            depth = 1 + 0.066 * sin(5 * th + f * 3) + 0.044 * cos(f * 14 + th * 2)
            if s.v >= 4:
                # Gather at shoulder height, bridge the sleeve and sink both ends into the tunic.
                z = (
                    0.294
                    + 0.142 * x
                    + 0.139 * f
                    - 0.095 * (1 - x * x) * (1 - f)
                    + 0.009 * cos(3 * th + f * 4)
                ) * u
                depth = 1 + 0.048 * cos(19 * f + th * 2) + 0.031 * sin(7 * th + f * 3)
                depth *= 1 - 0.11 * np.maximum(x, 0) * f**3
                centre = pelvis + (collar - pelvis) * [1, 1, 0] * (z / 0.54 / u)[:, None]
                rows.append(
                    centre
                    + np.c_[
                        0.209 * x * depth,
                        (0.165 + 0.011 * (1 - f) + (0.022 if s.i == 3 else 0)) * depth * y,
                        np.zeros(48),
                    ]
                    @ M
                    * u
                    + z[:, None] * Z
                )
                continue
            if s.v >= 3:
                z = (
                    0.323
                    + 0.216 * x
                    + 0.134 * f
                    - 0.148 * (1 - x * x) * (1 - f)
                    + 0.011 * cos(th * 4 + f * 6)
                ) * u
                depth = 1 + 0.048 * cos(20 * f + th * 2) + 0.027 * sin(7 * th + f * 3)
                centre = pelvis + (collar - pelvis) * [1, 1, 0] * (z / 0.54 / u)[:, None]
                rows.append(
                    centre
                    + np.c_[0.212 * x * depth, (0.17 + 0.021 * (1 - f)) * depth * y, np.zeros(48)] @ M * u
                    + z[:, None] * Z
                )
                continue
            if s.v >= 2:
                drape = (0.042 + 0.185 * (1 - f)) * (1 - x**2)
                z = z - drape
                depth = 1 + 0.037 * sin(7 * th + f * 2) + 0.089 * cos(f * 18 + th * 0.87)
                centre = pelvis + (collar - pelvis) * [1, 1, 0] * (z / 0.54 / u)[:, None]
            rows.append(
                centre
                + np.c_[
                    (0.239 if s.v >= 2 else 0.218) * depth * x,
                    (0.173 if s.v >= 2 else 0.163) * y * depth,
                    np.zeros(48),
                ]
                @ M
                * u
                + z[:, None] * Z
            )
        s.tube(
            "shawl_" + label,
            3,
            ["765c45", "ae783d", "776443", "6d3327", "48615d", "857452", "975b47", "704139", "dbcca4"][
                style
            ],
            V(rows),
        )
    # Head has its own line of sight.
    H = T(np.radians(gaze)) @ M
    down = 0.041 if act in ("water", "prayer") else 0.014
    centre = collar + u * (0.144 * Z + 0.044 * Y @ H)
    if pair is not None:
        centre = a[2] + 0.092 * Z
    s.rod(body, 4, skin, collar - Z * 0.042, centre, 0.069, 0.074)

    def face(x, y, z):
        return centre + u * (V([x, y, z]) @ H + down * z * Y)

    def oval(g, k, col, q, r, n=14):
        s.egg(g, k, col, face(*q), V(r) * u, n, H)

    oval(body, 4, skin, (0, 0, 0.006), (0.088, 0.104, 0.119), 22)
    oval(body, 4, skin, (0, 0.037, -0.045), (0.074, 0.068, 0.074), 18)
    oval(body, 4, skin, (0, 0.101, -0.025), (0.017, 0.026, 0.027))
    oval(body, 4, skin, (0, 0.095, -0.006), (0.014, 0.017, 0.034))
    oval(body, 4, "79402d", (0, 0.1, -0.061), (0.028, 0.006, 0.006))
    for d in (1, -1):
        oval(body, 4, skin, (d * 0.084, -0.003, -0.019), (0.015, 0.018, 0.029))
        oval(body, 4, "552e20", (d * 0.034, 0.095, 0.001), (0.021, 0.006, 0.004))
        oval(body, 4, locks, (d * 0.034, 0.092, 0.016), (0.025, 0.008, 0.006))
        oval(body, 4, skin, (d * 0.041, 0.075, -0.026), (0.031, 0.023, 0.025))
    if not veil and style not in (2, 7, 8):
        oval(hair, 5, locks, (0, 0.054, -0.095), (0.071, 0.063, 0.053 if style != 6 else 0.094))
        for j in range(14):
            t = j / 13 * 2.6 - 1.3
            oval(
                hair,
                5,
                locks,
                (0.061 * sin(t), 0.109 * cos(t), -0.074 + 0.026 * abs(t)),
                (0.014, 0.014, 0.039 if style != 6 else 0.062),
                10,
            )
    oval(hair, 5, locks, (0, -0.017, 0.053), (0.098, 0.111, 0.089), 20)
    oval(hair, 5, locks, (0, -0.071, -0.004), (0.081, 0.055, 0.085))
    for j in range(22):
        t = j * 2 * pi / 22 + (0.052 * sin(7 * j + idx) if s.v >= 4 else 0)
        oval(
            hair,
            5,
            locks,
            (
                0.083 * cos(t),
                0.098 * sin(t) - 0.012,
                0.048 * sin(t) + 0.022 + (0.009 * sin(j * 9 + idx) if s.v >= 4 else 0),
            ),
            (0.022, 0.023, 0.03 + 0.007 * sin(j * 7)),
            10,
        )
    if veil and s.v >= 4:
        rows = []
        for o, w, d in [
            (collar - 0.235 * Z - 0.142 * Y @ M, 0.188, 0.104),
            (collar - 0.101 * Z - 0.121 * Y @ M, 0.172, 0.103),
            (collar - 0.074 * Y @ M, 0.164, 0.118),
            (centre - 0.059 * Y @ H, 0.136, 0.119),
            (centre + 0.082 * Z - 0.033 * Y @ H, 0.127, 0.128),
            (centre + 0.146 * Z, 0.097, 0.106),
            (centre + 0.175 * Z, 0.037, 0.044),
        ]:
            x, y, th = circle(64).T
            depth = 1 + 0.061 * sin(th * 8 + o[2] * 4) + 0.037 * cos(th * 12)
            rows.append(
                o
                + np.c_[
                    w * x * depth,
                    d * y * depth,
                    (0.014 if o[2] < centre[2] else 0.002) * cos(4 * th) + 0.042 * y * (o[2] < collar[2]),
                ]
                @ M
                * u
            )
        s.tube("veil_" + label, 3, "d7bf94", V(rows))
    elif veil:
        cloth(
            [
                (collar - 0.195 * Z - (0.143 if s.v >= 2 else 0.094) * Y @ M, 0.177, 0.118, 1),
                (collar - 0.095 * Y @ M, 0.158, 0.101, 0.88),
                (centre - 0.055 * Y @ H, 0.121, 0.091, 0.64),
                (centre + 0.093 * Z - 0.03 * Y @ H, 0.113, 0.123, 0.42),
                (centre + 0.15 * Z, 0.044, 0.062, 0.24),
            ],
            "d2bf96",
            "veil_" + label,
        )
    for l, d in enumerate((1, -1)):
        side = "right_" if d == 1 else "left_"
        R = shoulders[l]
        E = R + V([0.065 * d, 0.027, -0.29]) @ M * u
        W = E + V([0.018 * d, 0.133, -0.221]) @ M * u
        moving = act == "knock" and d == 1
        if moving:
            E = P(0.228, 0.26, 1.2)
            W = P(0.222, 0.385, 1.459)
            s.pivot = E
        elif act == "lamp" and d == 1:
            E = R + V([0.094, 0.088, -0.266]) @ M
            W = E + V([0.009, 0.23, 0.119]) @ M
        elif seated or act in ("prayer", "water", "judge", "elder"):
            E = R + V([0.077 * d, 0.045, -0.256]) @ M
            W = E + V([-0.105 * d, 0.195, -0.093]) @ M
            if act == "judge":
                W = E + V([-0.07 * d, 0.234, 0.12]) @ M
            if act in ("prayer", "water"):
                W = E + V([-0.189 * d, 0.125, 0.124]) @ M
            if act == "elder" and d == 1:
                E = R + V([0.018, 0.253, 0.141]) @ M
                W = E + V([-0.078, 0.235, 0.103]) @ M
                if s.v >= 2:
                    E = R + V([-0.047, 0.284, -0.076]) @ M
                    W = E + V([-0.102, 0.257, -0.081]) @ M
        if pair is not None:
            E = a[66 + l]
            W = a[16 + l * 25]
        joint(side + "upperarm", R)
        joint(side + "elbow", E)
        joint(side + "hand", W, moving)
        cuff = E * 0.86 + W * 0.14
        s.rod(robe, 3, c, R, cuff, 0.11 * u, 0.084 * u, 32, 0.074)
        s.egg(
            robe,
            3,
            c,
            R,
            [0.1 * u, 0.093 * u, 0.081 * u] if s.v >= 4 else [0.108 * u, 0.101 * u, 0.092 * u],
            18,
            M,
        )
        s.rod(robe, 3, b, E * 0.95 + W * 0.05, cuff, 0.087 * u, 0.086 * u, 32, 0.07)
        g = "strike_body" if moving else body
        s.rod(g, 4, skin, E, W, 0.057 * u, 0.033 * u, 16)
        s.egg(g, 4, skin, E, [0.057 * u] * 3, 14)
        if pair is not None:
            start = 16 + 25 * l
            s.rod(body, 4, skin, W, a[start + 1], 0.033, 0.035, 12)
            s.egg(body, 4, skin, a[start + 1], [0.029, 0.027, 0.039])
            for j in range(5):
                pts = a[start + 5 + j * 4 : start + 9 + j * 4]
                for r, t in zip([a[start + 1], *pts], pts):
                    s.rod(body, 4, skin, r, t, 0.008, 0.007, 8)
            continue
        fwd = unit(W - E)
        flat = unit(np.cross(Y @ M, fwd)) if moving else unit(np.cross(fwd, X @ M))
        if act == "lamp" and d == 1:
            fwd = Y @ M
            flat = X @ M
        axis = unit(np.cross(flat, fwd))
        if moving and axis @ Y < 0:
            axis = -axis
        if not moving and axis @ (X @ M) * d < 0:
            axis = -axis
        a0 = V([flat, fwd, np.cross(flat, fwd)])
        s.egg(g, 4, skin, W + 0.043 * fwd, [0.044, 0.061, 0.028], 16, a0)
        for j, (digit, length) in enumerate(zip(["index", "middle", "ring", "pinky"], [1, 1.06, 1, 0.83])):
            q = W + fwd * (0.077 - 0.004 * abs(j - 1)) + flat * (0.024 - j * 0.017)
            joint(side + digit + "_1", q, moving)
            for n, (step, ang) in enumerate(
                zip([0.036, 0.025, 0.022], [0.48, 1.86, 3.11] if moving else [0.11, 0.39, 0.68])
            ):
                tip = q + length * step * (fwd * cos(ang) + axis * sin(ang))
                s.rod(g, 4, skin, q, tip, 0.0096 - 0.00065 * n, 0.0093 - 0.00065 * n, 8)
                s.egg(g, 4, skin, q, [0.0097 - 0.00065 * n] * 3, 8)
                joint(side + digit + "_" + str(n + 2), tip, moving)
                q = tip
        s.rod(
            g,
            4,
            skin,
            W + 0.026 * fwd + 0.026 * flat,
            W + 0.079 * fwd + 0.039 * flat + 0.022 * axis,
            0.016,
            0.011,
        )
        if act == "lamp" and d == 1:
            s.bear = W + 0.066 * fwd + 0.027 * Z
