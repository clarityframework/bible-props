"""The royal court, the city and the river, in metres. Local +Y away from viewer."""

import numpy as np

from frame import local, spin
from plan import Plate, camera, daylight, earth, face, stone, timber, white

lapis = [0.02, 0.119, 0.272]
honey = [0.784, 0.477, 0.123]
ochre = [0.527, 0.313, 0.168]
purple = [0.271, 0.061, 0.044]
ash = [0.381, 0.287, 0.192]
blue = [0.093, 0.147, 0.173]
night = (5, 6, 8, 10)
inside = (3, 4, 6, 7, 10)


def view(n, k):
    s = (-1) ** (n + k)
    lens = [24, 35, 50, 85, 35][(n * 2 + k) % 5]
    eye = [0.468, 0.937, 1.591, 3.381, 6.317][k]
    width = [
        14.319,
        38.53,
        5.551,
        7.438,
        14.435,
        7.42,
        4.763,
        3.557,
        3.467,
        5.807,
        6.312,
        6.752,
    ][n - 1] * [1.064, 0.831, 0.91, 1.184, 1.361][k]
    anchor = [
        3.112,
        5.864,
        1.171,
        1.298,
        1.84,
        2.111,
        1.391,
        0.12,
        0.532,
        0.991,
        1.12,
        1.673,
    ][n - 1]
    frac = [0.153, 0.199, 0.181, 0.139, 0.151][k]
    if n == 1:
        lens = [24, 35, 50, 24, 35][k]
        anchor = [3.83, 2.67, 2.241, 4.713, 2.954][k]
        eye = [0.464, 1.289, 1.76, 4.701, 9.331][k]
        width = [17.78, 11.641, 8.321, 21.6, 17.93][k]
        frac *= 0.731
    if n == 2:
        lens = [35, 50, 85, 24, 35][k]
        eye = [0.753, 1.55, 3.829, 9.3, 17.927][k]
        width = [50.321, 44.19, 39.71, 49.44, 41.811][k]
        frac = 0.104
    if n == 4:
        frac = 0.262
    if n == 5:
        frac = [0.081, 0.161, 0.067, 0.156, 0.078][k]
        anchor += 0.507
    if n == 6:
        anchor = 2.183
        frac = 0.122
        width = [8.718, 9.816, 7.219, 8.427, 11.3][k]
        lens = [24, 35, 50, 85, 35][k]
        eye = [1.271, 1.634, 2.082, 3.649, 5.376][k]
    if n == 8:
        eye = [2.277, 3.816, 3.422, 8.671, 12.651][k]
        lens = [24, 35, 24, 50, 85][k]
        width = [5.817, 5.935, 6.147, 6.899, 6.167][k]
        frac = 0.174 if k < 3 else 0.103
    if n == 9:
        eye = [0.917, 1.228, 1.711, 2.43, 3.372][k]
        lens = [50, 85, 35, 85, 50][k]
        anchor = 0.871
        frac = 0.108
        width = [3.978, 2.56, 3.913, 1.968, 3.817][k]
    if n == 11:
        frac = 0.174
    if n == 12:
        frac = 0.221
    if (n, k) == (1, 0):
        width *= 1.193
        anchor = 4.917
        eye = 0.727
    if (n, k) == (2, 0):
        width *= 0.949
        eye = 3.638
        anchor = 6.49
    if (n, k) == (3, 0):
        width *= 0.868
        eye = 0.945
        anchor = 1.043
    if (n, k) == (4, 3):
        width *= 0.91
        anchor = 0.976
        eye = 3.206
    if (n, k) == (5, 1):
        width *= 1.316
        frac = 0.133
        eye = 1.151
        anchor = 1.875
    if (n, k) == (6, 1):
        width *= 0.887
        frac = 0.077
        eye = 1.856
        anchor = 2.046
    if (n, k) == (7, 3):
        width *= 0.914
        eye = 2.047
        anchor = 1.226
        frac = 0.077
    if (n, k) == (8, 4):
        width *= 1.061
        eye = 13.637
        frac = 0.148
    if (n, k) == (9, 3):
        width *= 1.017
        eye = 2.482
        anchor = 0.819
        frac = 0.066
    if (n, k) == (10, 1):
        width *= 0.919
        eye = 1.225
        anchor = 1.049
    if (n, k) == (11, 2):
        width *= 1.053
        eye = 1.313
        anchor = 1.15
    if (n, k) == (12, 0):
        width *= 0.946
        eye = 1.116
        anchor = 1.408
        frac = 0.149
    c, r = camera(0, 0, 0, anchor, eye, lens, width * lens / 36, 0.5 - s * frac)
    if n == 8:
        r = width * lens / 36
        x = s * frac * width
        c.update(
            eye=[x, -np.sqrt(r * r - (eye - anchor) ** 2), eye], look=[x, 0, anchor]
        )
    az = [-119, 48, 122, -94, 136, -61, 76, -131, 63, 111, -56, -107][(n + 3 * k) % 12]
    el = [19, 31, 38, 21, 51, 16, 27, 39, 24, 46, 32, 26][(n - 2 * k) % 12]
    if n in (1, 2):
        az = s * [131, 92, 144, 67, 115][k]
    if n == 4 and k == 3:
        az = 63
        el = 24
    if n in (3, 11):
        el = [12, 18, 8, 13, 16][k]
        az = s * [116, 81, 127, 69, 107][k]
    if n in (7, 10):
        az = s * [16, 66, 22, 89, 31][k]
        el = [21, 33, 29, 39, 24][k]
    if n == 10 and k in (0, 2, 4):
        az = 97 * s
        el = 17 + k * 2
    if n == 10 and k == 1:
        az = 106
        el = 24
    if n == 8:
        el = [41, 44, 56, 51, 61][k]
    if n == 12 and k == 0:
        az = 44
        el = 23
    if n == 9:
        az = -s * [112, 84, 143, 103, 65][k]
        el = [27, 13, 37, 25, 41][k]
    light = daylight(n, k, az, el, dim=n in night, inside=n in inside)
    light.update(
        haze=0.009 if n not in (2, 8) else (0.0032 if n == 2 else 0.021),
        exposure=0.556 if n not in night else 0.811,
        key=3.021 if n not in night else 1.168,
    )
    a = Plate(f"{n:02}-{k + 1}", n, k, c, light)
    a.s = s
    a.width = r * 36 / lens
    a.depth = r
    a.az = az
    return a


