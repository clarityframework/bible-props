from street import goods
from craft import *
from outer import column


def small():
    s = Site(761)
    r = s.r
    s.jar()
    x, y = np.meshgrid(lin(-25, 25, 55), lin(-38, 38, 112))
    z = 0.104 * y
    tint = (
        V([0.689, 0.541, 0.393])
        * (0.896 + 0.115 * sin(0.61 * x - 2 * y) + r.uniform(-0.186, 0.09, z.shape))[..., None]
    )
    s.grid("Steep lane", SOIL, xyz(x, y, z), x, y, tint)
    s.brick("Lower bank", [0, 0, -5.36], [49.99, 75.96, 2], DUST * 0.731)
    for sign in (-1, 1):
        for j in range(8):
            py = -31.3 + j * 8.939 + sign * 1.01
            w = r.uniform(5.69, 7.14)
            d = r.uniform(6.71, 7.779)
            height = r.uniform(3.056, 3.82)
            edge = sign * (1.283 + 0.176 * cos(py * 0.47) + 0.13 * sin(py * 0.28))
            if sign < 0 and j == 4:
                edge -= 2.04
            px = edge + sign * w * 0.5
            floor = py * 0.104
            s.building(
                "Lower house",
                [px, py, floor],
                w,
                d,
                height,
                r.uniform(0.738, 1.166),
                True,
                -1,
                j == 4 and sign < 0,
            )
            s.brick(
                "Terrace foot", [px, py, floor - 1.121], [w + 0.083, d + 0.321, 1.103], DUST * 0.71, LEDGE
            )
            s.brick(
                "Wooden door",
                [edge, py, floor + 1.08],
                [0.167, 1.313, 2.129],
                cedar * r.uniform(0.55, 0.86),
                WOOD,
            )
            for f in (-1, 1):
                for tier in range(6):
                    s.brick(
                        "Door block",
                        [edge, py + 0.816 * f, floor + 0.355 * tier + 0.176],
                        [0.326, 0.297, 0.341],
                        s.mat(),
                        CUT,
                    )
            s.brick("Lintel", [edge, py, floor + 2.284], [0.434, 2.293, 0.318], s.mat(1), CUT)
            s.brick(
                "Threshold", [edge - 0.139 * sign, py, floor + 0.026], [0.466, 1.911, 0.142], s.mat(), CUT
            )
            s.lamp([edge - 0.179 * sign, py - 0.589, floor + 0.096])
            for z in (0.782, 1.71):
                s.brick("Rail", [edge - 0.1 * sign, py, floor + z], [0.067, 1.291, 0.098], cedar, WOOD)
            s.at("Jar", [edge - 0.283 * sign, py + 1.619, floor + 1.619 * 0.104 - 0.003], 1.21, 1.237)
            if j % 3 != 0:
                for m in range(2 + j % 3):
                    s.at(
                        "Jar",
                        [px - 1.76 + m * 0.553, py - 1.724, floor + height + 0.262],
                        j + m,
                        r.uniform(0.79, 1.53),
                    )
                if j % 2:
                    s.awning(
                        "Roof shade",
                        [px + 0.242, py + 0.147, floor + height + 2.417],
                        w * 0.641,
                        3.69,
                        [stone, RUSSET, red, DUST, TEAL][(j + sign) % 5],
                        0.427,
                    )
                    for a in (-1, 1):
                        for b in (-1, 1):
                            P = V([px + 0.242 + w * 0.312 * a, py + 0.147 + 1.799 * b, floor + height])
                            s.bar("Roof pole", P, P + Z * (2.476 + 0.2 * b), 0.06, cedar, WOOD)
                else:
                    for i in range(9):
                        q = V([px - 0.41, py + 1.55 - 0.189 * i, floor + height + 0.357])
                        s.bar(
                            "Roof bundles",
                            q - 1.44 * X,
                            q + 1.44 * X,
                            0.095,
                            ochre * s.r.uniform(0.61, 1.0),
                            WOOD,
                            7,
                        )
            if j % 3 == 0:
                s.building(
                    "Attic",
                    [px + sign * 0.57, py + 0.72, floor + height + 0.263],
                    w * 0.703,
                    d * 0.653,
                    3.006,
                    0.85,
                    True,
                )
            if j == 4 and sign < 0:
                here = py - 2.841
                s.steps([edge + 0.634, here, floor - 0.279], height + 0.546, n=19)
                s.brick(
                    "Upper gangway",
                    [edge, py + 3.709, floor + height + 0.262],
                    [1.72, 1.19, 0.212],
                    stone,
                    LEDGE,
                )
                s.at("Jar", [edge - 0.658, py + 2.318, floor + height + 0.262], 1.0, 1.03)
            if j % 2:
                s.vine(V([edge, py + 1.4, floor + height]), num=95)
                s.vine(V([edge, py + 2.0, floor + height - 0.23]), num=67)
            if j in (2, 5):
                s.brick("Rafter crossing", [0, py - 2.69, floor + 3.07], [4, 0.113, 0.135], cedar, WOOD)
                for k in range(6):
                    s.vine(V([-1.53 + k * 0.6, py - 2.69, floor + 3.091]), num=31)
            s.building("Back lot", [px + 11 * sign, py, floor], 8.42, d, 4.876, 0.881, False)
    scatter(s, [5, 69], 637, 0.104)
    for i in range(130):
        y = i * 0.515 - 33
        for sign in (-1, 1):
            x = sign * (1.024 + 0.103 * cos(y))
            s.solid("Gutter", LEDGE, [x, y, y * 0.104], [0.179, 0.478, 0.078], c=s.mat(), n=1, rough=0.035)
    return s.attach(LANE)


