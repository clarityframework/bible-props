"""Count, compare and order things within the photographed space."""

import numpy as np

from frame import base, local, spin
from plan import Plate, camera, daylight, earth, face, ink, stone, timber, vector, white
from relief import centers

blue = [0.064, 0.128, 0.142]
ochre = [0.624, 0.346, 0.102]
red = [0.491, 0.09, 0.031]
ash = [0.336, 0.271, 0.192]
rim = [0.371, 0.229, 0.111]
desk = (1, 5, 8, 9, 12)


def view(n, k):
    s = (-1) ** (n + k)
    lens = [24, 35, 50, 85, 35][(n * 2 + k) % 5]
    eye = [0.472, 1.021, 1.594, 3.165, 6.417][k]
    target = [
        0.842,
        0.57,
        0.56,
        1.265,
        0.869,
        0.112,
        1.267,
        0.953,
        0.911,
        1.692,
        0.791,
        0.869,
    ][n - 1]
    width = [
        1.829,
        6.453,
        4.96,
        5.7,
        1.945,
        4.663,
        4.242,
        1.133,
        2.518,
        6.038,
        5.471,
        1.846,
    ][n - 1] * [1.187, 0.871, 1.072, 0.823, 1.216][k]
    frac = [0.097, 0.089, 0.143, 0.092, 0.134][k]
    if n in desk:
        lens = [50, 85, 35, 85, 50][k]
        eye = [0.932, 1.145, 1.624, 2.364, 3.183][k]
        if n == 1:
            eye = [1.121, 1.537, 1.911, 2.741, 3.612][k]
        if n == 5:
            eye = [0.873, 1.417, 1.883, 2.373, 3.174][k]
        if n == 8:
            eye = [0.821, 0.968, 1.276, 1.636, 2.179][k]
            lens = [85, 85, 50, 85, 35][k]
            frac += 0.046
        if n == 9:
            eye = [0.847, 1.146, 1.412, 2.318, 2.811][k]
        if n == 12:
            lens = [50, 85, 35, 85, 50][k]
            eye = [1.665, 2.436, 3.102, 3.717, 4.523][k]
            frac = 0.043
    if n == 1:
        frac = 0.031
        width *= 1.206
        eye += 0.216
    if n == 2:
        target = 0.743
        eye = [1.073, 1.353, 1.824, 3.325, 5.183][k]
    if n == 5:
        frac = 0.037
        width *= 1.18
    if n == 8:
        frac = 0.069
        width *= 1.352
        target = 1.021
    if n == 9:
        frac = 0.013
        width *= 1.225
    if n == 12:
        width *= 1.104
        target = 0.81
        frac = 0.048
        lens = [50, 85, 50, 85, 50][k]
        eye = [1.773, 2.559, 3.065, 3.817, 4.351][k]
    if n == 3:
        eye = [0.516, 1.268, 1.751, 3.461, 4.36][k]
        target = 0.397
        frac = 0.015
        width *= 1.112
    if n == 4:
        width = [5.735, 6.115, 5.091, 5.479, 6.158][k]
        eye = [1.132, 1.998, 2.229, 2.851, 3.518][k]
        target = 0.903
        frac = 0.084
    if n == 6:
        eye = [2.012, 3.12, 4.219, 5.63, 7.483][k]
        lens = [35, 50, 35, 50, 85][k]
        width *= 1.421 if k == 3 else 1.178
        target = 0.312
        frac = 0.042
    if n == 7:
        frac = 0.027
        target = 1.187
        width *= 1.17
    if n == 10:
        frac = 0.012
        eye = [0.716, 1.233, 1.862, 2.54, 3.943][k]
        target = 1.648
        width *= 1.055
    if n == 11:
        frac = 0.081
        eye += 0.19
    # Second framing pass. Clear edges and articulate the paired silhouettes.
    if (n, k) == (1, 3):
        width *= 1.045
        eye = 2.812
        frac = 0.016
        target = 0.863
    if (n, k) == (2, 1):
        eye = 1.412
        frac = 0.091
        target = 0.752
    if (n, k) == (3, 3):
        eye = 2.792
        width *= 0.951
        target = 0.476
    if (n, k) == (4, 0):
        eye = 1.407
        target = 0.985
        width *= 0.947
        frac = 0.073
    if (n, k) == (5, 3):
        eye = 2.681
        width *= 1.044
        frac = 0.018
        target = 0.917
    if (n, k) == (6, 3):
        eye = 6.037
        width *= 1.036
        frac = 0.012
        target = 0.244
    if (n, k) == (7, 2):
        eye = 2.868
        width *= 1.022
        target = 1.213
        frac = 0.04
    if (n, k) == (8, 1):
        eye = 1.083
        target = 1.056
        frac = 0.021
    if (n, k) == (9, 3):
        eye = 2.477
        target = 0.974
        width *= 1.112
        frac = 0.019
    if n == 10 and k in (1, 3):
        width *= 1.219
        target = 1.455
        frac = 0.005
    if (n, k) == (11, 2):
        target = 0.69
        frac = 0.077
        eye = 1.958
    if (n, k) == (11, 3):
        width *= 1.112
        target = 0.568
    if (n, k) == (12, 2):
        lens = 35
        eye = 2.139
        frac = -0.037
    if (n, k) == (12, 3):
        width *= 1.067
        target = 0.899
        frac = 0.011
        eye = 3.958
    if n == 7 and k in (1, 3):
        width *= 1.079
        frac = 0.053
    if n == 8 and k <= 2:
        frac = -0.058
        target += 0.033
    c, r = camera(0, 0, 0, target, eye, lens, width * lens / 36, 0.5 - s * frac)
    if n in (6, 12):
        r = max(width * lens / 36, (eye - target) * 1.076)
        x = s * frac * width
        c.update(
            eye=[x, -np.sqrt(r * r - (eye - target) ** 2), eye], look=[x, 0, target]
        )
    az = [-101, 64, 119, -71, 137, -62, 78, -136, 61, 111, -55, -94][(n + 3 * k) % 12]
    el = [22, 34, 44, 19, 51, 17, 36, 43, 24, 46, 32, 26][(n - 2 * k) % 12]
    if n == 2:
        az, el = s * [137, 143, 128, 133, 131][k], [27, 35, 21, 42, 33][k]
    if n in (1, 5, 7, 8, 9, 12):
        az = s * [108, 112, 121, 74, 135][k]
    if n == 4:
        az, el = -s * [162, 163, 162, 165, 166][k], [4, 5, 6, 7, 4][k]
    if n == 10:
        az, el = s * [32, 16, 38, 21, 12][k], [23, 36, 29, 13, 21][k]
    if n == 11:
        az = s * [116, 107, 77, 124, 113][k]
    if n in (6, 12):
        el = [14, 21, 17, 24, 18][k]
    l = daylight(n, k, az, el, dim=n == 9, inside=True)
    l.update(
        haze=0.007, exposure=0.584 if n != 9 else 0.833, key=3.283 if n != 9 else 0.629
    )
    a = Plate(f"{n:02}-{k + 1}", n, k, c, l)
    a.s = s
    a.width = 36 * r / lens
    a.depth = r
    a.az = az
    a.items = []
    return a