def palace(a):
    n, s = a.index, a.s
    y = 2.158 if n == 7 else 4.479
    q = (0.438 if n == 7 else 1.65) * s
    for l, h in [(-12, q - 0.983), (q + 0.983, 12)]:
        a.box(
            "朝の壁" if n == 3 else "奥の壁",
            (l + h) * 0.5,
            y,
            0,
            h - l,
            0.519,
            5.64,
            ochre,
            1,
            True,
        )
        a.box(
            "青い腰壁", (l + h) * 0.5, y - 0.348, 0, h - l - 0.004, 0.169, 0.827, lapis
        )
        a.box(
            "横帯", (l + h) * 0.5, y - 0.348, 0.827, h - l - 0.004, 0.167, 0.073, honey
        )
    a.box("窓台", q, y, 0, 1.962, 0.52, 0.91, stone, 1, True)
    a.box("まぐさ", q, y, 3.327, 1.962, 0.52, 2.313, timber, 2, True)
    if n != 7:
        a.box("窓桟", q, y, 0.91, 0.097, 0.138, 2.417, timber, 2, True)
    else:
        for i in (-1, 1):
            a.box(
                "開いた戸",
                q + i * 1.438,
                y - 0.322,
                0.91,
                0.898,
                0.094,
                2.416,
                timber,
                2,
                True,
            )
    for i in [-1, 1]:
        if n != 7:
            a.post(4.341 * i, 2.8, 5.93, 0.329, c=lapis)


def cot(a, x, y):
    a.box("寝台", x, y, 0, 2.428, 1.171, 0.409, timber, 2, True)
    a.box("敷き布", x, y, 0.409, 2.471, 1.181, 0.131, stone, 7)
    a.box("枕", x + 0.936 * a.s, y, 0.54, 0.368, 0.771, 0.154, white, 7)
    a.box("掛け布", x - 0.711 * a.s, y, 0.54, 0.879, 1.18, 0.069, purple, 7)


def avenue(a):
    for j in (-1, 1):
        for i in range(6):
            a.post(
                (j * 3.213 + i * 0.17) * a.s,
                1.99 * i + 2.53,
                5.702,
                0.26,
                c=lapis if j == 1 else ochre,
            )
    a.box("遠い壁", 0, 14.832, 0, 26, 0.371, 5.437, ochre, 1, True)


