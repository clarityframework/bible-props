"""Layered remiges, alula and coverts on a bent avian arm."""

from forms import *
from motion import track

AZURE = V([0.028, 0.077, 0.176])
INK = V([0.014, 0.008, 0.012])
IVORY = V([0.907, 0.773, 0.514])
RUBY = V([0.492, 0.055, 0.014])
BRASS = V([0.778, 0.382, 0.068])
TEAL = V([0.065, 0.182, 0.156])
HALO = 12
PURE = 14
OCEAN = 17
FLOW = 18
VANE = 5
CLOUD = 16


class Plate(Model):
    def __init__(self, key):
        super().__init__(414)
        self.key = key
        self.bones = []
        self.feathers = []
        self.lights = []
        self.marks = []
        self.parts_seen = {}

    def point(self, v, c, power):
        self.lights.append([*v, *c, power])

    def finish(self):
        self.flush()
        for n, k in self.parts:
            T = track(n, 3.0)
            if T is not None and n not in self.place_keys():
                self.at(n, *T)

    def place_keys(self):
        return self.place.keys()

    def wing(self, n, prefix, anchor, side, a, len_m, palette, tilt=0, trim=True):
        updated = getattr(self, "renew", False)
        if updated:
            trim = False
        base = V(anchor)
        basis = V([[side * cos(a), 0, sin(a)], Y, [-side * sin(a), 0, cos(a)]])

        def W(p):
            u = V(p).copy().astype(float)
            u[..., 1] += tilt * u[..., 0]
            return base + (len_m * u) @ basis

        shoulder, elbow, wrist, palm, finger = bones = V(
            [
                [0, 0, 0],
                [0.391, 0.197, 0.259],
                [0.886, -0.074, 0.535],
                [1.306, 0.013, 0.684],
                [1.511, 0.086, 0.781],
            ]
        )
        self.bones.append(
            dict(
                file=self.key,
                node=n,
                wing=prefix,
                side="R" if side < 0 else "L",
                **{
                    k: W(p).round(6).tolist()
                    for k, p in zip(
                        ("shoulder", "elbow", "wrist", "palm", "digit"), bones
                    )
                },
            )
        )
        for j, (p, q) in enumerate(zip(bones, bones[1:])):
            self.bar(
                n,
                W(p),
                W(q),
                len_m * (0.079 - 0.013 * j),
                palette[1] if updated else palette[-1],
                CLOTH,
                11,
                len_m * (0.066 - 0.013 * j),
            )
            self.ball(
                n,
                W(p),
                np.ones(3) * len_m * (0.079 - 0.013 * j),
                palette[1] if updated else palette[-1],
                12 if updated else 8,
                CLOTH,
            )

        if updated:
            # Soft, overlapping down covering the elbow and leading edge.
            for j in range(45):
                l = j / 44
                u = 3.999 * l
                i = int(u)
                root = bones[i] + (bones[i + 1] - bones[i]) * (u - i)
                a, t = np.meshgrid(lin(0, 2 * pi, 9), lin(0, 1, 9))
                r = (
                    (0.005 + 0.058 * sin(pi * t) ** 0.58)
                    * (0.931 + 0.093 * sin(6 * j))
                    * (1 - 0.88 * t**4)
                )
                e = xyz(r * cos(a), r * 0.7 * sin(a), t * 0)
                v = xyz(0.11 * t * t, -0.133 * t - 0.046 * sin(pi * t), -0.368 * t)
                pt = W(
                    root + v + e + [0.0, -0.021, 0.087 - 0.042 * l + 0.016 * cos(9 * j)]
                )
                self.grid(
                    n,
                    22,
                    pt,
                    a,
                    t,
                    palette[1]
                    * (0.902 + 0.118 * sin(4 * a + t) + 0.138 * t)[..., None],
                )

        # A cambered vane, shaft in relief, dark free edge, pale alternating tip barbs.
        def quill(label, j, p, q, r, layer, place, short=False):
            if updated:
                q = V(q).copy()
                if prefix in ("feet", "veil"):
                    q[0] *= 0.92
                    q[1] -= 0.165
                    q[2] *= 0.644
                else:
                    q[1] -= 0.154 * max(0, q[0] - 0.67) ** 2
                    q[2] -= (0.497 if prefix == "messenger" else 0.297) * max(
                        0, q[0] - 1.192
                    ) ** 1.46
                    q[2] += 0.034 * sin(j * 4.226)
                if short:
                    r *= 1.089
            vec = q - p
            length = np.linalg.norm(vec)
            tangent = unit(vec)
            side_dir = unit(np.cross(Y, vec))
            t, b = np.meshgrid(
                lin(0, 1, 7 if short else 10),
                [-1, -0.63, -0.058, 0, 0.069, 0.69, 1],
                indexing="ij",
            )
            bend = 0.073 * sin(pi * t) * (1 - 0.6 * t)
            if updated:
                bend += 0.103 * sin(pi * t) ** 1.2 * t + 0.016 * sin(2 * pi * t)
            center = p + t[..., None] * vec + (bend * length)[..., None] * side_dir
            if updated:
                center[..., 1] -= length * 0.132 * sin(pi * t)
                center[..., 2] += 0.136 * length * sin(pi * t) * t**1.35
            width = (
                r
                * (0.16 + 0.925 * sin(pi * (0.069 + 0.869 * t)) ** 0.57)
                * (1 - 0.792 * t**9)
            )
            if updated:
                width *= 1.0 - 0.16 * t**2 + 0.063 * sin(26 * t + 2 * j) * t
                if not short:
                    width *= 0.971 + 0.092 * sin(j * 4.714)
            shear = b * (1 + 0.188 * np.sign(b)) * width
            # Overlap the next vane like a shingle, with a modest centre ridge.
            surface = center + shear[..., None] * side_dir
            surface += (
                Y
                * (
                    (0.31 * abs(b) ** 1.7 + 0.188 * b) * r
                    - 0.064 * sin(pi * t) * length
                    - 0.0085 * (abs(b) < 0.03)
                )[..., None]
            )
            lobe = palette[layer] * self.r.uniform(0.798, 1.182)
            tone = lobe * (0.412 + 0.652 * t + 0.084 * cos(34 * t + place))[..., None]
            tone *= np.where(b < 0, 0.811, 1.0)[..., None]
            tone[:, 0] *= 0.48
            tone[:, -1] *= 0.51
            tone[:, -4] = tone[:, -4] * 0.38 + IVORY * 0.38
            tone[-2] = tone[-2] * 0.815 + BRASS * 0.133
            tone[-1] *= 0.574
            if updated:
                surface[..., 1] -= 0.048 * abs(b) * sin(2 * t + j)
                tone = tone * 0.76 + 0.32 * palette[layer] * (
                    0.66 + 0.44 * t[..., None]
                )
            pt = W(surface)
            self.grid(n, VANE, pt, t * length, b * r, tone)
            if updated and (label.startswith("cover2") or label == "tertial"):
                # Under-wing down curving back over the shoulder and elbow.
                for idx in range(4):
                    l = idx * 0.169 + 0.195
                    lift = V(
                        [0.0, -0.044 - 0.009 * cos(j + idx), 0.027 * sin(j + 4 * idx)]
                    )
                    b0 = p + lift + side_dir * r * (idx - 1.5) * 0.32
                    b1 = b0 + vec * (0.827 + 0.615 * l)
                    u, d = np.meshgrid(
                        lin(0, 1, 5), [-1.0, -0.14, 0.14, 1.0], indexing="ij"
                    )
                    hairs = (
                        b0
                        + (b1 - b0) * u[..., None]
                        + (d * r * 0.267 * (0.19 + sin(u * pi) ** 0.88))[..., None]
                        * side_dir
                    )
                    hairs[..., 1] -= 0.026 * sin(pi * u)
                    self.grid(
                        n,
                        22,
                        W(hairs),
                        u,
                        d,
                        palette[-2] * (0.58 + 0.43 * u + 0.037 * d)[..., None],
                    )
            if trim and not short:
                ps = W((center[:, 3] - Y * (0.012 * len_m + 0.006)))
                for i in range(len(ps) - 3):
                    self.bar(
                        n,
                        ps[i],
                        ps[i + 1],
                        len_m * 0.0029,
                        BRASS,
                        GOLD,
                        5,
                        len_m * 0.00254,
                    )
            self.feathers.append(
                [
                    self.key,
                    n,
                    prefix,
                    side,
                    label,
                    j,
                    place,
                    *np.round(W(p), 5),
                    *np.round(W(q), 5),
                    round(r * len_m, 6),
                ]
            )

        def rows(label, num, lo, hi, tips, r):
            for j, q in enumerate(lin(0, 1, num - 1)):
                root = (1 - q) * lo + q * hi
                tip = tips(q)
                root = root + Y * (0.0051 * j - 0.011)
                tip = tip + Y * (0.0051 * j)
                quill(label, j, root, tip, r, 0, q)
                for i, l in enumerate([0.627, 0.417, 0.216]):
                    u = root - Y * (0.022 + i * 0.025)
                    quill(
                        "cover" + str(i),
                        j + 13 * (label == "primary"),
                        u,
                        u + l * (tip - root) + Y * (-0.065 + 0.012 * i),
                        r * (0.986 - 0.072 * i),
                        i + 1,
                        q,
                        True,
                    )

        rows(
            "primary",
            10,
            wrist,
            finger,
            lambda t: V(
                [
                    1.341 + 1.173 * sin(t * 1.756),
                    0.21 + 0.077 * sin(t * 3),
                    -0.641 + 1.739 * t**1.31,
                ]
            ),
            0.144,
        )
        rows(
            "secondary",
            13,
            elbow,
            wrist,
            lambda t: V(
                [
                    0.296 + 1.017 * t,
                    0.287 * (1 - t) + 0.205,
                    -0.727 - 0.085 * sin(pi * t) + 0.089 * t,
                ]
            ),
            0.092,
        )
        for i, t in enumerate(lin(0, 1, 6)):
            p = shoulder * (1 - t) + elbow * t
            quill(
                "tertial",
                i,
                p - 0.024 * Y,
                V([-0.173 + 0.47 * t, 0.171, -0.429 - 0.263 * t]),
                0.107,
                2,
                t,
                True,
            )
        for i in range(3):
            start = wrist + V([0, -0.112, 0.018 * i])
            quill(
                "alula",
                i,
                start,
                start + [0.407, 0.049, 0.085 - 0.087 * i],
                0.061,
                3,
                i / 2,
                True,
            )

    def circle(self, n, o, r, c=gold, k=GOLD, w=0.034, ratio=1):
        a, b = np.meshgrid(lin(0, pi * 2, 96), lin(0, pi * 2, 7))
        R = r + w * cos(b)
        self.grid(n, k, o + xyz(R * cos(a), w * sin(b), ratio * R * sin(a)), a, b, c)

    def disk(self, n, p, r, depth=0.061):
        self.bar(n, p + Y * depth, p, r, BRASS, HALO, 96)
        a, b = np.meshgrid(lin(0, 2 * pi, 96), [0.001, r])
        self.grid(n, HALO, p + xyz(b * cos(a), 0, b * sin(a)), a, b, IVORY)
        self.circle(n, p - Y * 0.037 * r, r, BRASS, GOLD, r * 0.029)
        self.circle(n, p - Y * 0.041 * r, r * 0.888, gold, GOLD, r * 0.012)
        for i in range(33):
            theta = pi * 2 * i / 33
            u = V([cos(theta), 0, sin(theta)])
            self.ball(
                n, p + u * r * 0.943 - 0.042 * r * Y, [r * 0.022] * 3, IVORY, 6, GOLD
            )

    def starlight(self, n, p, r, c=gold, k=PURE):
        for i in range(4):
            a = i * pi * 0.25
            line = V([cos(a), 0, sin(a)])
            for u in [-1, 1]:
                self.bar(
                    n,
                    p,
                    p + line * r * u * (1.0 - (i % 2) * 0.281),
                    r * 0.131,
                    c,
                    k,
                    6,
                    r * 0.007,
                )

    def cloth(self, n, base, h, rows, c, phase=0.1):
        z, w, d, x, y = V(rows).T
        a, l = np.meshgrid(lin(0, 2 * pi, 56), z)
        shift = 4.1 * l**2 + phase
        k = (
            0.048 * sin(12 * a + shift)
            + 0.032 * sin(17 * a - 2 * l)
            + 0.016 * sin(29 * a + shift)
        )
        fold = 1 + k * 0.852
        shade = (0.91 + 2.18 * k + 0.028 * cos(21 * a))[..., None]
        self.grid(
            n,
            CLOTH,
            base
            + h
            * xyz(
                x[:, None] + w[:, None] * fold * cos(a),
                y[:, None] + d[:, None] * fold * sin(a),
                l,
            ),
            a * h * 0.13,
            l * h,
            c * shade,
        )

    def robe(self, n, base, h=1.7, vision=False):
        p = V(base)
        color = IVORY if vision else V([0.104, 0.089, 0.082])
        under = IVORY * 0.945 if vision else V([0.176, 0.044, 0.018])
        self.cloth(
            n,
            p,
            h,
            [
                (0.009, 0.152, 0.113, 0, 0.007),
                (0.023, 0.155, 0.111, 0, 0.006),
                (0.148, 0.141, 0.106, 0, 0),
                (0.29, 0.119, 0.093, 0.006, 0.004),
                (0.431, 0.112, 0.081, 0, 0),
                (0.595, 0.089, 0.073, 0, 0),
                (0.678, 0.093, 0.083, 0, 0),
                (0.806, 0.123, 0.068, 0, 0),
                (0.851, 0.072, 0.051, 0, 0),
            ],
            under,
        )
        self.cloth(
            n,
            p,
            h,
            [
                (0.231, 0.13, 0.111, 0, 0.012),
                (0.372, 0.123, 0.103, 0, 0.003),
                (0.496, 0.113, 0.106, -0.005, 0),
                (0.71, 0.118, 0.086, 0, 0),
                (0.792, 0.149, 0.083, 0, 0.002),
                (0.848, 0.102, 0.069, 0, 0.003),
                (0.857, 0.061, 0.056, 0, 0.006),
            ],
            color,
        )
        for sign in (-1, 1):
            q0 = p + h * V([0.117 * sign, 0, 0.778])
            q1 = p + h * V([0.141 * sign, -0.038, 0.617])
            if vision:
                # Drape the outer edge of each sleeve from the elbow to the lifted wrist.
                self.cloth(
                    n,
                    p,
                    h,
                    [
                        (0.501, 0.005, 0.005, 0.153 * sign, -0.024),
                        (0.54, 0.049, 0.063, 0.146 * sign, -0.037),
                        (0.61, 0.067, 0.075, 0.132 * sign, -0.031),
                        (0.699, 0.064, 0.081, 0.118 * sign, -0.017),
                        (0.758, 0.067, 0.062, 0.112 * sign, -0.007),
                        (0.799, 0.059, 0.061, 0.11 * sign, 0.002),
                        (0.821, 0.023, 0.024, 0.108 * sign, 0.013),
                    ],
                    IVORY * 0.87,
                )
                wrist = p + h * V([0.037 * sign, -0.139, 0.739])
                forward = unit(wrist - q1)
                side = unit(np.cross(forward, Z))
                transverse = np.cross(forward, side)
                t, a = np.meshgrid(lin(0, 1, 24), lin(0, 2 * pi, 48), indexing="ij")
                width = 0.067 - 0.023 * t + 0.006 * sin(12 * t + 0.75 * sin(a))
                width *= 1 + 0.055 * cos(13 * a + t * 4) + 0.045 * sin(9 * a - 2 * t)
                ripple = cos(a)[..., None] * side + sin(a)[..., None] * transverse
                drop = 0.082 * (0.57 - 0.43 * ripple[..., 2]) ** 3 * (1.0 - t) ** 0.681
                center = q1 + t[..., None] * (wrist - q1)
                shade = 0.944 + 0.11 * sin(6 * a + 3 * t) + 0.069 * cos(18 * t + 4 * a)
                edge = center + h * (width[..., None] * ripple - drop[..., None] * Z)
                self.grid(n, CLOTH, edge, t, a, IVORY * shade[..., None])
                for i in (20, 22, 23):
                    self.grid(
                        n,
                        GOLD,
                        edge[i : i + 2] + h * 0.0008 * ripple[i : i + 2],
                        t[i : i + 2],
                        a[i : i + 2],
                        BRASS,
                    )
                self.grid(
                    n,
                    CLOTH,
                    np.stack([edge[-1], edge[-1] * 0.006 + wrist * 0.994]),
                    t[-2:],
                    a[-2:],
                    IVORY * 0.266,
                )
                skin = V([0.917, 0.615, 0.288])
                palm = p + h * V([0.014 * sign, -0.164, 0.763])
                self.bar(
                    n,
                    wrist - 0.017 * h * forward,
                    palm,
                    0.021 * h,
                    skin,
                    CLOTH,
                    18,
                    0.015 * h,
                )
                self.ball(n, palm, h * V([0.014, 0.025, 0.034]), skin, 18, CLOTH)
                for j in range(4):
                    y = -0.18 + j * 0.0106
                    a = p + h * V([0.012 * sign, y, 0.776])
                    b = p + h * V([0.006 * sign, y - 0.006, 0.80])
                    tip = p + h * V(
                        [
                            0.005 * sign,
                            y - 0.008,
                            0.803 + [0.018, 0.023, 0.016, 0.006][j],
                        ]
                    )
                    self.bar(n, a, b, h * 0.0063, skin, CLOTH, 8, h * 0.0054)
                    self.bar(n, b, tip, h * 0.00541, skin, CLOTH, 9, h * 0.0041)
                    self.ball(n, tip, np.ones(3) * h * 0.0042, skin, 8, CLOTH)
                self.bar(
                    n,
                    palm + [0.005 * h * sign, -0.003 * h, 0],
                    p + h * V([0.021 * sign, -0.146, 0.79]),
                    h * 0.009,
                    skin,
                    CLOTH,
                    12,
                    0.005 * h,
                )
                continue
            q2 = p + h * V([0.066 * sign, -0.144, 0.629])
            self.ball(n, q0, np.ones(3) * 0.051 * h, color, 12, CLOTH)
            self.bar(n, q0, q1, 0.055 * h, color, CLOTH, 16, 0.063 * h)
            self.ball(n, q1, np.ones(3) * 0.064 * h, color, 12, CLOTH)
            self.bar(n, q1, q2, 0.055 * h, color, CLOTH, 17, 0.048 * h)
            self.bar(
                n, q2 + 0.11 * (q1 - q2), q2, 0.051 * h, BRASS, GOLD, 18, 0.049 * h
            )
            self.ball(
                n,
                q2 + h * V([-0.017 * sign, -0.011, 0.003]),
                h * V([0.033, 0.025, 0.021]),
                cedar,
                10,
                CLOTH,
            )
            if not vision:
                self.ball(
                    n,
                    p + h * V([0.062 * sign, 0.034, 0.024]),
                    h * V([0.034, 0.089, 0.024]),
                    INK,
                    14,
                    CLOTH,
                )
        # A hood without eyes, mouth or facial features. Light fills the inner opening.
        self.cloth(
            n,
            p,
            h,
            [
                (0.803, 0.116, 0.071, 0, 0.021),
                (0.862, 0.075, 0.073, 0, 0.016),
                (0.924, 0.068, 0.068, 0, 0.009),
                (0.969, 0.059, 0.061, 0, 0.006),
                (0.995, 0.032, 0.032, 0, 0.004),
                (1.0, 0.0002, 0.0003, 0, 0.001),
            ],
            IVORY if vision else V([0.267, 0.153, 0.069]),
        )
        if vision and getattr(self, "renew", False):
            return
        if vision:
            self.ball(
                n,
                p + h * V([0, -0.041, 0.917]),
                h * V([0.053, 0.053, 0.071]),
                IVORY,
                22,
                PURE,
            )
            self.disk(n, p + h * V([0, 0.103, 0.913]), h * 0.155)
        else:
            self.marks.append([*p[:2], 90])

    def observer(self, pos):
        self.robe("Witness_170", [0.0, 0.0, 0.0])
        self.at("Witness_170", pos, pi)
        self.marks[-1] = [*pos[:2], 90]