def table(a, w, d, h=0.786):
    a.box("机の天板", 0, 0, h - 0.084, w, d, 0.084, [0.211, 0.091, 0.042], 2, True)
    for j in (-1, 1):
        a.box("脚", j * (w * 0.5 - 0.121), 0, 0, 0.071, d - 0.114, h - 0.084, timber, 2)
    return h


def pebble(a, x, y, z, c, scale=1, role="時の小石"):
    return a.object(
        "stone",
        role,
        [x, y, z],
        np.array([0.139, 0.106, 0.071]) * scale,
        a.rng.uniform(-60, 60),
        c,
        1,
        True,
    )


def on_table(a):
    n, k, s = a.index, a.k, a.s
    h = table(a, 2.25 if n == 9 else 1.42 if n == 8 else 1.901, 1.068)
    if n == 1:
        for j, x in enumerate([-0.691, -0.503, -0.119, 0.227, 0.427, 0.646]):
            t = pebble(
                a,
                x,
                0.197 * x,
                h,
                red if j == 2 else white if j < 2 else [0.472, 0.417, 0.261],
                1.238 if j == 2 else a.rng.uniform(0.748, 1.017),
            )
            a.items.append(t)
            if j == 2:
                a.hero = t
        a.box("時の向きの刻み", 0, -0.313, h, 1.573, 0.009, 0.005, ochre, 2)
        for x in [-0.793, 0.793]:
            a.box("端の刻み", x, -0.31, h, 0.009, 0.085, 0.006, ochre, 2)
    if n == 5:
        p = [[-0.62, -0.157], [-0.173, 0.157], [0.213, -0.153], [0.679, 0.119]]
        fig = []
        for j, (x, y) in enumerate(p):
            f = a.object(
                "token",
                "人を表す木の駒",
                [x, y, h],
                colour=white if j != 1 else ochre,
                cast=True,
            )
            fig.append(f)
        for j, ((x, y), (xx, yy)) in enumerate(zip(p, p[1:])):
            length = np.hypot(xx - x, yy - y)
            yaw = np.degrees(np.arctan2(yy - y, xx - x))
            t = a.object(
                "string",
                "二人を結ぶ赤い糸",
                [(x + xx) / 2, (y + yy) / 2, h + 0.068],
                [length - 0.0421, 0.018, 0.018],
                yaw,
                [1.216, 0.052, 0.014],
                7,
                True,
                links=[fig[j]["id"], fig[j + 1]["id"]],
            )
            a.items.append(t)
            if j == 1:
                a.hero = t
    if n == 8:
        a.hero = a.object(
            "scales",
            "二枚皿の天秤",
            [0, 0, h],
            [0.582, 0.134, 0.471],
            yaw=s * (4 + 3 * k),
            colour=[1.616, 1.644, 1.033],
            cast=True,
        )
        for j in [-1, 1]:
            a.items.append(
                a.object(
                    "weight",
                    "台上の分銅",
                    [j * 0.283, -0.152, h],
                    [0.071, 0.071, 0.045],
                    yaw=j * 16,
                )
            )
    if n == 9:
        wicks = []
        for j in range(7):
            x = 0.287 * (j - 3)
            y = 0.028 * (j - 3) ** 2 - 0.173 if k % 2 else 0.066 * (j % 2) - 0.032
            lamp = a.object(
                "lamp",
                "一つの集まりを表す土の灯",
                [x, y, h],
                [0.197, 0.13, 0.063],
                yaw=-27,
                cast=True,
            )
            a.items.append(lamp)
            v, f = local(lamp)
            tip = v[base("lamp")[0][:, 0] > 0.051, :3]
            q = tip[tip[:, 2].argmax()]
            flame = a.object(
                "blaze", "一つずつの火", q, [0.033, 0.031, 0.094], lamp=lamp["id"]
            )
            wicks.append(vector(q + [0, 0, 0.033]))
            if j == 3:
                a.hero = flame
        a.l.update(
            origin=wicks[3], power=0.172, wick_points=wicks, mode="seven lamps + moon"
        )
    if n == 12:
        for j, x in enumerate(centers):
            t = a.object("piece" + str(j), "溝がつながる石片", [x, 0, h], cast=True)
            a.items.append(t)
            if j == 1:
                a.hero = t
    if n == 12:
        a.box("托板の向こう縁", 0, 0.417, h, 1.725, 0.074, 0.061, rim, 2, True)
    if n in (1, 8):
        a.object("cup", "机の端の杯", [-0.536 * s if n == 8 else -0.724 * s, 0.364, h])
    if n in (1, 5, 12):
        a.object("urn", "置き水", [1.343 * s, 0.447, 0])
    a.actor(
        0.417 * s if n != 8 else (1.305 if k == 1 else 1.12) * s,
        2.651 if n in (1, 5, 12) else 1.991,
        face(-s * 0.73, -1.4),
        "read" if n != 9 else "stand",
        "机の向こうの人",
        colour=blue,
    )


