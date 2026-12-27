"""One room in the ground frame. A hanging bronze lamp, low chair, figure and open jar."""

from functools import lru_cache

import numpy as np

from mesh import V, X, Y, Z, ry, smooth, unit
from noon import flame
from scene import Set, group, xyz

POWER = (0.671, 1.0, 1.208)
ANCHOR = V([-0.754, -0.173, 2.626])
CENTER = V([-0.91, -0.467, 0])
PIVOT = V([0.12, 0.245, 0])
FEET = V([1.012, 0.46, 0])
MOUTH = 0.758
WATER = V([-0.756, -1.504, 1.358]), CENTER + Z * 0.762, 54.0
LAMP = V([-1.31, -1.32, 1.54]), V([-0.894, -0.13, 1.364]), 52.0
SEAT = V([-0.71, -1.527, 0.654]), PIVOT + 0.436 * Z, 44.0


def motion(t, level=2):
    p = POWER[level - 1]

    def ring(freq, b, start=0.0):
        u = max(0, t - 0.34 - start)
        return (
            p
            * smooth(0, 0.258, u)
            * np.exp(-b * u)
            * np.sin(2 * np.pi * freq * u)
            * (1 - smooth(4.3, 5.38, u))
        )

    # Natural period of the free lamp uses the hook-to-bowl lever arm.
    lamp = (
        ring(np.sqrt(9.81 / 1.274) / (2 * np.pi), 0.46, 0.074) * 0.305
        + ring(1.38, 1.14) * 0.037
    )
    chair = ring(1.68, 1.29, 0.127) * 0.088 + ring(2.93, 1.81) * 0.035
    torso = 0.096 * ring(0.833, 0.923, 0.214) + 0.067 * ring(1.73, 1.176, 0.048)
    wave = 0.027 * ring(1.427, 0.574, 0.146) + 0.012 * ring(2.8, 1.179)
    yaw = 0.0074 * ring(2.1, 1.182) + 0.00232 * ring(3.2, 1.23)
    return lamp, chair, torso, wave, yaw


def camera(t, level=2, moving=False):
    a = motion(t, level)[-1] if moving else 0.0
    return [0, -4.251, 2.13], [0.015 + 4.13 * a, 0, 0.884 + 1.12 * a], 38.0


def water(t, level):
    a, r = np.meshgrid(np.linspace(0, 2 * np.pi, 81), np.linspace(0.0001, 0.222, 21))
    x = r * np.cos(a)
    y = r * np.sin(a)
    w = motion(t, level)[3]
    z = w * (
        1.14 * x / 0.222
        + 0.31 * np.sin(8 * y - 9 * t)
        + 0.157 * np.cos(46 * x + 32 * y - 6 * t)
        + 0.119 * np.cos(61 * r + 8 * t)
    )
    return xyz(x, y, z) + CENTER + MOUTH * Z


