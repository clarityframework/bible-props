"""Reusable courtyard pieces, lit wicks, smallwares and hand-laid courses."""

from district import LIME, RUSSET, TEAL
from relief import *

DUST = V([0.476, 0.329, 0.169])
SMOKE = 16


class Site(Model):
    def __init__(self, seed):
        super().__init__(seed)
        self.lamps = []

    def attach(self, base, angle=0):
        self.flush()
        for label in set(m for m, k in self.parts):
            prev = self.place.get(label, [((0, 0, 0), 0, 1)])
            self.place[label] = [(V(p) @ yaw(angle) + base, a + angle, sz) for p, a, sz in prev]
        self.lamps = [(V(p) @ yaw(angle) + base).tolist() for p in self.lamps]
        return self

    def jar(self, label="Jar", color=RUSSET):
        shape = V(
            [
                (0.109, 0),
                (0.123, 0.026),
                (0.122, 0.069),
                (0.195, 0.25),
                (0.204, 0.343),
                (0.17, 0.393),
                (0.084, 0.454),
                (0.081, 0.494),
                (0.101, 0.506),
                (0.102, 0.52),
                (0.068, 0.519),
                (0.064, 0.418),
                (0.14, 0.33),
            ]
        )
        self.profile(label, [0, 0, 0], shape, color, CLAY, 17)
        self.band(label, [0, 0, 0], 0.21, 0.324, 0.017, color * 0.571, CLAY, 19)
        self.ball(label, [0, 0, 0.284], [0.16, 0.161, 0.063], void, 10)
        for sign in (-1, 1):
            ang, u = np.meshgrid(lin(-pi, pi, 7), lin(0, pi, 11))
            radius = 0.094 + 0.094 * abs(cos(u / 2)) + 0.071 * sin(u) + 0.019 * cos(ang)
            self.grid(
                label,
                CLAY,
                xyz(radius * sign, 0.021 * sin(ang), 0.379 - 0.093 * cos(u) + 0.012 * cos(ang) * sin(u)),
                ang * 0.019,
                u * 0.074,
                color,
            )

    def lamp(self, o):
        p = V(o)
        label = "Saucer"
        self.profile(
            label,
            p,
            [(0.039, 0), (0.087, 0.026), (0.112, 0.065), (0.096, 0.064), (0.07, 0.04)],
            roof,
            CLAY,
            16,
        )
        self.ball(label, p + Z * 0.043, [0.093, 0.093, 0.011], void, 9)
        self.bar(label, p + X * 0.063 + Z * 0.048, p + X * 0.108 + Z * 0.081, 0.012, cedar * 0.41, WOOD, 7)
        q = p + X * 0.109 + Z * 0.083
        self.profile(
            "Flame",
            q,
            [(0.004, 0.0), (0.018, 0.026), (0.013, 0.052), (0.001, 0.099)],
            V([1, 0.54, 0.234]),
            WICK,
            8,
        )
        self.lamps.append(q + Z * 0.047)

    def dressed(self, label, p, w, h, kind=0, dx=X):
        x = 0.0
        while x < w - 0.01:
            r = min(w, x + self.r.uniform(0.53, 1.34))
            if w - r < 0.32:
                r = w
            b = r - x
            t = 0.938 + self.r.random() * 0.139
            pos = V(p) + (x + b * 0.5) * dx
            color = self.mat(kind) * t
            spans = [(x, r)]
            if label == "Foot course" and self.opening:
                gap = min(w * 0.244, 1.473) / 2 + 0.187
                spans = [(x, min(w / 2 - gap, r)), (max(x, w / 2 + gap), r)]
            for a, b in spans:
                if b - a > 0.011:
                    self.brick(
                        label,
                        V(p) + dx * (a + b) / 2,
                        [b - a - 0.009, 0.142, h - 0.011],
                        color,
                        CUT,
                        atan2(dx[1], dx[0]),
                    )
            x = r

    def portal(self, label, x, y, z, w, h, facing=-1, paint=cedar):
        p = V([x, y, z])
        n = 8
        for j in range(n):
            u = w * ((j + 0.5) / n - 0.5)
            self.brick(
                label,
                p + [u, 0, h * 0.5],
                [w / n - 0.01, 0.082, h],
                paint * self.r.uniform(0.65, 1.19),
                WOOD,
            )
        for f in [0.18, 0.762]:
            self.brick(label, p + [0, 0.06 * facing, f * h], [w * 0.985, 0.079, 0.119], cedar * 0.719, WOOD)
            for sign in (-1, 1):
                self.ball(
                    label,
                    p + [sign * w * 0.374, 0.105 * facing, f * h],
                    [0.026, 0.017, 0.026],
                    dark,
                    7,
                    BRONZE,
                )
        for sign in (-1, 1):
            for j in range(5):
                self.brick(
                    label,
                    p + [sign * (w + 0.276) * 0.5, 0, h * (j + 0.5) / 5],
                    [0.267, 0.312, h / 5 - 0.015],
                    self.mat(),
                    CUT,
                )
        self.brick(label, p + [0, 0, h + 0.173], [w + 0.88, 0.331, 0.326], self.mat(1), CUT)
        self.brick(label, p + [0, 0, 0.046], [w + 0.597, 0.49, 0.092], self.mat(), CUT)

    def awning(self, label, p, w, d, c, tilt=0.05, sag=0.21):
        a, b = np.meshgrid(lin(-0.5, 0.5, 28), lin(-0.5, 0.5, 32))
        height = (
            0.048 * sin(a * 37 + 0.71 * sin(b * 8))
            - 0.038 * cos(b * 26 + a * 3)
            - sag * (1 - (b * 2) ** 2)
            + b * tilt
        )
        u = xyz(a * w, b * d, height) + p
        tint = np.where((abs(b) > 0.392) & (abs(b) < 0.45), 0.447, 1.0) * (0.944 + 0.047 * cos(a * 21))
        self.grid(label, FLAX, u, a * w, b * d, tint[..., None] * c)
        for e in (-1, 1):
            self.bar(
                "Cloth rail",
                V(p) + [-w * 0.5, d * 0.5 * e, e * tilt * 0.5 - 0.056],
                V(p) + [w * 0.5, d * 0.5 * e, e * tilt * 0.5 - 0.056],
                0.052,
                cedar,
                WOOD,
            )
        front = V(p) + [w * 0.5, 0, 0]
        self.grid(
            label,
            FLAX,
            np.stack([u[:, -1], u[:, -1] - Z * (0.211 + 0.066 * sin(b[:, -1, None] * 14))]),
            b[:, -1] * d,
            V([[0], [0.25]]),
            c * 0.79,
        )

    def vine(self, p, label="Vine leaves", num=45):
        r = self.r
        for i in range(num):
            q = p + r.uniform([-0.681, -0.37, -0.451], [0.704, 0.32, 0.216])
            a = r.uniform(-pi, pi)
            d = V([cos(a), sin(a), r.uniform(-1, 0.41)]) * 0.143
            u = np.cross(Z, d) * 0.463
            self.grid(
                label,
                LEAF,
                np.array(
                    [
                        [q - 0.053 * d, q + u + d * 0.47, q + d],
                        [q + 0.071 * d - 0.086 * u, q - u + 0.46 * d + Z * 0.013, q + d - 0.118 * u],
                    ]
                ),
                V([0, 0.06, 0.12]),
                V([[0], [0.07]]),
                verd * r.uniform(0.45, 1.57),
            )

    def building(self, label, p, w, d, h, shade=1.0, fine=True, front=-1, stair=False):
        x, y, z = p
        r = self.r
        if label in {"Lower house", "Attic", "Back lot"}:
            from rubble import dwelling

            if not hasattr(self, "section"):
                self.section = 0
            return dwelling(self, label, p, w, d, h, shade, stair)
        c = LIME * shade * r.uniform(0.73, 1.018)
        # Continuous body beneath the plaster, separate footings and roof assembly.
        self.brick(label, [x, y, z + h / 2 - 1.25], [w, d, h + 2.5], c, CUT)
        if fine:
            for sign in (-1, 1):
                for j in range(8):
                    self.dressed(
                        "Limestone skin",
                        [x + sign * (w / 2 - 0.011), y - d * 0.5, z + h * (j + 0.5) / 8],
                        d,
                        h / 8,
                        dx=Y,
                    )
        end = y + front * d * 0.5
        self.brick("Roof joists", [x, y, z + h + 0.039], [w + 0.19, d + 0.31, 0.158], cedar * 0.777, WOOD)
        self.brick(
            "Earthen cap",
            [x, y, z + h + 0.165],
            [w + 0.26, d + 0.37, 0.201],
            c * V([0.861, 0.673, 0.511]),
            SOIL,
        )
        for sign in (-1, 1):
            length = d - 1.93 if stair and sign > 0 else d
            self.brick(
                "Roof curb",
                [x + sign * (w - 0.214) / 2, y - (d - length) / 2, z + h + 0.536],
                [0.227, length, 0.672],
                c * 0.894,
                CUT,
            )
            self.brick(
                "Roof curb",
                [x, y + sign * (d - 0.214) / 2, z + h + 0.486],
                [w - 0.391, 0.235, 0.52],
                c,
                CUT,
            )
            for j in range(3):
                if label == "Long wing" or (label == "Shop" and j == 1):
                    continue
                yy = y + (j - 1) * d * 0.29
                self.brick(
                    "Air opening", [x + w * 0.5 * sign, yy, z + h - 0.942], [0.075, 0.51, 0.589], void
                )
                self.brick(
                    "Jamb",
                    [x + (w * 0.5 + 0.051) * sign, yy, z + h - 0.624],
                    [0.157, 0.754, 0.089],
                    stone,
                    LEDGE,
                )
        self.portal(
            "Timber gate", x, end + front * 0.064, z, min(w * 0.244, 1.473), min(2.18, h * 0.71), front
        )
        if fine:
            self.opening = label in (
                "Reception",
                "Solar",
                "Long wing",
                "Flanking wing",
                "Roof room",
                "Shop",
            )
            for j in range(2):
                self.dressed("Foot course", [x - w / 2, end + front * 0.035, z + 0.23 + j * 0.46], w, 0.46)
            for sign in (-1, 1):
                self.brick(
                    "Vent",
                    [
                        x + sign * max(0.304 * w, min(w * 0.244, 1.473) / 2 + 1.023),
                        end + front * 0.02,
                        z + h - 0.811,
                    ],
                    [0.634, 0.084, 0.688],
                    void,
                )
                for j in range(4):
                    self.brick(
                        "Screen",
                        [
                            x
                            + sign * max(0.304 * w, min(w * 0.244, 1.473) / 2 + 1.023)
                            + (j - 1.5) * 0.157,
                            end + front * 0.1,
                            z + h - 0.803,
                        ],
                        [0.031, 0.053, 0.712],
                        cedar,
                        WOOD,
                    )
                for j in range(2):
                    self.brick(
                        "Cill",
                        [
                            x + sign * max(0.304 * w, min(w * 0.244, 1.473) / 2 + 1.023),
                            end + front * 0.082,
                            z + h - 0.811 + (j - 0.5) * 0.778,
                        ],
                        [0.832, 0.233, 0.114],
                        self.mat(1),
                        CUT,
                    )
                for j in range(7):
                    self.brick(
                        "Corner bond",
                        [x + sign * (w * 0.5 - 0.22), end + front * 0.03, z + h * (j + 0.5) / 7],
                        [r.uniform(0.452, 0.846), 0.28, h / 7 - 0.008],
                        self.mat(),
                        LEDGE,
                    )
            for j in range(round(w / 0.676) + 1):
                self.bar(
                    "Beam ends",
                    [x - w * 0.481 + j * w * 0.962 / round(w / 0.676), end, z + h - 0.01],
                    [x - w * 0.481 + j * w * 0.962 / round(w / 0.676), end + 0.382 * front, z + h - 0.01],
                    r.uniform(0.069, 0.09),
                    cedar * 0.681,
                    WOOD,
                    8,
                )

    def steps(self, p, target, n=18, w=1.23):
        x, y, z = p
        for i in range(n):
            h = target * (i + 1) / n
            self.brick(
                "Roof stair",
                [x, y + i * 0.31, z + h / 2 - 0.138 - 0.001 * i],
                [w + 0.001 * i, 0.311, h + 0.276 + 0.002 * i],
                self.mat(),
                CUT,
            )
            self.brick(
                "Stair nose",
                [x, y + i * 0.31 - 0.121, z + h - 0.032],
                [w + 0.016, 0.114, 0.078],
                self.mat(1),
                LEDGE,
            )
        self.brick(
            "Top landing",
            [x, y + n * 0.31 + 0.46, z + target / 2 - 0.054],
            [w, 1.54, target + 0.072],
            stone,
            LEDGE,
        )