def boundary(a):
    r = spin(-a.az)
    for j in (-1, 0, 1):
        x, y, z = r @ [j * 15.177, 0, 0]
        b = a.box(
            "光で分ける地面" if j == 0 else "両岸の土",
            x,
            y,
            -0.216,
            0.351 if j == 0 else 30,
            68,
            0.216,
            ash,
            1,
            False,
            -a.az,
        )
        if j == 0:
            a.hero = b
        a.ground.append(b["id"])
    for j in (-1, 1):
        x, y, z = r @ [j * 7.209, 14.6, 0]
        a.box(
            "日の道を残す壁",
            x,
            y,
            0,
            (14.153 if a.k == 1 else 14.211),
            0.149,
            4.91 + 14.9 * np.tan(np.radians(a.l["elevation_deg"])),
            ash,
            1,
            True,
            -a.az,
        )
        x, y, z = r @ [j * 1.458, j * 0.31, 0]
        a.items.append(
            a.actor(
                x,
                y,
                face(-x, -y),
                "stand",
                "境の両側の人",
                colour=white if j < 0 else red,
                cast=True,
            )
        )
        x, y, z = r @ [j * 4.627, 1.243, 0]
        a.post(x, y, 4.5, 0.279, c=stone)
    a.box("遠い塀", 0, 10.243, 0, 13.675, 0.316, 1.871, ash, 1, True)


