"""Public end of the square. Looking from the paving towards the hill."""

from tituli import *


def statue(s):
    s.ledges("Pedestal", [0, 0, 0], 0.904, 0.832, [(0.091, 0.126), (0, 0.691), (0.081, 0.128)], MILK)
    for sign in (-1, 1):
        s.ball("Sandals", [0.103 * sign, -0.042, 0.986], [0.077, 0.173, 0.061], PATINA, k=BRONZE)
        s.bar("Tunic", [0.101 * sign, 0.032, 0.971], [0, 0, 1.722], 0.079, PATINA, BRONZE, 11, 0.143)
    s.profile(
        "Drapery",
        [0, 0, 1.21],
        [(0.274, 0), (0.246, 0.29), (0.216, 0.74), (0.263, 1.078), (0.198, 1.28), (0.082, 1.347)],
        PATINA,
        BRONZE,
        42,
        0.067,
    )
    s.ball("Head", [0, -0.025, 2.674], [0.139, 0.154, 0.189], PATINA, k=BRONZE)
    s.ball("Locks", [0, -0.003, 2.787], [0.148, 0.151, 0.102], PATINA * 0.68, k=BRONZE)
    for sign in [-1, 1]:
        p = V([sign * 0.196, 0, 2.438])
        for q in (V([sign * 0.293, -0.135, 2.09]), V([0.206 * sign, -0.301, 2.05 + 0.21 * sign])):
            s.bar("Arm", p, q, 0.077, PATINA, BRONZE)
            s.ball("Arm", q, [0.081] * 3, PATINA, k=BRONZE)
            p = q


def temple(s):
    s.b("Temple base", [0, 7, 2.17], [24, 15, 4.34], MILK, CUT)
    s.ledges("Steps top", [0, 7, 4.32], 24.0, 15.0, [(0.25, 0.19), (0.14, 0.17), (0.41, 0.21)])
    for i in range(22):
        top = 4.89 * (i + 1) / 22
        s.b("Marble steps", [0, -9.12 + i * 0.402, 0.5 * top], [16.86, 0.403, top], WHITE * 0.91, CUT)
    for sign in (-1, 1):
        s.b("Stair wall", [sign * 8.97, -4.982, 2.44], [1.23, 9.061, 4.88], MILK, CUT)
        s.ledges(
            "Stair capping", [sign * 8.97, -4.982, 4.88], 1.23, 9.061, [(0.091, 0.181), (0.025, 0.053)]
        )
    s.b("Cell", [0, 9.42, 10.561], [23.54, 10.047, 11.45], MILK, LIME)
    s.planks([0, 4.34, 4.88], 4.98, 7.344, 16, BRONZE, PATINA)
    s.opening([0, 4.38, 4.88], 5.04, 7.34, 0.48)
    for x in np.linspace(-10.05, 10.05, 6):
        s.column([x, 0.96, 4.881], 11.4, 0.733, WHITE, 2)
    z = s.ledges(
        "Entablature",
        [0, 7.19, 16.265],
        23.21,
        14.09,
        [
            (0, 0.44),
            (0.177, 0.134),
            (0.048, 0.32),
            (0.14, 0.172),
            (0.004, 0.911),
            (0.291, 0.162),
            (0.341, 0.317),
            (0.539, 0.271),
        ],
    )
    for j in range(56):
        s.b("Dentils", [(j - 27.5) * 0.424, -0.173, z - 0.647], [0.227, 0.305, 0.248], WHITE, CALCITE)
    s.gable([0, 7.19, z], 24.753, 15.321, 3.89, WHITE)
    s.b("Shadow line", [0, -0.541, z + 0.161], [24.334, 0.314, 0.281], MILK, CALCITE)
    for i in range(-5, 6):
        p = [i * 1.66, -0.516, z + 0.361]
        s.profile(
            "Pedimental relief",
            p,
            [(0.36, 0), (0.224, 0.56), (0.279, 0.91), (0.123, 1.17)],
            MILK,
            CALCITE,
            9,
        )
        s.ball("Pedimental relief", V(p) + Z * 1.289, [0.141, 0.155, 0.178], MILK, k=CALCITE)


def curia(s):
    s.tags.add("curia_late" if s.late else "curia_early")
    x, y = 26, 20
    w = 20.43
    s.b("Curia", [x, y + 12, 12.14], [w, 24, 24.25], WHITE if s.late else MILK, BRICK if s.late else LIME)
    for i in range(9):
        s.b(
            "Senate steps",
            [x, y - 4.89 + i * 0.527, (i + 1) * 0.112],
            [11.72, 0.534, (i + 1) * 0.224],
            MILK,
            CUT,
        )
    s.b("Landing", [x, y - 0.36, 1], [11.76, 0.721, 2.02])
    for sign in [-1, 1]:
        s.b("Dado", [x + 6.651 * sign, y - 0.123, 4.704], [7.19, 0.289, 9.41], WHITE, CALCITE)
        for a in [3.95, 9.25]:
            s.b("Wall pier", [x + sign * a, y - 0.331, 6.44], [0.77, 0.377, 10.7], MILK)
    s.planks([x, y - 0.17, 2.008], 5.97, 8, 12, BRONZE, PATINA)
    s.opening([x, y - 0.222, 2.008], 6.0, 8, 0.469)
    for q in (-5.7, 0, 5.7):
        s.b("Clerestory", [x + q, y - 0.035, 16.635], [2.911, 0.217, 5.63], INK, DARK)
        s.opening([x + q, y - 0.123, 13.743], 2.961, 5.63, 0.221)
        for j in range(8):
            s.b(
                "Grille", [x + q + (j - 3.5) * 0.34, y - 0.213, 16.55], [0.047, 0.094, 5.61], PATINA, BRONZE
            )
    for z in [2.0, 10.42, 22.71, 24.11]:
        s.b("String course", [x, y + 11.89, z], [w + 0.692, 24.729, 0.306], MILK)
    s.gable([x, y + 12, 24.326], 21.0, 24.207, 3.0, MILK)