def wealthy():
    s = Site(762)
    r = s.r
    s.jar()
    s.brick("Parcel", [0, 0, -1.41], [60, 57, 2.58], DUST, SOIL)
    s.pave([0, 0, 0], 24.0, 25.0, edge=1.08)
    for side in [-1, 1]:
        s.building("Long wing", [side * 9.251, 0.0, 0], 5.489, 15.0, 4.174, 1.18, True)
        s.building("Flanking wing", [side * 6, -10, 0], 11.986, 4.99, 4.174, 0.941, True, -1)
        for j in range(3):
            y = (j - 1) * 4.06
            s.brick("Wing door", [side * 6.487, y, 1.12], [0.099, 1.267, 2.24], cedar * 0.723, WOOD)
            s.brick("Cut lintel", [side * 6.487, y, 2.42], [0.305, 1.834, 0.33], stone, CUT)
            for sign in (-1, 1):
                s.brick(
                    "Jamb", [side * 6.487, y + sign * 0.714, 1.11], [0.291, 0.14, 2.22], marble * 0.877, CUT
                )
        if side < 0:
            continue
        s.building("Roof room", [side * 9.5, 2.02, 4.452], 4.404, 8.63, 3.58, 1.0, True)
    s.building("Reception", [0, 10, 0], 24.0, 4.98, 4.34, 1.16, True)
    s.building("Solar", [-1, 10, 4.61], 12.81, 4.19, 3.355, 1.113, True)
    s.steps([-5.85, -5.918, 0], 4.433, n=24)
    column(s, "Courtyard column", 3.631, 0.203, True, leaves=True)
    for k in range(5):
        x = (k - 2) * 2.604
        s.at("Courtyard column", [x, 4.822, 0.149])
        if k != 2:
            s.brick("Red plaster", [x, 7.46, 1.35], [1.84, 0.066, 2.423], red * 0.993)
            s.brick("Panel field", [x, 7.397, 1.513], [1.527, 0.074, 1.251], DUST * 0.814)
            for side in (-1, 1):
                s.brick("Panel line", [x + side * 0.714, 7.352, 1.531], [0.04, 0.062, 1.213], marble)
        if k % 2:
            s.lamp([x - 0.43, 4.41, 0.150])
    s.brick("Colonnade", [0, 5.92, 0.076], [12.87, 3.163, 0.15], marble, CUT)
    s.brick("Portico beam", [0, 4.86, 3.961], [12.861, 0.526, 0.459], marble, CUT)
    for j in range(23):
        s.brick("Portico joist", [(j - 11) * 0.567, 5.837, 4.186], [0.135, 3.83, 0.251], cedar, WOOD)
    s.brick("Patio roof", [0, 5.783, 4.362], [12.892, 3.86, 0.171], LIME, SOIL)
    s.brick("Cistern curb", [0, -0.871, 0.12], [3.486, 3.197, 0.24], marble, CUT)
    s.brick("Cistern cut", [0, -0.871, 0.245], [3.14, 2.88, 0.046], dark, LEDGE)
    s.brick("Still water", [0, -0.871, 0.277], [3.082, 2.815, 0.011], V([0.079, 0.159, 0.141]), 15)
    for sign in (-1, 1):
        for i in range(24):
            s.brick(
                "Border pattern",
                [sign * 2.193, (i - 12) * 0.2 - 0.9, 0.007],
                [0.189, 0.192, 0.019],
                red if i % 2 else dark,
            )
            s.brick(
                "Border pattern",
                [(i - 12) * 0.2, -0.909 + sign * 2.391, 0.007],
                [0.189, 0.191, 0.019],
                marble if i % 2 else dark,
            )
        for i in range(3):
            s.at(
                "Jar", [sign * (3.221 + 0.447 * i), 6.904, 0.150], r.uniform(0, 6), r.uniform(0.931, 1.642)
            )
    for j in range(6):
        s.bar(
            "Vine arbor",
            [3.211, -6.72 + j * 0.71, 2.87],
            [6.58, -6.72 + j * 0.71, 2.87],
            0.052,
            cedar,
            WOOD,
        )
        for i in range(4):
            s.vine(V([3.62 + i * 0.811, -6.72 + j * 0.71, 2.88]), num=49)
    for y in [-6.718, -3.164]:
        s.bar("Arbor upright", [3.276, y, 0], [3.276, y, 2.954], 0.077, cedar, WOOD)
    for sign in (-1, 1):
        for y in range(-20, 22, 10):
            s.building("Adjacent roof", [sign * 21, y, 0], 8.885, 8.699, r.uniform(3.669, 7.8), 0.83, False)
    return s.attach(COURT)