FIREPAL = V(
    [
        [0.243, 0.017, 0.004],
        [0.61, 0.081, 0.013],
        [0.762, 0.201, 0.044],
        [0.501, 0.043, 0.008],
    ]
)
PEARL = V([IVORY * 0.856, IVORY * 0.732, IVORY, BRASS])
NIGHT = V([AZURE * 0.76, TEAL * 0.773, AZURE * 1.42, BRASS * 0.842])


def six(s, n, standalone=False):
    p = V([0, 0, 0.0])
    s.disk(n, p + Y * 0.174 + Z * 0.145, 0.665)
    s.ball(n, p - Z * 0.305, [0.272, 0.207, 0.687], RUBY, 20, CLOTH)
    s.ball(n, p + [0, -0.179, 0.152], [0.177, 0.161, 0.195], IVORY, 20, PURE)
    for sign in [-1, 1]:
        for label, anchor, angle, size, sweep in [
            ("flight", [0.183 * sign, 0.05, 0.103], 0.195, 1.073, 0.091),
            ("feet", [0.121 * sign, -0.203, -0.153], -1.308, 0.66, -0.127),
            ("veil", [0.092 * sign, -0.362, -0.048], 1.638, 0.627, -0.204),
        ]:
            s.wing(n, label, V(anchor), sign, angle, size, FIREPAL, sweep)