def victory(s):
    s.tags.add("arch203")
    # Deep wall pierced by three independent passages.
    y = 13.93
    for x, r, h in [(-4.97, 1.622, 4.238), (3.19, 3.53, 7.51), (11.35, 1.622, 4.238)]:
        s.barrel("Arch soffit", [x, y, h], r, 10.011, c=MILK)
        for f in (-1, 1):
            s.portal([x, y + f * 5.04, 0], r, h, 0.411, 0.573, WHITE, CALCITE)
        for i in range(28):
            a = r * ((i + 0.5) / 14 - 1)
            low = h + np.sqrt(r * r - a * a)
            s.b(
                "Arch spandrel",
                [x + a, y, (low + 14.116) * 0.5],
                [r / 14 + 0.001, 10.0, 14.116 - low],
                MILK,
                CALCITE,
            )
    for a, b in [(-9.31, -6.592), (-3.348, -0.34), (6.72, 9.728), (12.972, 15.69)]:
        x = (a + b) / 2
        s.b("Piers", [x, y, 7.07], [b - a, 10, 14.14], WHITE, CUT)
        for side in [-1, 1]:
            s.ledges(
                "Plinth",
                [x, y + side * 5.61, 0],
                1.837,
                1.963,
                [(0.206, 0.312), (0.002, 2.271), (0.162, 0.273)],
            )
            s.piece(
                "Engaged order",
                lambda t: t.column([0, 0, 0], 10.836, 0.618, WHITE, 2),
                [x, y + side * 5.721, 2.856],
            )
        for i in range(7):
            s.b(
                "Relief bands",
                [x, y - 5.192, 3.547 + i * 1.371],
                [b - a + 0.183, 0.456, 0.144],
                MILK,
                CALCITE,
            )
    for x in [-4.97, 11.35]:
        for z in [7.89, 10.62]:
            s.b("Relief ground", [x, y - 5.082, z], [4.114, 0.25, 2.43], TUFA * 0.814, CUT)
            for i in range(9):
                unitZ = s.r.uniform(0.837, 1.13)
                q = V([x - 1.786 + i * 0.447, y - 5.231, z - 0.981])
                hip = q + V([s.r.uniform(-0.141, 0.141), 0.0, 0.667]) * unitZ
                neck = q + V([s.r.uniform(-0.103, 0.103), -0.052, 1.477]) * unitZ
                for side in [-1, 1]:
                    d = hip + V([side * 0.116, -0.071, -0.328]) + X * s.r.uniform(-0.123, 0.133)
                    s.bar("Relief leg", hip, d, 0.098, MILK, CALCITE, 8, 0.109)
                    s.bar("Relief leg", d, q + X * side * 0.186, 0.092, MILK, CALCITE, 8, 0.051)
                    elbow = neck + V([side * 0.187, -0.096, s.r.uniform(-0.351, 0.033)])
                    s.bar("Relief arm", neck, elbow, 0.061, MILK, CALCITE, 8)
                    s.bar(
                        "Relief arm",
                        elbow,
                        elbow + V([side * 0.071, -0.099, s.r.uniform(-0.253, 0.395)]),
                        0.052,
                        MILK,
                        CALCITE,
                        8,
                    )
                s.bar("Relief tunic", hip - 0.18 * Z, neck, 0.204, MILK, CALCITE, 11, 0.136)
                s.ball("Relief head", neck + 0.119 * Z, [0.112, 0.108, 0.146], MILK, 9, CALCITE)
                if i % 2 == 0:
                    s.ball(
                        "Shield",
                        hip - 0.142 * Y + 0.097 * X + 0.141 * Z,
                        [0.211, 0.052, 0.296],
                        TUFA * 1.413,
                        11,
                        CUT,
                    )
    for z, width, d, t in [
        (7.122, 25.041, 10.48, 0.339),
        (13.956, 25.404, 13.273, 0.565),
        (14.664, 25.526, 13.43, 0.963),
        (15.399, 25.961, 13.626, 0.566),
        (18.127, 24.89, 10.157, 4.988),
        (20.908, 25.578, 10.72, 0.656),
    ]:
        if z < 10:
            continue
        s.b("Arch attic", [3.19, y, z], [width, d, t], WHITE, CALCITE)
    for i in range(59):
        s.b("Arch cornice", [(i - 29) * 0.43 + 3.19, y - 6.761, 15.062], [0.29, 0.216, 0.279], MILK)
    for i in range(3):
        s.b("Attic moulding", [3.19, y - 5.101, 17.02 + i * 1.19], [23.413, 0.117, 0.132], MILK)
    legend(s, [3.19, y - 5.187, 17.64], ATTIC, 22.817, 0.415, True, PATINA * 0.283)
    for i in (-11.0, -8.0, -3.0, -1.0, 1.0, 3.0, 8.0, 11.0):
        s.piece("Attic figures", statue, [3.19 + i, y - 1, 21.21], 0, 1.04)