@lru_cache(4)
def house(seed):
    s = Set(seed)
    for j in range(9):
        for i in range(-5, 6):
            s.block(
                [0.803 * i + (0.2 if j % 2 else 0), j * 0.763 - 3.62, -0.0925],
                [0.803, 0.763, 0.185],
                s.rng.choice(["stone", "sandy", "buff"]),
                0.013,
            )
    s.node = "back"
    for j in range(10):
        for k in range(-6, 6):
            x = k * 0.612 - 0.149
            if k in [1, 2, 3, 4] and j < 7:
                continue
            s.block(
                [x, 2.31, 0.352 * (j + 0.5)],
                [0.612, 0.556, 0.352],
                s.rng.choice(["stone", "lime", "pearl"]),
                0.027,
            )
    s.block([1.372, 2.01, 2.601], [3.0, 0.362, 0.27], "cedar", 0.012)
    for i in range(11):
        s.block([0.298, -2.77 + i * 0.692, 3.096], [6.16, 0.17, 0.202], "oak", 0.016)
    for z in [0.41, 1.63, 2.415]:
        s.block([-1.94, 1.884, z], [1.248, 0.333, 0.073], "cedar", 0.007)
    for x in (-2.368, -1.533):
        s.block([x, 1.912, 1.312], [0.07, 0.143, 2.624], "oak", 0.005)
    for j in range(3):
        x = -2.336 + j * 0.362
        for z in [0.448, 1.667]:
            height = s.rng.uniform(0.254, 0.55)
            h = V([x, 1.788, z])
            s.spin(
                h,
                Z,
                [
                    (0, 0.065),
                    (0.066, 0.094),
                    (0.153, 0.117),
                    (height * 0.736, 0.096),
                    (height - 0.038, 0.038),
                    (height, 0.043),
                ],
                s.rng.choice(["rim", "jar", "clay"]),
                20,
            )
    s.block([0.4, 6.571, 1.34], [12, 0.19, 4.8], "shade")
    for k in range(9):
        s.block([0.4, 6.19, 0.179 + 0.358 * k], [10, 0.48, 0.358], "stone", 0.021)
    s.block([0.41, 4.81, -0.078], [8.7, 5.14, 0.153], "lime")
    s.block([2.11, 4.481, 1.38], [0.401, 0.63, 2.76], "cedar")
    s.node = "jar"
    s.spin(
        CENTER,
        Z,
        [
            (0, 0),
            (0, 0.143),
            (0.042, 0.147),
            (0.132, 0.165),
            (0.376, 0.292),
            (0.495, 0.305),
            (0.601, 0.299),
            (0.704, 0.268),
            (0.766, 0.262),
            (0.798, 0.273),
            (0.809, 0.26),
            (0.811, 0.222),
            (0.792, 0.218),
            (0.752, 0.219),
            (0.716, 0.231),
            (0.346, 0.132),
            (0.17, 0),
        ],
        "jar",
        52,
    )
    for h, r in [
        (0.098, 0.165),
        (0.555, 0.304),
        (0.576, 0.305),
        (0.736, 0.267),
        (0.789, 0.27),
    ]:
        s.ring(CENTER + Z * h, Z, r, 0.006, "rim", 48, 5)
    for side in [-1, 1]:
        s.ring(CENTER + 0.292 * X * side + 0.65 * Z, Y, 0.094, 0.019, "clay", 26)
    return s.pack()


@lru_cache(4)
def hanging(seed):
    s = Set(seed)
    s.node = "chains"
    bowl = V([0.0, 0.0, -1.274])
    top = -0.814 * Z
    s.rod(V([0, 0, 0]), top, 0.008, "bronze")
    for i in range(22):
        s.ring(
            -Z * (0.037 * i + 0.018), X if i % 2 else Y, 0.021, 0.004, "bronze", 10, 5
        )
    for a in np.arange(3) * 2 * np.pi / 3:
        end = bowl + 0.113 * V([np.cos(a), np.sin(a), 0.24])
        s.rod(top, end, 0.0048, "bronze", 8)
        s.ring(end, Z, 0.013, 0.0031, "gold", 8, 5)
    s.node = "dish"
    s.spin(
        bowl,
        Z,
        [
            (-0.117, 0.002),
            (-0.107, 0.018),
            (-0.076, 0.011),
            (-0.05, 0.066),
            (-0.031, 0.094),
            (0.018, 0.119),
            (0.025, 0.123),
            (0.029, 0.12),
            (0.023, 0.108),
            (-0.016, 0.076),
            (-0.018, 0),
        ],
        "bronze",
        38,
    )
    s.ring(bowl + 0.009 * Z, Z, 0.119, 0.005, "gold")
    s.rod(bowl + Z * 0.001, bowl + Z * 0.031, 0.0091, "pitch")
    return s.pack()


