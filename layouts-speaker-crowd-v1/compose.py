"""Five different positions per subject. Positions are in metres."""

import numpy as np

from plan import Plate, camera, daylight, earth, face, ink, stone, timber, vector, white


def view(n, k):
    indoor = n in (7, 10, 11)
    dusk = n == 9
    # Height, lens, picture distance, secondary group side, horizontal share.
    h = [0.58, 1.037, 1.581, 3.737, 7.21][k]
    lens = [24, 35, 50, 85][(k + n - 1 + (n // 5)) % 4]
    if (n, k) in ((2, 0), (3, 0), (3, 4), (11, 4)):
        lens = 35
    side = 1 if (k + n) % 2 else -1
    if n in (3, 6, 8):
        side = -side
    width = [6.71, 4.76, 5.56, 8.66, 10.4][(k + n // 6) % 5]
    if n in (2, 3):
        width += 2.38
    if n == 11:
        width += 1.75
    refinements = {
        1: (0.92, 0.06),
        2: (1.094, 0.068),
        3: (1.078, 0.0),
        4: (0.958, 0.06),
        5: (0.924, -0.069),
        6: (1.12, -0.088),
        7: (0.951, 0.11),
        8: (1.07, 0.053),
        9: (1.047, -0.039),
        10: (1.07, 0.036),
        11: (1.04, -0.014),
        12: (0.883, 0.035),
    }
    chosen = k + 1 == [4, 3, 3, 3, 1, 5, 3, 1, 2, 3, 2, 3][n - 1]
    if chosen:
        width *= refinements[n][0]
    # Extra headroom for the rear rank and space for a line of type.
    bw, up = {
        (3, 1): (1.41, 0.41),
        (3, 3): (1.07, 0.41),
        (4, 1): (1.18, 0.335),
        (5, 1): (1.29, 0.48),
        (5, 3): (1.04, 0.582),
        (8, 2): (1.043, 0.306),
        (10, 4): (1.28, 0.558),
        (11, 2): (1.08, 0.235),
    }.get((n, k), (1, 0))
    width *= bw
    depth = width * lens / 36
    if k == 4:
        depth = max(depth, 9.22)
    anchor = 1.06 if k < 3 else 0.67
    if n == 3:
        anchor = 1.87
    if n == 9:
        anchor = 0.84
    if n == 11:
        anchor = 1.39
    if chosen:
        anchor += refinements[n][1]
    anchor += up
    xshare = [0.184, 0.209, 0.154, 0.12, 0.195][k]
    z = {2: 0.68, 9: 0.0}.get(n, 0.0)
    cam, dist = camera(0, 0, z, anchor, h, lens, depth, 0.5 - side * xshare)
    az = [-79, 43, 122, -146, -38, 19, 82, -56, 144, 25, -132, 106][
        (n * 3 + 2 * k) % 12
    ]
    elev = [16, 29, 53, 22, 37, 15, 18, 61, 27, 31, 49, 12][(n + 5 * k) % 12]
    if indoor and abs(az) < 40:
        az = 66 * side
    light = daylight(n, k, az, elev, dusk, indoor)
    if n in (7, 10, 11):
        light["haze"] = 0.011
        light["exposure"] = 0.549
    if chosen:
        light["haze"] *= 0.74
        if n in (1, 8, 12):
            light["key"] *= 1.49
        if n in (8, 12):
            light["exposure"] *= 1.115
        if n == 1:
            light["to_source"] = daylight(n, k, 65, 37)["to_source"]
    a = Plate(f"{n:02d}-{k + 1}", n, k, cam, light)
    a.side = side
    a.depth = dist
    a.width = dist * 36 / lens
    return a


def people(a):
    n, k, s = a.index, a.k, a.side
    rng = a.rng
    if n == 1:
        a.actor(0, 0, (-125 - 7 * k) * s, "call", "丘の話し手", lead=True)
        for row in range(3):
            y = -1.51 - 1.17 * row
            for j in range(-4, 5):
                x = 1.17 * j + 0.297 * (row % 2) + rng.uniform(-0.14, 0.14)
                if a.visible(x, y, 0.62):
                    a.add(x, y, pose="sit", role="斜面に座る人")
        if k in (1, 2, 4):
            a.ring(2.45, 4, 56 * s, 132 * s, pose="sit")
    elif n == 2:
        a.actor(0, 0, -145 * s, "call", "沖の話し手", 0.68, True)
        for i in range(2):
            y = -2.876 - i * 1.255
            for j in range(-4, 5):
                x = (j - 0.23 * (i % 2)) * 1.17
                if a.visible(x, y, 0.74):
                    a.add(x, y, pose="stand" if i else "sit", role="岸の人")
    elif n == 3:
        a.actor(0, 0, -122 * s, "call", "戸口の話し手", lead=True)
        for j in range(-3, 4):
            a.actor(
                j * 1.194,
                3.12,
                173 + rng.uniform(-20, 20),
                "sit" if (j + k) % 3 else "stand",
                "屋上の人",
                z=2.84,
            )
        for i in range(3):
            for j in range(-4, 5):
                x = j * 1.09 + 0.16 * (i % 2)
                y = 0.4 - 1.16 * i
                if a.visible(x, y):
                    a.add(x, y, pose="sit" if i == 2 and k % 2 else "stand")
    elif n == 4:
        a.actor(0, 0, (-80 - 16 * k) * s, "call", "呼びかける人", lead=True)
        for x, y in [(1.74, 1.19), (2.38, 0.08), (1.86, -1.16)]:
            a.actor(x * s, y, face(-s * x, -y), "stand", "足を止めた人", cast=True)
    elif n == 5:
        a.actor(0, 0, s * (14 + 8 * k), "call", "背を向けた話し手", lead=True)
        a.ring(2.88, 8, -83, 83, "stand")
        a.ring(4.25, 9, -71, 71, "sit")
        a.actor(1.25 * s, -1.33, face(-s, 1), "stand", "傍らの聞き手", cast=True)
    elif n == 6:
        a.actor(0, 0, s * (-132 + 27 * k), "walk", "進む人", lead=True)
        for turn in [-1, 1]:
            for j in range(-2, 4):
                y = 1.28 * j
                x = turn * (1.42 + rng.uniform(0, 0.21)) + 0.213 * s * y
                if a.visible(x, y):
                    a.add(
                        x,
                        y,
                        pose="anger" if (j + turn) % 3 else "stand",
                        role="抗議する人",
                        cast=j == 0,
                    )
    elif n == 7:
        a.actor(0, 0, -127 * s, "read", "読了した人", lead=True)
        for i in [-1, 1]:
            for j in range(4):
                x = i * (2.79 + 0.093 * (j % 2))
                y = 1.125 - j * 1.16
                if a.visible(x, y):
                    a.add(x, y, pose="sit", role="沈黙する人")
    elif n == 8:
        a.actor(
            0, 0, -47 * s, "stand", "外で聞く人", lead=True, colour=[0.91, 0.527, 0.222]
        )
        a.actor(1.91 * s, 2.63, 153 * s, "call", "内側で話す人")
        for x, y in [(3.34, 2.35), (3.6, 3.92), (0.39, 3.91), (1.32, 4.46)]:
            a.add(x * s, y, (1.91 * s, 2.63), "sit")
    elif n == 9:
        a.actor(0, 0, -111 * s, "call", "火明かりで話す人", lead=True)
        a.ring(1.975, 8, -12 * s, 234 * s, "sit", center=(1.493 * s, -0.49))
        a.ring(3.31, 5, -5 * s, 119 * s, "stand", center=(1.493 * s, -0.49))
        a.fire(1.493 * s, -0.49, power=5.2)
    elif n == 10:
        a.actor(0, 0, (-56 + 8 * k) * s, "stand", "沈黙する人", lead=True)
        a.actor(
            2.76 * s,
            3.061,
            face(-s, -1),
            "call",
            "問いかける人",
            0.346,
            colour=[0.45, 0.167, 0.093],
        )
        a.actor(-1.68 * s, 1.68, face(1.5 * s, -1.6), "stand", "立会人")
        a.actor(-2.19 * s, -0.74, face(2 * s, 0.74), "stand", "見張る人")
        a.actor(3.72 * s, -0.11, face(-1 * s, 0), "stand", "立会人")
    elif n == 11:
        a.actor(0, 0, -29 * s, "stand", "ひとりで立つ人", lead=True)
        a.actor(
            2.065 * s,
            3.802,
            face(-2 * s, -4),
            "stand",
            "高座の君主",
            z=1.0,
            colour=[0.47, 0.047, 0.107],
            height=1.798,
        )
        for j in [-1, 1]:
            a.actor(
                2.065 * s + j * 2.19,
                4.07,
                176 + j * 28,
                "stand",
                "側近",
                z=0.50,
                colour=ink,
            )
    elif n == 12:
        a.actor(0, 0, -35 * s, "stand", "残る人", lead=True)
        for j in range(10):
            y = 1.28 + j * 0.957
            x = (1.475 + (j % 3) * 1.19 + j * 0.128) * s
            a.add(
                x,
                y,
                pose="walk",
                role="帰る人",
                yaw=-s * (16 + 16 * (j % 3)),
                cast=j in (0, 1),
            )
        for x, y in [(-1.43, 2.33), (-2.27, 4.034), (-2.697, 5.06)]:
            a.add(x * s, y, pose="walk", yaw=32 * s, role="帰る人")


def setting(a):
    n, k, s = a.index, a.k, a.side
    inside = n in (7, 10, 11)
    if n == 2:
        a.base(role="水面", c=[0.136, 0.319, 0.354], material=14, y=18.87, d=42.14)
        a.base(role="岸", y=-21.101, d=37.8)
        a.object("skiff", "舟の舷", [0, 0, 0], yaw=90)
        a.box("立ち板", 0, 0, 0.618, 1.18, 1.24, 0.062, timber, 2, True)
        a.box("舟の横木", 0, 0, 0.556, 0.289, 1.592, 0.062, timber, 2)
    elif n == 1:
        a.base(y=-17, d=46)
        a.ground.append(
            a.object(
                "slope",
                "丘の向こう斜面",
                [0, 23.0001, -6.312],
                colour=[0.276, 0.229, 0.142],
                material=0,
                label="地形",
            )["id"]
        )
    else:
        a.base(c=stone if inside or n in (4, 6) else earth, material=1 if inside else 0)
    if n == 3:
        a.box("家屋", 0, 4.02, 0, 9.15, 3.92, 2.71, stone)
        a.box("陸屋根", 0, 4.02, 2.71, 9.49, 4.16, 0.13, timber, 2, True)
        a.box("戸板", 0, 2.0229, 0, 1.45, 0.074, 2.279, timber, 2, True)
        for j in [-1, 1]:
            a.box("窓の戸", 2.732 * j, 2.0289, 1.21, 1.15, 0.062, 0.887, ink, 2)
            a.box("窓台", 2.732 * j, 1.9529, 1.09, 1.4, 0.214, 0.12)
    if n == 7:
        a.object("table", "読み台", [1.079 * s, 0.029, 0], [1.005, 0.659, 0.78])
        a.object(
            "sheet",
            "読み終えた巻物",
            [1.079 * s, 0.029, 0.78],
            [0.579, 0.35, 0.053],
            yaw=9 * s,
        )
        for i in [-1, 1]:
            a.object(
                "scroll",
                "巻いた端",
                [1.079 * s + i * 0.351, 0.029, 0.78],
                [0.042, 0.042, 0.196],
                colour=[0.72, 0.501, 0.246],
            )
    if n == 8:
        a.box("隔てる壁", -2.074 * s, 1.372, 0, 5.063, 0.387, 2.66, stone, 1, True)
        a.box("反対の壁", 4.279 * s, 1.372, 0, 3.2, 0.387, 2.66, stone, 1, True)
        a.box("まぐさ", 1.568 * s, 1.372, 2.389, 2.211, 0.387, 0.24, timber, 2, True)
        a.object("urn", "水がめ", [-1.12 * s, 0.67, 0])
    if n == 10:
        a.box("段", 2.77 * s, 2.54, 0, 2.86, 2.18, 0.346, stone, 1, True)
        a.box("一段目", 2.77 * s, 1.232, 0, 2.86, 0.427, 0.163, white)
        a.object("table", "審理の台", [2.76 * s, 1.84, 0.346], [1.57, 0.512, 0.737])
        a.object("sheet", "記録", [2.88 * s, 1.84, 1.083])
    if n == 11:
        for i in range(4):
            a.box(
                "高座の段",
                2.065 * s,
                4.164,
                i * 0.25,
                6.305 if i == 0 else 5.852 if i == 1 else 3.048 if i == 2 else 2.613,
                3.39 - 0.303 * i,
                0.25,
                stone if i % 2 else white,
                1,
                True,
            )
        a.box(
            "玉座の背",
            2.065 * s,
            5.033,
            1.0,
            1.316,
            0.174,
            2.237,
            [0.423, 0.201, 0.043],
            2,
            True,
        )
        a.object("seat", "高座の椅子", [2.065 * s, 4.734, 1.0], [0.768, 0.399, 0.538])
    if inside:
        end = 7.65
        xcut = -s * 2.66
        for a0, b0 in [(-16, xcut - 0.84), (xcut + 0.84, 16)]:
            a.box("奥壁", (a0 + b0) / 2, end, 0, b0 - a0, 0.48, 7.33, stone, 1, True)
        a.box("高窓の下", xcut, end, 0, 1.674, 0.48, 1.77)
        a.box("窓の桟", xcut, end, 1.77, 0.111, 0.41, 5.56, timber, 2, True)
        for i in [-1, 1]:
            for j in range(3):
                a.post(
                    i * 5.888,
                    6.367 - 3.68 * j,
                    6.88,
                    0.441,
                    c=white if n == 11 else stone,
                )
        for i in [-1, 1]:
            a.box(
                "壁の足元",
                i * 9.275,
                7.169,
                0,
                11.16,
                0.479,
                0.55,
                [0.279, 0.222, 0.148],
            )
    if n in (4, 6, 8, 9, 12):
        y = 13 if n == 12 else 6.5
        for j in [-1, 1]:
            a.box(
                "街路の奥の家",
                j * 6.71,
                y + 1.39,
                0,
                8.265,
                2.78,
                4.529 if j * s > 0 else 3.29,
                stone,
                1,
                True,
            )
            a.box("奥の木戸", j * 4.25, y - 0.046, 0, 1.31, 0.088, 2.3, timber, 2)
        if n == 4:
            for j in range(3):
                a.object(
                    "urn", "広場のかめ", [(-2.93 - 0.438 * j) * s, 1.43 + j * 0.22, 0]
                )
    if n in (1, 5, 9, 12):
        a.object(
            "olive",
            "枝の陰",
            [
                (-5.438 if n != 9 else -6.176) * s,
                1.98 if n == 9 else 4.039 if n != 12 else 8.61,
                0,
            ],
            yaw=34 * k,
            cast=True,
        )
    if n in (2, 5):
        a.box("遠い石垣", 0, 17, 0, 33, 0.45, 0.674, stone, 1, True)
        for j in range(4):
            a.box(
                "段の遠景",
                (j - 1.71) * 9,
                23.3,
                0,
                8.99,
                3.2,
                0.62 + abs(j - 1.321) * 0.893,
                earth,
                0,
            )
    if n == 9:
        a.object("log", "焚き付け", [-1.756 * s, 3.806, 0])


def foreground(a):
    c = a.c
    k = a.k
    s = a.side
    n = a.index
    if (n, k) == (12, 4):
        a.actor(
            c["eye"][0] - 2.04,
            -2.827,
            -161,
            "walk",
            "遅れて去る人",
            colour=ink,
            cast=True,
        )
        return
    factor = [0.54, 0.654, 0.412, 0.534, 0.506][(k + n) % 5]
    dep = a.depth * factor
    w = 36 * dep / c["lens"]
    side = s * (-1 if k % 3 == 1 else 1)
    # Set the screen edge before choosing a material object at that depth.
    x = c["eye"][0] + side * 0.469 * w
    y = c["eye"][1] + dep
    if n == 2:
        y = min(-2.68, y)
    y = min(y, -1.84 if n not in (2, 6, 3) else -3.68)
    z = 0
    kind = (k + n) % 5
    if n == 4 or n == 11:
        kind = [0, 2, 1, 0, 2][k]
    if n == 2:
        kind = [1, 3, 0, 4, 3][k]
    if n == 12 and k > 2:
        kind = 3
    if n == 8:
        kind = [0, 1, 3, 2, 4][k]
    if kind in (3, 4) and n in (1, 3, 5, 7, 8, 9, 10, 12, 6, 2):
        if n == 2 and y > -4.54:
            y = -4.54
        if (
            min(np.hypot(b["at"][0] - x, b["at"][1] - y) for b in a.people) > 1.07
            and y > c["eye"][1] + 0.923
        ):
            a.actor(
                x,
                y,
                face(-x, -y),
                "stand" if kind == 3 or k >= 2 else "sit",
                "手前の人",
                colour=[0.08, 0.059, 0.05],
                cast=True,
            )
            return
    for _ in range(28):
        if all(np.hypot(b["at"][0] - x, b["at"][1] - y) > 0.924 for b in a.people):
            break
        x += side * 0.393
    if kind == 1:
        a.object("urn", "前景のかめ", [x, y, z], [0.55, 0.521, 0.886], cast=True)
    elif kind == 2 and n not in (1, 2, 5, 9, 12):
        a.post(x, y, 5.6, 0.268, c=stone)
    else:
        if n in (2, 1, 5, 9, 12):
            a.object(
                "tube",
                "杭",
                [x, y, 0],
                [0.254, 0.254, 2.04 + k * 0.17],
                colour=timber,
                material=2,
                cast=True,
            )
        else:
            a.box("扉の縁", x + side * 0.203, y, 0, 0.541, 0.476, 5.43, timber, 2, True)


def compose(n, k):
    a = view(n, k)
    people(a)
    setting(a)
    foreground(a)
    if (n, k) in [(5, 4), (6, 0), (7, 4), (8, 4), (9, 4), (10, 1), (10, 4)]:
        edge(a)
    shade(a)
    return a.finish(((n * 13 + k * 37) % 83) - 41)


def shade(a):
    n, k, s = a.index, a.k, a.side
    if n == 9:
        return
    # The edge of a tall screen leaves a narrow path of direct light on the subject.
    d = np.array(a.l["to_source"])
    d[2] = 0
    d /= np.linalg.norm(d)
    if d[1] > 0.49 and n in (3, 7, 8, 10, 11):
        az = (125 + k * 5) * (1 if d[0] > 0 else -1)
        el = np.radians(a.l["elevation_deg"])
        d = np.array([np.sin(np.radians(az)), np.cos(np.radians(az)), 0])
        a.l["to_source"] = vector(d * np.cos(el) + [0, 0, np.sin(el)])
    gap = [0.61, 0.79, 0.95, 0.77, 0.73][k]
    axis = np.array([-d[1], d[0], 0])
    far = max(21.45, a.width + 4, a.depth + 7.97)
    if n == 2:
        far = max(22, far)
    if abs(d[0]) < 0.54 and d[1] < 0:
        far = max(far, a.depth + 3)
    h = 5.1 + np.tan(np.radians(a.l["elevation_deg"])) * far
    if n in (1, 2, 5, 12):
        h = min(18.95, h)
    if n in (1, 2, 5) and d[1] > 0.38:
        return
    length = 10.25
    for j in [1, -1] if n in (7, 10, 11, 4, 6) else [s]:
        center = d * far + axis * j * (gap + length / 2)
        if n == 1 and center[1] > 0:
            continue
        if n == 2 and center[1] > -6:
            continue
        if np.linalg.norm(center[:2]) > 37 or abs(center[1]) > 32:
            continue
        a.box(
            "画外の遮光板",
            *center[:2],
            0,
            length,
            0.18,
            h,
            stone,
            1,
            True,
            face(-d[0], -d[1]),
        )


def edge(a):
    c = a.c
    for side in [a.side, -a.side]:
        for u in [0.515, 0.629, 0.728, 0.415]:
            w = a.width * u
            x = c["eye"][0] + side * w * 0.446
            y = c["eye"][1] * (1 - u)
            z = c["eye"][2] * (1 - u) + u * c["look"][2] + 0.052 * w
            if any(
                np.hypot(x - p["at"][0], y - p["at"][1]) < 1.145
                for p in a.all
                if p["id"] not in a.ground
            ):
                continue
            if abs(x) > 4.8 and a.index in (7, 10):
                continue
            a.object(
                "tube",
                "手前の柱",
                [x, y, 0],
                [w * 0.083, w * 0.083, z],
                colour=timber,
                material=2,
                cast=True,
            )
            return