def jars(a):
    n, s = a.index, a.s
    if n == 3:
        for j, xx in enumerate(
            [[-1.671, -1.286, -0.901], [0.031, 0.416, 0.801, 1.186, 1.571]]
        ):
            for i, x in enumerate(xx):
                q = a.object(
                    "urn",
                    "三つの組" if j == 0 else "五つの組",
                    [x, x * 0.072 * s, 0],
                    yaw=9 * i,
                    cast=True,
                    cluster=j + 1,
                )
                a.items.append(q)
                if j == 1 and i == 0:
                    a.hero = q
        a.actor(-2.381 * s, 1.917, face(s, -1), "stand", "数える人", colour=blue)
    else:
        a.box("影を受ける壁", 0, 3.132, 0, 19, 0.39, 5.412, stone, 6, True)
        a.box("比べる台", 0, 0, 0, 3.15, 0.429, 0.571, rim, 2, True)
        for j in [-1, 1]:
            t = a.object(
                "urn",
                "小さい器" if j == -1 else "大きい器",
                [j * 0.74 * s, 0, 0.571],
                np.array([0.31, 0.31, 0.494]) * (1 if j == -1 else 2),
                cast=True,
            )
            a.items.append(t)
            if j == 1:
                a.hero = t
        a.actor(4.714 * s, 0.917, face(s, 0), "stand", "影を見る人", colour=blue)


def shelves(a):
    s = a.s
    for j in (-1, 1):
        a.box("本棚の側板", 1.363 * j, 0, 0, 0.111, 0.557, 2.334, timber, 2, True)
    for j, z in enumerate([0.473, 1.09, 1.707, 2.273]):
        a.box("棚板", 0, 0, z - 0.061, 2.611, 0.543, 0.061, rim, 2, True)
        if j == 3:
            break
        if j == 0:
            for i in [-2, -1, 0, 1, 2]:
                a.items.append(
                    a.object(
                        "roll",
                        "初めの段の巻物",
                        [i * 0.487, 0, z],
                        [0.399, 0.159, 0.153],
                        colour=[0.688, 0.467, 0.221],
                    )
                )
        if j == 1:
            for i in [-1, 0, 1]:
                for t in range(2):
                    a.items.append(
                        a.object(
                            "volume",
                            "次の段の冊子",
                            [i * 0.731, 0, z + 0.101 * t],
                            [0.364, 0.419, 0.101],
                            yaw=3 * i - 2 * t,
                        )
                    )
        if j == 2:
            a.hero = a.object(
                "codex",
                "最後の段の開いた冊子",
                [0, -0.004, z],
                [0.726, 0.431, 0.083],
                cast=True,
            )
            a.items.append(a.hero)
    a.actor(-1.991 * s, -0.119, face(s, 0.3), "stand", "棚をたどる人", colour=blue)


def windows(a):
    s = a.s
    for j in (-1, 0, 1):
        width = 9.423 if j else 1.237
        x = 6.773 * j
        a.box("二窓を分ける壁", x, 0, 0, width, 0.517, 4.93, ash, 1, True)
        if j == 0:
            a.post(0, -0.578, 4.734, 0.243, c=stone)
    for j in (-1, 1):
        x = j * 1.34
        item = a.box("窓台", x, 0, 0, 1.437, 0.53, 0.873, stone, 1, True)
        a.items.append(item)
        if j == s:
            a.hero = item
        a.box("まぐさ", x, 0, 2.932, 1.437, 0.512, 1.998, timber, 2, True)
        a.actor(
            x,
            -0.974,
            face(-j * 0.133, 1),
            "read" if j == s else "stand",
            "窓の前の人",
            colour=white if j == s else blue,
        )
    a.object("olive", "一方の窓の木", [3.461 * s, 6.134, 0], yaw=82, cast=True)
    a.box("もう一方の壁", 0, 13.191, 0, 35, 0.651, 3.817, ochre, 1, True)


def stair(a):
    s = a.s
    for j in range(6):
        y = (j - 2.5) * 0.587
        z = (j + 1) * 0.198
        b = a.box(
            "一つの出来事の段",
            0,
            y,
            0,
            2.912,
            0.586,
            z,
            stone if j % 2 else [0.483, 0.369, 0.227],
            1,
            True,
        )
        a.items.append(b)
        p = pebble(
            a,
            s * (0.522 - 0.147 * j),
            y,
            z,
            red if j == 3 else ink,
            1.731,
            "段のしるし",
        )
        if j == 3:
            a.hero = p
    a.actor(-s * 1.998, -0.78, face(s, 1), "walk", "段に近づく人", cast=True)
    for side in [-1, 1]:
        a.post(side * 1.939, 2.372, 4.921, 0.261, c=stone)