@lru_cache(4)
def chair(seed):
    s = Set(seed)
    s.node = "seat"
    for j in [-1, 1]:
        for k in [-1, 1]:
            x = j * 0.187
            y = k * 0.177
            leg = [
                (0, 0.031),
                (0.021, 0.034),
                (0.038, 0.026),
                (0.281, 0.027),
                (0.301, 0.036),
                (0.326, 0.033),
                (0.353, 0.032),
                (0.385, 0.032),
            ]
            if k == 1:
                leg += [(0.847, 0.029), (0.859, 0.042), (0.879, 0.039), (0.907, 0)]
            s.spin(PIVOT + V([x, y, 0]), Z, leg, "oak", 18)
        s.rod(
            PIVOT + V([j * 0.187, -0.17, 0.165]),
            PIVOT + V([j * 0.187, 0.17, 0.165]),
            0.017,
            "cedar",
        )
        s.block(PIVOT + V([0, j * 0.177, 0.37]), [0.369, 0.048, 0.074], "oak", 0.006)
        s.block(PIVOT + V([j * 0.187, 0, 0.37]), [0.048, 0.371, 0.074], "oak", 0.006)
    for j in range(4):
        s.block(
            PIVOT + V([0, j * 0.088 - 0.146, 0.424]),
            [0.436, 0.087, 0.032],
            "pine",
            0.008,
        )
    for i in range(4):
        s.rod(
            PIVOT + V([0.084 * i - 0.126, 0.177, 0.44]),
            PIVOT + V([0.084 * i - 0.126, 0.177, 0.774]),
            0.012,
            "pine",
            12,
        )
    s.block(PIVOT + Y * 0.177 + Z * 0.791, [0.367, 0.044, 0.076], "cedar", 0.006)
    return s.pack()


def robe(s, rings, color, crease, n=65):
    heights, rxs, rys = V(rings).T
    a, z = np.meshgrid(
        np.linspace(0, 2 * np.pi, n), np.linspace(min(heights), max(heights), 55)
    )
    r = np.interp(z, heights, rxs)
    b = np.interp(z, heights, rys)
    pleat = crease * (
        np.sin(13 * a + 1.44 * z)
        + 0.66 * np.sin(17 * a - 3.23 * z)
        + 0.287 * np.cos(27 * a + 3 * z)
    )
    s.grid(
        FEET
        + xyz(
            (r + pleat) * np.cos(a),
            (b + pleat) * np.sin(a),
            z
            + 0.048 * pleat
            + 0.024 * np.cos(a * 3 + z * 0.64) * smooth(0.48, 0.204, z),
        ),
        "woven" if not color else color,
    )


