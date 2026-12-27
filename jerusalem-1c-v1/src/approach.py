"""North approach, open city gate and a festival encampment."""

from street import goods
from craft import *
from district import turret


def entrance():
    s = Site(763)
    r = s.r
    s.brick("Gate terrace", [0, 0, -0.783], [92, 64, 1.51], LIME * 0.869, SOIL)
    scatter(s, [62, 55], 1370)
    s.pave([0, -2, 0], 6.0, 38.0, edge=1.14)
    s.brick("Bedding", [0, -2, -0.107], [5.997, 37.995, 0.2], DUST * 0.86, SOIL)
    for sign in [-1, 1]:
        x = sign * 7.37
        turret(s, x, 0, 0, 9.48, 15.6)
        for y in [-4.742, 4.742]:
            for j in range(19):
                s.dressed("Tower courses", [x - 4.73, y, (j + 0.5) * 0.651], 9.46, 0.651)
            for dx in (-1, 1):
                for j in range(15):
                    s.brick(
                        "Tower corner",
                        [x + dx * 4.31, y, (j + 0.5) * 0.711],
                        [0.967, 0.36, 0.695],
                        s.mat(1),
                        CUT,
                    )
        a = sign * 23.431
        s.brick("Wall", [a, 0, 1.034], [23.1, 3.62, 17.612], stone, CUT)
        s.brick("Battlement", [a, 0, 10.087], [23.17, 3.89, 0.622], stone, LEDGE)
        for j in range(8):
            s.brick("Merlon", [sign * (13.313 + j * 2.71), 0, 10.93], [1.651, 3.02, 1.31], s.mat(1), CUT)
        for k in range(8):
            s.brick(
                "Threshold pier", [sign * 2.375, 0, 0.256 + k * 0.518], [0.589, 8.54, 0.509], s.mat(), CUT
            )
        # Doors folded back inside the passage.
        for j in range(11):
            s.brick(
                "Gate leaves",
                [sign * 2.03, -2.811 + j * 0.21, 2.08],
                [0.186, 0.204, 4.134],
                cedar * r.uniform(0.57, 1.047),
                WOOD,
            )
        for z in (0.412, 1.865, 3.731):
            s.brick("Strap", [sign * 1.918, -1.747, z], [0.087, 2.318, 0.138], dark * 0.67, BRONZE)
            for j in range(5):
                s.ball("Stud", [sign * 1.871, -2.566 + j * 0.401, z], [0.053, 0.053, 0.054], cedar, 7, BRONZE)
        for y in (-4.49, 4.49):
            s.brick("Lamp block", [sign * 2.081, y, 0.522], [0.537, 0.642, 1.044], LIME, CUT)
            s.lamp([sign * 2.081, y, 1.045])
    s.arch("Barrel entry", [0, 0, 4.108], X, 2.084, 0.672, 8.19, LIME, CUT, 23)
    for sign in (-1, 1):
        s.arch("Outer key blocks", [0, 4.182 * sign, 4.108], X, 2.085, 0.709, 0.482, marble, CUT, 23)
        for j in range(6):
            s.brick(
                "Spandrel",
                [sign * (2.642 - j * 0.147), 0, 4.371 + j * 0.338],
                [0.26 + j * 0.294, 8.233, 0.346],
                LIME,
                LEDGE,
            )
    s.brick("Wall walk", [0, 0, 8.531], [6.579, 8.366, 4.287], stone, CUT)
    s.brick("Parapet sill", [0, 0, 10.763], [6.631, 8.769, 0.419], marble, CUT)
    for k in range(4):
        s.brick("Entry crown", [(k - 1.5) * 1.669, 0, 11.386], [0.919, 8.38, 1.056], s.mat(1), CUT)
    s.jar()
    for k in range(4):
        s.building(
            "Gatehouses",
            [(k % 2 * 2 - 1) * 9.917, -11.612 - (k // 2) * 10.0, 0],
            7.783,
            8.812,
            3.671 + r.random() * 2.58,
            0.979,
            True,
            1,
        )
        s.at("Jar", [3.639, -8.43 - k * 0.59, 0.003], 1.2, 1.349)
    for j in range(6):
        visitor(s, "Passer" + str(j), [stone, cedar, TEAL, RUSSET, red, verd][j], j)
        s.at(
            "Passer" + str(j),
            [
                r.choice([-1.0, 1.0]) * r.uniform(2.02, 2.81),
                r.choice([-1.0, 1.0]) * r.uniform(6.0, 16.0),
                0.002,
            ],
            r.uniform(-pi, pi),
        )
    return s.attach(GATE)


def sheep(s, name, k):
    wool = stone * (0.722 + 0.077 * k)
    hide = cedar * 0.57 if k % 2 else DUST
    # Rump at -X, head at +X. Split hooves and paired hocks rest on Z=0.
    s.ball(name, [0, 0, 0.644], [0.579, 0.228, 0.331], wool, 14)
    r = s.r
    for i in range(65):
        a = i * 2.396
        v = 0.1 + i / 66 * 1.73
        p = V([0.486 * cos(a) * sin(v), 0.179 * sin(a) * sin(v), 0.648 + 0.275 * cos(v)])
        s.ball(name, p, [0.127, 0.079, 0.094], wool * r.uniform(0.781, 1.12), 6)
    s.bar(name, [-0.44, 0, 0.711], [-0.613, 0, 0.323], 0.116, wool, FLAT, 8, 0.06)
    head = V([0.682, 0.022, 0.82 + 0.068 * k])
    s.bar(name, [0.25, 0, 0.681], head, 0.199, wool, FLAT, 10, 0.11)
    s.ball(name, head, [0.168, 0.124, 0.153], hide, 12)
    s.ball(name, head + [0.122, 0, -0.111], [0.124, 0.096, 0.111], hide * 0.844, 12)
    for sign in (-1, 1):
        s.ball(name, head + [0.214, 0.043 * sign, -0.142], [0.028, 0.023, 0.019], dark * 0.271, 8)
        s.ball(name, head + [0.083, 0.096 * sign, 0.027], [0.024, 0.022, 0.024], void * 0.31, 9)
        s.bar(
            name,
            head + [-0.06, 0.06 * sign, 0.07],
            head + [-0.139, 0.269 * sign, -0.028],
            0.067,
            hide,
            FLAT,
            10,
            0.016,
        )
        for f in (-1, 1):
            p = V([f * 0.34, 0.115 * sign, 0.571])
            m = V([f * 0.329 - 0.061 * sign, 0.128 * sign, 0.294])
            q = V([f * 0.34 - 0.029 * sign, 0.131 * sign, 0.071])
            s.bar(name, p, m, 0.101, wool, FLAT, 8, 0.06)
            s.bar(name, m, q, 0.052, hide, FLAT, 8, 0.033)
            for a in (-1, 1):
                s.ball(name, q + [0.031, 0.022 * a, -0.026], [0.063, 0.023, 0.045], dark * 0.427, 8)
    s.bar(name, head + [-0.195, 0, -0.076], head + [-0.154, 0, -0.059], 0.171, cedar * 0.722, FLAX, 13, 0.168)


def tent(s, name, color):
    x, y = np.meshgrid(lin(-1, 1, 28), lin(-1, 1, 18))
    ridge = 2.435 - 0.23 * (1 - y * y)
    z = ridge - 1.423 * abs(x) - 0.23 * sin(pi * abs(x)) + 0.041 * sin(17 * y - 4 * x)
    tint = (0.853 + 0.052 * cos(34 * y) + 0.024 * cos(12 * x)) * (
        1 - 0.429 * ((abs(y - 0.51) < 0.088) | (abs(y + 0.47) < 0.089))
    )
    s.grid(name, FLAX, xyz(2.52 * x, 2.021 * y, z), x * 2.52, y * 2.021, color * tint[..., None])
    for a in [-1, 1]:
        edge = xyz(2.52 * a, y[:, 0] * 2.021, z[:, 0 if a < 0 else -1])
        s.grid(
            name,
            FLAX,
            np.stack([edge, edge * V([0.977, 1, 0]) + Z * 0.041]),
            y[:, 0] * 2,
            V([[1], [0]]),
            color * 0.78,
        )
        for pos in [-2.0, 0, 2.0]:
            p = V([2.497 * a, pos, 0.984])
            q = V([a * 3.39, pos * 1.134, 0.062])
            s.bar(name, p - Z, p + Z * 0.174, 0.044, cedar, WOOD)
            s.bar(name, p, q, 0.011, DUST, FLAT, 5)
            s.bar(name, q - Z * 0.12, q + Z * 0.15, 0.042, cedar, WOOD)
        s.bar(name, [0, a * 2, 0], [0, a * 2, 2.587], 0.053, cedar, WOOD)
    s.grid(
        name,
        FLAX,
        np.stack([xyz(x[0] * 2.52, 2.02, z[-1]), xyz(x[0] * 2.52, 2.02, 0.018)]),
        x[0] * 2.5,
        V([[0], [2.0]]),
        color * 0.63,
    )
    s.brick(name, [0, 0, 0.022], [3.79, 3.767, 0.043], color * 0.42, FLAX)
    for i in range(2):
        s.ball(name, [1.27, -1.19 + i * 0.541, 0.253], [0.676, 0.259, 0.254], DUST * 0.71, 9, CLOTH)


def smoke(s, p):
    s.bar("Ash bed", p, p + Z * 0.073, 0.543, void * 0.75, FLAT, 15)
    for k in range(7):
        a = 2.4 * k
        s.bar(
            "Embers",
            p + V([0.483 * cos(a), 0.482 * sin(a), 0.094]),
            p + Z * (0.134 + 0.04 * cos(a)),
            0.06,
            cedar * 0.341,
            WOOD,
        )
        s.ball("Glow", p + [0.098 * cos(a), 0.132 * sin(a), 0.122], [0.111, 0.173, 0.055], ochre, 6, WICK)
    s.lamps.append(p + Z * 0.32)
    s.fires.append((V(CAMP) + p).tolist())
    a, t = np.meshgrid(lin(0, pi * 2, 16), lin(0, 1, 34))
    for i in range(3):
        R = (0.064 + (0.45 + 0.092 * i) * t) * (
            1 + 0.21 * sin(3 * a - 11 * t + i) + 0.068 * cos(7 * a + 16 * t)
        )
        x = -1.331 * t * t + 0.114 * sin(16 * t + 1.27 * i) + R * cos(a)
        y = 0.38 * t + 0.11 * sin(12 * t - 2 * i) + R * sin(a)
        s.grid("Smoke", SMOKE, p + xyz(x, y, 0.168 + t * (3.21 + 0.637 * i)), a, t, stone * 0.894)


def festival():
    s = Site(764)
    s.fires = []
    r = s.r
    s.jar()
    x, y = np.meshgrid(lin(-43, 43, 78), lin(-35, 35, 66))
    q = ease((np.maximum(abs(x) / 43, abs(y) / 35) - 0.781) / 0.221)
    d = np.minimum(1.0, (0.57 + 0.19 * cos(x * 1.41 + y * 0.54) + 0.34 * sin(x * 0.29 + y * 0.6)) * q)
    g = -0.017 - 0.232 * d - 0.067 * q
    c = blend(V([0.39, 0.258, 0.148]), V([0.548, 0.416, 0.216]), q[..., None])
    c = c * (0.912 + 0.133 * cos(0.647 * x + sin(y)) + r.uniform(-0.082, 0.089, x.shape))[..., None]
    s.grid("Camp level", FLAT, xyz(x, y, g), x, y, c)
    for i, color in enumerate([cedar * 0.622, DUST * 0.872, red * 0.779, TEAL * 0.748, roof, stone * 0.85]):
        tent(s, "Shelter" + str(i), color)
    for j in range(7):
        for i in range(9):
            if 2 <= j <= 4 and 2 <= i <= 6:
                continue
            if r.random() < 0.197:
                continue
            p = V(
                [(i - 4) * 9.114 + r.uniform(-1.357, 1.357), (j - 3) * 9.649 + r.uniform(-1.2, 1.2), -0.016]
            )
            a = r.uniform(-0.677, 0.711) + (pi if j < 3 else 0)
            s.at("Shelter" + str(r.integers(6)), p, a, r.uniform(0.854, 1.083))
            s.at("Jar", p + V([1.66, -2.37, 0.016]) @ yaw(a), a, 1.032)
    for i in range(4):
        sheep(s, "Wool" + str(i), i)
    for j in range(2):
        for i in range(7):
            p = V([2.36 + i * 1.198, -3.7 + j * 3.13, -0.017]) + r.uniform(
                [-0.135, -0.193, 0], [0.127, 0.232, 0]
            )
            post = V([2.36 + i * 1.198, -3.7 + j * 3.13 + 1.98, -0.017])
            theta = pi / 2 + r.uniform(-0.399, 0.388)
            scale = r.uniform(0.818, 1.081)
            ty = (i + 2 * j) % 4
            s.at("Wool" + str(ty), p, theta, scale)
            s.bar("Tether stake", post, post + Z * 1.17, 0.055, cedar, WOOD)
            a = p + (V([0.519, 0.022, 0.716 + 0.068 * ty]) * scale) @ yaw(theta)
            for n in range(7):

                def cord(t):
                    return a + (post + Z * 0.511 - a) * t - 0.299 * sin(t * pi) * Z

                s.bar("Tether", cord(n / 7), cord((n + 1) / 7), 0.009, DUST, FLAT, 6)
        for k in (0, 1):
            s.bar(
                "Sheep rail",
                post - 7.5 * X + Z * (0.33 + k * 0.552),
                post + 0.31 * X + Z * (0.33 + k * 0.552),
                0.047,
                cedar,
                WOOD,
            )
    for i in range(4):
        visitor(s, "Traveller" + str(i), [stone, TEAL, cedar, RUSSET][i], i)
        s.at("Traveller" + str(i), [-1.51 + i * 0.719, 4.0 + 0.342 * i, 0], 1.22 * i)
    s.at("Shelter1", [-6, 2.4, 0], 0.51)
    s.at("Shelter0", [3, 7.16, 0], -0.34)
    for p in [(-4.2, -2.7), (-12.58, 8.19), (7.38, 9.1), (-19.0, -5.1)]:
        smoke(s, V([*p, 0.0]))
        for j in range(2):
            s.at("Jar", [p[0] + j * 0.62 + 0.974, p[1] - 0.338, 0], j * 1.92, 1.071)
    scatter(s, [45, 35], 983)
    return s.attach(CAMP)