def forum(s):
    s.tags.update(["tabularium", "concord", "basilica_late" if s.late else "basilica_early", "rostra"])
    s.pave([0, 4, 0], 86, 75, edge=1.63)
    s.b("Square bed", [0, 10, -1.09], [175, 140, 1.98], TUFA, CUT)
    for i in range(15):
        x = -57 + 6.2 * i
        s.b("Archive pier", [x, 58, 17.92], [1.741, 8, 35.87], TUFA, CUT)
        if i != 14:
            s.portal([x + 3.1, 54, 21.99], 2.16, 5.5, 0.537, 0.34, MILK)
            s.b("Deep archive", [x + 3.1, 58.012, 25], [5.42, 0.49, 16], INK)
    for z, t in [(11.23, 22.36), (33.02, 7.61)]:
        s.b("Archive wall", [-13.54, 58, z], [93.86, 8.06, t], TUFA, CUT)
    for z in (19.21, 21.96, 30.12, 36.68):
        s.b("Archive ledge", [-13.57, 58, z], [94.69, 8.72, 0.37], MILK)
    s.piece("Front of Concord", temple, [-13.64, 33, 0.004])
    for x in [-24, -3.28]:
        s.piece("Roof bronze", statue, [x, 33, 20.565], 0, 0.86)
    curia(s)
    if s.late:
        victory(s)
    # Western speaking platform with projecting bronze ship beaks.
    s.ledges(
        "Speaker platform", [-10.61, 5.02, 0], 20.417, 7.36, [(0.081, 0.248), (0.0, 2.255), (0.193, 0.18)]
    )
    for i in range(15):
        p = V([-19.93 + i * 1.337, 1.328, 1.196])
        s.b("Oared beak", p, [0.57, 0.33, 0.85], PATINA, BRONZE)
        for j in range(3):
            s.bar(
                "Oared beak",
                p + Z * 0.168 * j,
                p - Y * (0.933 - 0.097 * j) + Z * 0.165 * j,
                0.174,
                PATINA,
                BRONZE,
                9,
                0.073,
            )
    for x in [-19.29, -13.71, -9.11, -1.86]:
        s.piece("Honorary figure", statue, [x, 2.487, 2.681], 0, 1.35)
    # Near edge of the basilica, cut off by the frame.
    for x, ang in [(-33.4, -pi / 2), (39.23, pi / 2)]:
        for j in range(10):
            p = [x, -29 + j * 4.97, 0]
            s.piece(
                "Forum arcade",
                lambda a: (
                    a.portal([0, 0, 0.002], 1.84, 4.51, 2.31, 0.611),
                    a.column([-2.47, -1.21, 0], 6.997, 0.382, MILK, 1),
                ),
                p,
                ang,
            )
        s.b("Arcade cornice", [x, -6.263, 7.337], [4.75, 51, 0.738], WHITE)
        s.b("Gallery wall", [x + np.sign(x) * 4.8, -6.32, 6.124], [0.857, 50.27, 12.25], MILK, LIME)
        s.b("Upper loggia", [x, -6.326, 11.82], [5.44, 51.33, 0.912], WHITE)
        for j in range(20):
            s.piece("Peristyle", lambda a: a.column([0, 0, 0], 3.78, 0.276), [x, -29 + j * 2.48, 7.68])
    for x, y in [(21, 48), (-28, 29), (-38, 33), (38, 37), (-37, 21), (38, 23)]:
        s.piece("Stone pine", tree, [x, y, 1.0], 0, 2.3)
    people(s, [(s.r.uniform(-26, 30), s.r.uniform(-16, -3), 0) for i in range(34)])
    for x in [-26.56, -21.4, 2.17, 14.62, 22.39]:
        s.flame([x, -1.13, 0], 1.64)
    s.haze = [[-26, 24, 0], [28, 10, 0], [38, -8, 1]]
    s.spots = [[-3, -6, 91], [8.014, -2, 108], [-11, -3, 90]]
    s.shot("square", "広場から丘と演壇を望む", [-3.81, -31.74, 4.74], [0.66, 13.1, 9.17], 85, 1)
    s.shot("side", "柱廊から政庁と演壇へ", [-30.15, -11.6, 1.735], [3.19, 8.56, 6.99], 82, 2)
    if s.late:
        s.shot("dedication", "凱旋門上部の献辞", [1.74, -15.51, 17.33], [3.19, 8.81, 17.71], 58)