def story(a):
    n, k, s = a.index, a.k, a.s
    if n != 8:
        a.base(
            c=stone if n in inside or n in (1, 11) else earth,
            material=1 if n in inside or n in (1, 11) else 0,
        )
    if n == 1:
        gx = 0.611 * s if k in (0, 2, 3) else -1.186 * s
        a.object("gate", "門楼", [gx, 4.063, 0], cast=True)
        a.actor(0, 0, -17 * s, "leave", "連れて来られた人", lead=True, cast=True)
        for j in range(7):
            x = -s * (1.239 + 1.041 * (j % 2) + 0.416 * (j // 2))
            y = 0.063 - j * 1.256
            a.actor(
                x,
                y,
                face(-x, 4 - y),
                "walk" if j % 2 else "bow",
                "隊列",
                colour=[0.298, 0.189, 0.093] if j % 3 else blue,
            )
        for j in (-1, 1):
            a.actor(3.305 * j, 0.091, 150 * j, "stand", "門番", colour=purple)
        for side in [-1, 1]:
            a.box(
                "門の向こうの建物",
                side * 7.316,
                16.844,
                0,
                10.471,
                0.687,
                4.817,
                ochre,
                1,
                True,
            )
        a.box("彼方の塀", 0, 25, 0, 28, 1.964, 2.226, stone, 1, True)
    elif n == 2:
        a.hero = a.object("steps", "高い庭", [0, 0, 0], cast=True)
        for level in range(3):
            for j in range(5 - level):
                h = a.rng.uniform(2.671, 4.831)
                xyz = [
                    (j - (4 - level) * 0.5) * 4.344,
                    -7.217 + level * 2.543,
                    2.7 * (level + 1),
                ]
                a.object("olive", "段の葉陰", xyz, [3.727, 2.078, h], yaw=0, cast=True)
        a.box("奥の館", 0, 13.292, 0, 9.767, 4.614, 12.015, ochre, 1, True)
        for j in [-1, 1]:
            a.box("城壁", j * 16.661, 14.117, 0, 23.424, 1.362, 5.331, ash, 1, True)
        for j in range(4):
            a.actor(
                -s * (4.15 + j * 1.3),
                -10.823 + 0.45 * (j % 2),
                -17 * s,
                "walk",
                "城下の人",
            )
        a.box("水路", 0, -14.46, 0, 79, 4.21, 0.027, blue, 14)
        a.object("skiff", "水路の舟", [7.833 * s, -11.165, 0], yaw=87)
    elif n in (3, 10):
        a.actor(
            0,
            0,
            -s * (113 + 8 * k) if n == 3 else -s * (52 + 23 * k),
            "shock" if n == 3 else "hush",
            "夢から覚めた王" if n == 3 else "眠れない王",
            lead=True,
            choice=1,
            colour=white if n == 3 else [0.831, 0.549, 0.21],
            cast=True,
        )
        cot(a, 1.233 * s, 1.523)
        palace(a)
        a.object("urn", "枕元の水", [2.211 * s, 0.411, 0])
        if n == 10:
            a.object("lamp", "消えた灯", [-1.378 * s, 0.819, 0])
        else:
            a.object("seat", "小椅子", [-1.481 * s, -0.231, 0])
    elif n == 4:
        a.actor(
            0,
            0,
            -s * (115 + 7 * k),
            "bow",
            "最初に目を伏せる賢者",
            lead=True,
            cast=True,
        )
        for j in range(7):
            a.actor(
                s * (j + 1) * 0.901,
                (j + 1) * (0.837 if k % 2 == 0 else 0.492),
                -s * (147 - 6 * j),
                "withdraw" if j % 2 else "stand",
                "答えを待つ列",
            )
        for j in range(6):
            a.post((j * 2.249 - 0.593) * s, 4.051 + 1.576 * j, 6.32, 0.329, c=ochre)
        a.box("列の奥の壁", 0, 16, 0, 35, 1, 6.412, lapis, 1, True)
    elif n == 5:
        for j in (-1, 0, 1):
            a.actor(
                j * 1.351,
                0.222 * j * j,
                178 + j * 19,
                "stand",
                "炉前の三人",
                lead=j == 0,
                colour=white if j == 0 else [0.413, 0.273, 0.146],
                cast=True,
            )
        a.l.update(
            mode="ember + moon", origin=[0, 1.179, 1.429], key=0.839, power=1.548
        )
        for j in [-1, 1]:
            a.box("炉の脇壁", j * 3.572, 3.419, 0, 2.487, 3.716, 5.846, ash, 1, True)
            a.box("外壁", j * 10.184, 5.51, 0, 10.389, 0.97, 3.62, ochre, 1, True)
        a.box("炉上の壁", 0, 3.419, 2.983, 4.654, 3.716, 2.863, ash, 1, True)
        a.box("炉の奥", 0, 5.036, 0, 4.653, 0.321, 2.982, [0.754, 0.143, 0.024], 4)
        a.box("赤い火床", 0, 2.97, 0, 4.348, 2.329, 0.322, [0.636, 0.091, 0.021], 4)
    elif n == 6:
        a.hero = a.object(
            "inscription",
            "壁に浮く筆画",
            [0, 0.0166, 2.694],
            [3.611, 0.006, 0.332],
            cast=True,
        )
        a.box("字の現れる壁", 0, 0.289, 0, 4.437, 0.538, 5.746, ash, 1, True)
        a.box("奥の壁", 0, 3.706, 0, 24, 0.604, 5.746, lapis, 1, True)
        for i in [-1, 1]:
            a.post(i * 3.26, -0.796, 5.517, 0.371, c=lapis)
        a.l.update(
            mode="banquet + moon", origin=[-0.573 * s, -0.973, 2.563], power=1.597
        )
        a.box("宴席の台", 0, -1.591, 0, 4.714, 1.087, 0.868, timber, 2)
        for j in range(9):
            a.object(
                ["cup", "figs", "bowl", "bread"][j % 4],
                "宴の器と食べ物",
                [(j - 4) * 0.487, -1.502 - 0.271 * (j % 2), 0.868],
            )
        for j in range(-2, 3):
            a.actor(
                j * 1.096,
                -3.124 - 0.212 * (j % 2),
                j * 14,
                "up" if j % 2 else "shock",
                "字を見る人",
                cast=True,
            )
    elif n == 7:
        a.actor(
            0, 0, face(0.438 * s, 2.158), "read", "窓に向く祈り手", lead=True, cast=True
        )
        palace(a)
        a.object("seat", "脇の小椅子", [-1.485 * s, 0.814, 0])
        a.box("屋根の向こう", 0, 12.136, 0, 16, 1.312, 0.564, ash, 1, True)
    elif n == 8:
        a.ground.append(
            a.object("stonefloor", "竪穴の周り", [0, 0, -0.369], label="穴を囲む地面")[
                "id"
            ]
        )
        a.object("lining", "竪穴の壁", [0, 0, -6.15], [2.972, 2.972, 6.15], cast=True)
        a.hero = a.object(
            "coping", "暗い落ち口", [0, 0, 0], [3.172, 3.172, 0.382], cast=True
        )
        a.box("穴の底", 0, 0, -6.48, 3.6, 3.6, 0.33, [0.042, 0.032, 0.026], 1)
        a.actor(
            0.034, 0.061, 171, "up", "穴の下の人", z=-6.15, colour=[0.363, 0.372, 0.326]
        )
        x, y = [
            (2.013, -0.387),
            (1.995, 0.476),
            (1.939, -0.759),
            (2.174, 0.32),
            (2.174, 0.32),
        ][k]
        a.actor(
            x * s,
            y,
            face(-x * s, -y) if k < 3 else face(-s, 0),
            "bow",
            "口からのぞく人",
            cast=True,
        )
    elif n == 9:
        a.object("coping", "石の基礎", [0, 0, 0], [2.418, 2.418, 0.457], cast=True)
        a.object(
            "tube",
            "ふたの石",
            [0, 0, 0.457],
            [2.271, 2.271, 0.301],
            colour=stone,
            material=1,
            cast=True,
        )
        for j in [-1, 1]:
            item = a.object(
                "seal" if j < 0 else "seal2",
                "一つ目の封泥" if j < 0 else "二つ目の封泥",
                [s * j * 0.186, -0.139, 0.758],
                [0.178, 0.173, 0.049],
                yaw=79 * j,
                colour=[0.617, 0.119, 0.039] if j < 0 else [0.242, 0.091, 0.039],
                cast=True,
            )
            if j < 0:
                a.hero = item
        a.actor(1.572 * s, 1.421, face(-1.572 * s, -1.421), "bow", "立ち会う人")
        a.object("urn", "土の壺", [-1.742 * s, 1.427, 0])
        a.box("塀", 0, 4.144, 0, 28, 0.379, 3.17, ash, 1, True)
    elif n == 11:
        a.actor(
            0,
            0,
            -s * (62 + 10 * k),
            "run",
            "夜明けの王",
            lead=True,
            choice=1,
            colour=[0.934, 0.613, 0.231],
            cast=True,
        )
        avenue(a)
        for i in [1, 2]:
            a.actor(-i * 1.986 * s, 1.217 * i, -s * 72, "walk", "後に続く人")
    elif n == 12:
        a.actor(
            0,
            0,
            -s * (68 + 7 * k),
            "up",
            "空を仰ぐ老人",
            lead=True,
            height=1.68,
            choice=2,
            cast=True,
        )
        a.box("川面", 0, 9.441, 0, 75, 14.91, 0.037, [0.026, 0.125, 0.183], 14)
        for j in (-1, 1):
            a.object("olive", "対岸の木", [j * 10.68, 21.71, 0], yaw=44 * k, cast=True)
        a.object("skiff", "岸の舟", [5.382 * s, 0.393, 0], yaw=84)
        a.object(
            "slope",
            "奥の丘",
            [0, 32.376, 0],
            [44, 12, 2.947],
            yaw=180,
            colour=ash,
            material=0,
        )


def foreground(a):
    if (a.index, a.k) == (8, 4):
        a.post(2.772, -3.244, 4.628, 0.341, c=ash)
        return
    n, k, c, s = a.index, a.k, a.c, a.s
    order = [-s, s] if k % 2 else [s, -s]
    for side in order:
        for u in [0.436, 0.519, 0.344, 0.666, 0.272]:
            x = c["eye"][0] + a.width * 0.47 * u * side
            y = c["eye"][1] * (1 - u)
            w = max(0.097, 0.052 * u * a.width)
            if n == 2 and (y > -17.731 or y < -37):
                continue
            if n == 6 and y > -3.86:
                continue
            if n in (8, 9) and np.hypot(x, y) < (1.933 if n == 8 else 1.558):
                continue
            if any(
                np.hypot(x - b["at"][0], y - b["at"][1]) < w + 0.966
                for b in a.all
                if b["id"] not in a.ground
            ):
                continue
            kind = (k + n) % 4
            if kind in (2, 3) and k == 2 and y > c["eye"][1] + 1.3 and n in (4, 6):
                a.actor(
                    x,
                    y,
                    face(-x, -y),
                    "stand",
                    "端から見守る人",
                    colour=[0.061, 0.055, 0.052],
                    cast=True,
                )
            elif kind == 0 or n in (1, 4, 6, 10, 11):
                a.post(x, y, 5.417, w, c=ash)
            elif kind == 1 and n in (3, 6, 7, 12, 9) and k < 3:
                a.object(
                    "urn", "手前の水がめ", [x, y, 0], [0.469, 0.469, 1.147], cast=True
                )
            elif n in (2, 8, 9, 12):
                a.object(
                    "tube",
                    "道端の杭",
                    [x, y, 0],
                    [w * 1.69, w * 1.69, 3.817],
                    colour=timber,
                    material=2,
                    cast=True,
                )
            else:
                a.box("戸口の端", x, y, 0, w * 1.78, 0.402, 5.116, timber, 2, True)
            return


def lightcut(a):
    if a.l["night"] or a.index in (1, 2, 4, 9, 12):
        return
    r = spin(-a.az)
    far = 23.4
    h = 4.97 + far * np.tan(np.radians(a.l["elevation_deg"]))
    for j in [-1, 1]:
        gap = [0.487, 0.752, 0.546, 0.893, 1.013][a.k]
        w = 5.046 if a.index not in (3, 8, 9, 12) else 3.77
        x, y, z = r @ np.array([(gap + w * 0.5) * j, far, 0])
        if abs(x) < 15.6 and y > 0:
            continue
        a.box("画外の遮光板", x, y, 0, w, 0.167, h, ash, 1, True, -a.az)


def compose(n, k):
    a = view(n, k)
    story(a)
    if n in (3, 10, 11):
        v, _ = local(a.hero)
        top = v[:, 2].max()
        centre = v[v[:, 2] > top - 0.043, :2].mean(0)
        a.object(
            "cap",
            "王の縁帯",
            [*centre, top - 0.066],
            None,
            yaw=a.hero["yaw_deg"],
            cast=True,
        )
    foreground(a)
    lightcut(a)
    if n == 7:
        # Approximate initial bearing at the window. True north is world +Y.
        lat, goal, dl = np.radians([32.54, 31.78, 35.23 - 44.42])
        bearing = np.degrees(
            np.arctan2(
                np.cos(goal) * np.sin(dl),
                np.cos(lat) * np.sin(goal) - np.sin(lat) * np.cos(goal) * np.cos(dl),
            )
        )
        rot = -bearing - a.hero["yaw_deg"]
    elif n in (1, 2):
        rot = 0
    else:
        rot = (n * 17 + 43 * k) % 83 - 41
    return a.finish(rot)