def visitor(s, label, color, k):
    r = s.r
    skin = V([0.37, 0.166, 0.085]) * r.uniform(0.781, 1.156)
    mat = [stone * 0.67, cedar, TEAL, verd, roof, red][(k + 1) % 6]
    # A separate, asymmetric wrap and trailing edge break the tubular outline.
    z, rad = V(
        [
            [0.114, 0.245],
            [0.21, 0.239],
            [0.517, 0.187],
            [0.88, 0.139],
            [0.921, 0.154],
            [0.97, 0.143],
            [1.18, 0.194],
            [1.34, 0.209],
            [1.399, 0.135],
            [1.413, 0.087],
        ]
    ).T
    a, zs = np.meshgrid(lin(0, pi * 2, 23), z)
    R = rad[:, None] * (1 + 0.062 * cos(9 * a + 1.48 * zs) + 0.045 * sin(4 * a + 3.77 * zs))
    s.grid(
        label, CLOTH, xyz(0.75 * R * cos(a), R * sin(a), zs + 0.013 * cos(a * 7 + zs)), a * 0.166, zs, color
    )
    s.profile(label, [0, 0, 0], [(0.154, 0.874), (0.158, 0.951), (0.156, 0.962)], cedar * 0.621, WOOD, 14)
    s.ball(label, [0, 0, 1.548], [0.116, 0.1, 0.148], skin, 12)
    s.bar(label, [0, 0, 1.3], [0, 0, 1.49], 0.07, skin, CLAY, 9)
    s.ball(label, [-0.108, 0, 1.552], [0.024, 0.024, 0.033], skin, 7)
    for side in (-1, 1):
        P = V([0.0, 0.174 * side, 1.29])
        q = V([-0.059, 0.226 * side, 1.062])
        s.bar(label, P, q, 0.088, color * 0.929, CLOTH, 9, 0.068)
        tip = (
            V([-0.257, 0.135 * side, 1.07 + 0.116 * sin(k + side)])
            if (k + side) % 3 == 0
            else V([-0.103, 0.231 * side, 0.841])
        )
        s.bar(label, q, tip, 0.062, skin, CLAY, 7, 0.041)
        s.ball(label, tip, [0.043, 0.045, 0.081], skin, 7)
        s.ball(label, [-0.103, 0.045 * side, 1.566], [0.011, 0.013, 0.006], dark, 6)
        s.ball(label, [0.091 * side - 0.051, 0.089 * side, 0.054], [0.132, 0.059, 0.053], cedar * 0.42, 8)
        s.bar(
            label, [0.091 * side, 0.089 * side, 0.048], [0, 0.087 * side, 0.32], 0.054, skin, CLAY, 8, 0.063
        )
    s.profile(
        label,
        [0.007, 0, 1.538],
        [(0.108, 0.029), (0.119, 0.087), (0.093, 0.141), (0.037, 0.169), (0.003, 0.171)],
        mat,
        FLAX,
        12,
        0.043,
    )
    a, b = np.meshgrid(lin(-2.14, 1.89 + k * 0.093, 21), lin(0, 1, 12))
    h = 1.395 + 0.09 * cos(a) - b * (0.68 + 0.225 * cos(a * 2.53 + 0.76 * k))
    R = 0.15 + 0.083 * sin(pi * b) ** 0.49 + 0.041 * b + 0.02 * cos(a * 8 + 4 * b)
    s.grid(
        label,
        CLOTH,
        xyz(0.78 * R * cos(a), 1.093 * R * sin(a), h),
        a * 0.19,
        h,
        mat * (0.836 + 0.115 * cos(7 * a + 2 * b))[..., None],
    )
    if k % 2:
        s.ball(label, [-0.074, 0, 1.47], [0.079, 0.091, 0.106], cedar * 0.48, 9)


def scatter(s, area, n, slope=0):
    w, d = area
    for j in range(4):
        s.solid(
            "Flint" + str(j),
            LEDGE,
            [0, 0, 0],
            [0.159, 0.127, 0.097],
            c=stone * s.r.uniform(0.68, 1.0),
            rounding=0.22,
            rough=0.073,
            n=2,
        )
    for j in range(n):
        x, y = s.r.uniform([-w * 0.5, -d * 0.5], [w * 0.5, d * 0.5])
        if abs(x) < 1.14:
            continue
        s.at("Flint" + str(j % 4), [x, y, slope * y], s.r.uniform(-pi, pi), s.r.uniform(0.217, 0.941))