@lru_cache(4)
def listener(seed):
    s = Set(seed)
    s.node = "listener"
    rng = s.rng
    for side in [-1, 1]:
        ankle = FEET + 0.131 * side * X
        s.oval(ankle + 0.059 * Y + 0.053 * Z, [0.055, 0.131, 0.047], "skin")
        s.oval(
            ankle + 0.059 * Y + 0.015 * Z, [0.061, 0.141, 0.0145], "umber", power=0.81
        )
        s.ring(ankle + 0.104 * Z, Z, 0.043, 0.006, "shade")
        s.spin(
            ankle,
            Z,
            [(0.053, 0.041), (0.167, 0.039), (0.321, 0.061), (0.62, 0.052)],
            "skin",
        )
        hip = FEET + 0.236 * side * X + 0.967 * Z
        shoulder = FEET + X * 0.178 * side + 1.391 * Z
        elbow = hip + 0.099 * Z + 0.031 * Y
        palm = hip + 0.224 * Y - 0.157 * Z + 0.046 * X * side
        s.rod(shoulder, elbow - 0.023 * Z, 0.076, "woven", 20, 0.067)
        s.oval(elbow, [0.063, 0.066, 0.071], "skin")
        s.rod(elbow, palm, 0.052, "skin", 20, 0.033)
        s.oval(palm, [0.034, 0.046, 0.062], "skin")
        for i in range(4):
            s.rod(
                palm + 0.016 * (i - 1.5) * Y - 0.031 * Z,
                palm + 0.019 * (i - 1.5) * Y - 0.098 * Z - 0.013 * side * X,
                0.009,
                "skin",
                8,
            )
        s.oval(shoulder, [0.079, 0.09, 0.065], "woven")
    robe(
        s,
        [
            (0.18, 0.241, 0.172),
            (0.33, 0.217, 0.158),
            (0.558, 0.191, 0.142),
            (0.747, 0.194, 0.139),
            (0.932, 0.181, 0.136),
            (1.02, 0.146, 0.124),
            (1.122, 0.164, 0.131),
            (1.22, 0.181, 0.127),
            (1.376, 0.199, 0.139),
            (1.435, 0.179, 0.102),
            (1.478, 0.062, 0.069),
        ],
        "",
        0.012,
    )
    robe(
        s,
        [(0.993, 0.162, 0.138), (1.009, 0.163, 0.142), (1.073, 0.162, 0.142)],
        "umber",
        0.002,
        42,
    )
    s.rod(FEET + Z * 1.408, FEET + Z * 1.612, 0.066, "skin")
    head = FEET + 0.026 * Y + 1.602 * Z
    s.oval(head, [0.093, 0.103, 0.123], "skin", n=28)
    s.oval(head - 0.029 * Y + 0.028 * Z, [0.105, 0.111, 0.118], "hair", n=30)
    for i in range(133):
        a = rng.uniform(0, 2 * np.pi)
        z = rng.uniform(-0.058, 0.135)
        r = np.sqrt(max(0, 1 - ((z - 0.035) / 0.129) ** 2))
        s.oval(
            head + V([0.099 * np.cos(a) * r, -0.028 + 0.109 * np.sin(a) * r, z]),
            rng.uniform(0.011, 0.026, 3),
            "hair",
            n=8,
            b=5,
        )
    # Short woollen mantle, uneven hem with the opening toward the chest.
    u, q = np.meshgrid(np.linspace(-0.522, 3.664, 69), np.linspace(0, 1, 43))
    a = -u
    border = 1.04 - 0.084 * np.cos(a * 2.1) + 0.165 * np.cos(a - 0.461)
    z = 1.492 - q * (1.492 - border)
    w = np.sin(10 * a + q * 3.2) + 0.416 * np.cos(21 * a - 2.6 * q)
    r = 0.089 + 0.129 * smooth(1.50, 1.436, z) + 0.021 * q + 0.011 * w
    capx = 0.086 + 0.207 * smooth(1.50, 1.424, z) + 0.021 * q + 0.013 * w
    s.grid(
        FEET
        + xyz(
            capx * np.cos(a),
            r * np.sin(a) + 0.019,
            z - 0.026 * smooth(0, 0.17, q) * np.cos(a) ** 2,
        ),
        "indigo",
    )
    return s.pack()


def geometry(t, level=2, seed=87, moving=False):
    swing, rock, body, _, _ = motion(t, level)

    def move(part, base, R, origin):
        v, f = part
        a = v.copy()
        a[:, :3] = origin + (v[:, :3] - base) @ R.T
        a[:, 3:6] = v[:, 3:6] @ R.T
        return a, f

    lamp = move(hanging(seed), V([0, 0, 0]), ry(swing), ANCHOR)
    tilt = PIVOT + 0.218 * X * np.sign(rock)
    seat = move(chair(seed), tilt, ry(rock), tilt)
    v, f = listener(seed)
    human = v.copy()
    _x, _y, z = (v[:, :3] - FEET).T
    a = smooth(0.146, 1.52, z) * body
    human[:, 0] += a * z
    human[:, 1] += 0.147 * a * z
    human[:, 2] -= 0.45 * a * a * z
    human[:, 3:6] = unit(v[:, 3:6] + xyz(a * v[:, 5], 0, -a * v[:, 3]))
    s = Set(seed)
    s.grid(water(t, level), "water")
    fire = ANCHOR + ry(swing) @ V([0, 0, -1.244])
    flame(s, fire, 0.757)
    return (
        group(house(seed), seat, lamp, (human, f), s.pack()),
        camera(t, level, moving),
        7,
        [fire + Z * 0.049],
        [],
    )