def general(a):
    n, k, s = a.index, a.k, a.s
    if n != 2:
        a.base(c=ash if n != 6 else earth, material=1 if n != 6 else 0)
    if n in desk:
        on_table(a)
    elif n == 2:
        boundary(a)
    elif n in (3, 4):
        jars(a)
    elif n == 6:
        a.hero = a.object("map", "砂の上の流れと道", [0, 0, 0], cast=True)
        a.actor(1.136 * s, 3.026, face(-s, -1), "sit", "道を説明する人", colour=blue)
        a.object("urn", "水がめ", [-1.421 * s, 2.942, 0])
        a.object("olive", "木陰", [-5.468 * s, 3.711, 0], yaw=k * 29, cast=True)
    elif n == 7:
        shelves(a)
    elif n == 10:
        windows(a)
    elif n == 11:
        stair(a)
    if n not in (2, 4, 10):
        y = 5.41 if n != 6 else 9.71
        q = s * 1.724
        for lo, hi in [(-11, q - 0.94), (q + 0.94, 11)]:
            a.box(
                "背後の壁",
                (lo + hi) / 2,
                y,
                0,
                hi - lo,
                0.415,
                5.959,
                ash if n in desk else stone,
                1,
                True,
            )
            a.box(
                "腰の帯",
                (lo + hi) / 2,
                y - 0.274,
                0,
                hi - lo - 0.002,
                0.128,
                0.604,
                blue,
                1,
                True,
            )
        a.box("奥の家", 0, y + 6, 0, 31, 0.71, 2.672, ochre, 1, True)
        if n != 6:
            a.box("窓下の壁", q, y, 0, 1.878, 0.405, 1.443, ash, 1, True)
            a.box("窓桟", q, y, 1.443, 0.047, 0.311, 2.199, timber, 2, True)
            a.box("窓上の壁", q, y, 3.642, 1.878, 0.405, 2.317, ash, 1, True)
            if n not in (3, 8, 9):
                a.object("urn", "壁際の壺", [1.575 * s, 3.882, 0], cast=True)


def edge(a):
    n, k, c, s = a.index, a.k, a.c, a.s
    for side in [s, -s] if n == 4 else [s, -s] if k % 2 else [-s, s]:
        for u in [0.471, 0.365, 0.623, 0.314, 0.513]:
            x = c["eye"][0] + a.width * 0.468 * u * side
            y = c["eye"][1] * (1 - u)
            w = max(0.051, 0.061 * u * a.width)
            if n in desk and abs(y) < 0.728:
                continue
            if n == 6 and abs(y) < 1.31:
                continue
            if n in (10, 11) and abs(y) < 1.971:
                continue
            if any(
                np.hypot(x - b["at"][0], y - b["at"][1]) < w + 0.741
                for b in a.all
                if b["id"] not in a.ground
            ):
                continue
            if n in (2, 6, 11) and k % 2:
                a.post(x, y, 5.223, w, c=rim)
            elif n in (7,) and k == 0:
                a.actor(
                    x,
                    y,
                    face(-x, -y),
                    "stand",
                    "手前の人",
                    colour=[0.069, 0.057, 0.048],
                    cast=True,
                )
            elif (n + k) % 3 == 0:
                a.object(
                    "tube",
                    "柱の端",
                    [x, y, 0],
                    [w * 1.822, w * 1.822, 4.53],
                    colour=ash,
                    material=1,
                    cast=True,
                )
            else:
                a.box("戸口の端", x, y, 0, w * 1.76, 0.241, 5.607, timber, 2, True)
            return


def compose(n, k):
    a = view(n, k)
    general(a)
    edge(a)
    shot = a.finish((n * 17 + k * 37) % 79 - 39)
    shot["diagram"] = {
        "order": [t["id"] for t in a.items] or [a.hero["id"]],
        "idea": [
            "左から二・一・三。間隔を時間の長さに見立てる",
            "壁の切れ間を通る光が二人の間を横切る",
            "左の三つと右の五つは同じ寸法の器",
            "同じ高さの台で影の高さを一対二に近づける",
            "四人の駒と三本の糸。両端は links に記録",
            "一本の川と支流。三つの集落を破線の道で結ぶ",
            "下から巻物、閉じた冊子、開いた冊子。順番だけの見立て",
            "左右同じ腕の長さ。二つの分銅は手前で待機",
            "七つの灯を一つずつ別の教会に対応させる",
            "二つの開口と二人。両側の明暗を変える",
            "手前から奥へ六段。赤い石の四段目が今",
            "三片を左から合わせる。ΦΩΣ ΦΑΙΝΕΙ は光が輝くという意味",
        ][n - 1],
    }
    return shot
