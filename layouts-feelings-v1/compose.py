"""Staging with opposing eyelines, thresholds and small isolated gestures."""

import numpy as np

from frame import local, spin
from plan import Plate, camera, daylight, earth, face, ink, stone, timber, vector

terracotta = [0.377, 0.123, 0.051]
blue = [0.097, 0.156, 0.172]
ash = [0.319, 0.287, 0.248]


def view(n, k):
    s = 1 if (n + k) % 2 else -1
    if n in (2, 3, 5, 7, 12):
        s = -s
    lens = [24, 35, 50, 85, 35][(k + 2 * n) % 5]
    widths = {
        1: 5.382,
        2: 4.97,
        3: 5.92,
        4: 4.123,
        5: 3.841,
        6: 5.239,
        7: 5.817,
        8: 7.138,
        9: 6.31,
        10: 4.312,
        11: 5.337,
        12: 8.129,
    }
    width = widths[n] * [1.07, 0.936, 0.801, 1.283, 1.342][k]
    eye = [0.586, 1.013, 1.538, 3.404, 6.82][k]
    anchor = 1.192 if k in (0, 1, 2) else 0.981 if k == 3 else 0.66
    frac = [0.178, 0.211, 0.198, 0.153, 0.177][k]
    if n in (4, 10):
        frac *= 0.841
    if n == 5:
        lens = [35, 85, 50, 35, 24][k]
        eye = [0.97, 1.248, 1.747, 2.783, 5.169][k]
        anchor = [1.018, 1.14, 1.057, 0.867, 0.798][k]
        width = [3.97, 3.568, 2.806, 3.713, 4.173][k]
        frac = [0.084, 0.125, 0.066, 0.049, 0.079][k]
    if n == 6:
        width += 0.894
    if n == 11:
        width += 1.125
    if n == 12:
        anchor += 0.136
    if n in (6, 3, 1) and k == 0:
        width += 1.116
    if n == 7 and k == 0:
        width += 2.32
        anchor += 0.343
    if n == 6 and k == 4:
        width += 2.173
    if n == 2 and k == 2:
        anchor -= 0.195
        width *= 1.115
    if n == 4:
        width *= 1.136 if k != 2 else 1.486
    if n == 5:
        eye = [1.315, 1.762, 2.147, 3.166, 4.521][k]
        lens = [24, 35, 50, 85, 35][k]
        width = [4.13, 3.811, 2.391, 3.714, 3.063][k]
        anchor = [1.012, 1.042, 0.926, 0.934, 0.768][k]
        frac = [0.071, 0.077, 0.009, 0.076, 0.031][k]
    if [3, 2, 4, 2, 3, 2, 3, 2, 4, 3, 2, 3][n - 1] == k + 1:
        width *= [
            1.144,
            1.097,
            0.891,
            1.141,
            0.951,
            0.913,
            1.137,
            0.96,
            0.935,
            1.178,
            0.942,
            0.944,
        ][n - 1]
        anchor += [
            -0.045,
            -0.094,
            -0.072,
            -0.067,
            0.053,
            -0.026,
            0.06,
            0.012,
            -0.103,
            -0.057,
            0.021,
            -0.068,
        ][n - 1]
        if n == 3:
            eye = 2.996
        if n == 5:
            eye = 2.417
        if n in (8, 9):
            frac *= 1.151
    c, r = camera(0, 0, 0, anchor, eye, lens, width * lens / 36, 0.5 - s * frac)
    az = [-121, 54, 102, -61, 113, -95, 57, -127, 69, -105, 46, 128][(k * 3 + n) % 12]
    el = [16, 29, 18, 49, 25, 13, 19, 26, 43, 36, 17, 23][(n - k * 2) % 12]
    if n in (1, 2, 4, 5, 7, 10, 11) and abs(az) < 57:
        az = 167 * s
    dark = (n, k) in [
        (1, 0),
        (2, 1),
        (3, 0),
        (3, 3),
        (6, 2),
        (7, 1),
        (8, 4),
        (10, 0),
        (10, 2),
        (11, 1),
    ]
    if n == 5:
        az, el = [(-164, 55), (116, 37), (-111, 47), (158, 32), (-132, 48)][k]
    light = daylight(n, k, az, el, dim=dark, inside=n in [1, 5, 7, 10, 11])
    light.update(
        haze=0.013, exposure=0.57 if not dark else 0.81, key=3.092 if not dark else 1.12
    )
    if [3, 2, 4, 2, 3, 2, 3, 2, 4, 3, 2, 3][n - 1] == k + 1:
        light["exposure"] *= (
            0.724 if n in (5, 7) else 0.895 if n in (6, 10, 9) else 1.029
        )
        light["haze"] *= 0.807
    a = Plate(f"{n:02}-{k + 1}", n, k, c, light)
    a.s = s
    a.width = r * 36 / lens
    a.depth = r
    a.az = az
    return a


def table(a, x, y, w, d, h, role="机"):
    a.box(role, x, y, h - 0.071, w, d, 0.071, [0.29, 0.137, 0.054], 2, True)
    for j in (-1, 1):
        a.box(
            "脚板",
            x + j * (w * 0.5 - 0.107),
            y,
            0,
            0.069,
            d - 0.088,
            h - 0.071,
            timber,
            2,
        )
    a.box("貫", x, y, h * 0.312, w - 0.284, 0.054, 0.065, timber, 2)


def threshold(a):
    yaw = -(47 + 6 * a.k) * a.s
    who = a.actor(0, 0, yaw, "reach", "戸に手を置いた人", lead=True)
    # Touch the plank with the leading fingertip, in the frame of the rotated door.
    r = spin(yaw)
    v, f = local(who)
    p = v[:, :3] @ r
    i = p[:, 1].argmax()
    assert 8 in f[(f[:, :3] == i).any(1), 3]
    x, y, z = p[i]
    who["contact"] = vector(v[i, :3])

    def point(dx, dy, h):
        return r @ [dx, dy, h]

    panel = a.object(
        "block",
        "木戸",
        point(x - 0.21, y + 0.0481, 0),
        [1.165, 0.096, 2.312],
        yaw,
        timber,
        2,
        True,
        label="木戸",
    )
    who["touch_id"] = panel["id"]
    for j in [-1, 1]:
        a.object(
            "block",
            "戸口の縦材",
            point(x - 0.21 + j * 0.662, y + 0.064, 0),
            [0.157, 0.299, 2.318],
            yaw,
            ash,
            1,
            True,
            label="戸枠",
        )
    a.object(
        "block",
        "戸の上の横木",
        point(x - 0.21, y + 0.064, 2.318),
        [1.483, 0.306, 0.19],
        yaw,
        timber,
        2,
        True,
        label="まぐさ",
    )
    a.object(
        "block",
        "戸口の上壁",
        point(x - 0.21, y + 0.061, 2.508),
        [1.483, 0.292, 1.524],
        yaw,
        stone,
        1,
        True,
        label="壁",
    )
    for j in [-1, 1]:
        width = 3.249 if j == -a.s else 0.737 if a.k in (2, 3) else 1.193
        a.object(
            "block",
            "戸脇の石壁",
            point(x - 0.21 + j * (0.742 + 0.5 * width), y + 0.135, 0),
            [width, 0.388, 4.032],
            yaw,
            stone,
            1,
            True,
            label="壁",
        )
    for h in [0.338, 1.853]:
        a.object(
            "block",
            "帯金",
            point(x - 0.21, y - 0.011, h),
            [1.102, 0.022, 0.056],
            yaw,
            ink,
            2,
            label="帯金",
        )


def gathering(a):
    n, k, s = a.index, a.k, a.s
    if n == 1:
        a.actor(0, 0, -85 * s, "bow", "口を閉ざす人", lead=True)
        a.actor(
            2.074 * s, 0.762, 128 * s, "call", "問い詰める人", colour=blue, cast=True
        )
        if k < 4:
            a.actor(2.753 * s, -0.515, 67 * s, "stand", "様子を見る人")
        if a.l["night"]:
            a.fire(1.065 * s, 0.45, power=3.2)
    elif n == 2:
        a.actor(
            0,
            0,
            (-177 + 19 * k) * s,
            "shock" if k % 2 else "bow",
            "約束を失った人",
            lead=True,
        )
        a.actor(1.919 * s, 2.377, -31 * s, "leave", "離れる人")
        a.object("seat", "残された腰掛け", [1.08 * s, 0.241, 0], yaw=26 * k)
        a.object("sheet", "落とした紙", [0.593 * s, -0.701, 0], yaw=29 * s)
        if a.l["night"]:
            a.fire(-1.374 * s, 0.194, power=2.9)
    elif n == 3:
        a.actor(0, 0, -(18 + 5 * k) * s, "turn", "顔を隠す背", lead=True)
        for i in range(3):
            x, y = (1.075 + 1.173 * i) * s, 2.152 + 1.106 * (i % 2)
            a.actor(x, y, face(-x, -y), "anger" if i == 1 else "stand", "問い返す人")
        if a.l["night"]:
            a.fire(1.014 * s, 0.786, power=4.38)
    elif n == 4:
        threshold(a)
        a.actor(
            (-2.701 if k == 0 else -2.181) * s,
            4.741 if k == 0 else 3.465,
            -123 * s,
            "walk",
            "遠くを通る人",
        )
        a.object("urn", "傍らの水がめ", [-1.038 * s, 0.424, 0], cast=True)
    elif n == 5:
        table(a, 0, 0, 1.431, 0.883, 0.825)
        a.hero = a.object(
            "letter",
            "二人の手紙",
            [0, -0.052, 0.825],
            [0.414, 0.311, 0.015],
            yaw=s * (19 - 7 * k),
            colour=[1.389, 1.33, 1.115],
        )
        for j in (-1, 1):
            a.actor(
                1.183 * j,
                j * s * 0.127 + 0.112,
                j * 93,
                "bow" if j == s else "withdraw",
                "返事を待つ人" if j == s else "読み終えた人",
                colour=blue if j == s else [0.439, 0.234, 0.102],
            )
    elif n == 6:
        a.actor(0, 0, -(71 + 7 * k) * s, "withdraw", "言葉を探す人", lead=True)
        a.actor(2.628 * s, 0.255, 116 * s, "bow", "頭を下げる人", colour=blue)
        if a.l["night"]:
            a.fire(1.238 * s, 0.733, power=3.922)
    elif n == 7:
        a.actor(0, 0, (-141 + 16 * k) * s, "withdraw", "笑わない人", lead=True)
        for j, (x, y) in enumerate(
            [
                (1.332, -0.304),
                (2.395, 0.139),
                (3.183, 1.209),
                (1.084, 1.436),
                (2.102, 1.632),
                (-1.302, 1.08),
            ]
        ):
            a.actor(
                x * s,
                y,
                face((1.76 - x) * s, 0.72 - y),
                "laugh",
                "声を上げる人",
                cast=j == 1,
            )
        if a.l["night"]:
            a.fire(-0.691 * s, -0.821, power=3.76)
    elif n == 8:
        a.actor(0, 0, -41 * s, "shock", "足が止まった人", lead=True)
        for j in range(3):
            a.actor(
                (j * 0.825 + 1.575) * s, 2.174 + j * 1.501, -28 * s, "leave", "去る人"
            )
        if a.l["night"]:
            a.fire(0.919 * s, -0.238, power=2.729)
    elif n == 9:
        a.actor(0, 0, (-88 + 7 * k) * s, "bow", "輪の外に残った人", lead=True)
        for j, (x, y) in enumerate(
            [
                (2.289, 1.44),
                (3.015, 0.58),
                (3.511, 1.792),
                (2.642, 2.577),
                (4.451, 1.114),
            ]
        ):
            a.actor(
                x * s,
                y,
                face((2.955 - x) * s, 1.437 - y),
                "call" if not j else "stand",
                "招かれた人",
            )
    elif n == 10:
        a.actor(0, 0, -116 * s, "hush", "話を聞いてしまった人", lead=True)
        a.box("聞き手を隠す壁", -2.381 * s, 0.902, 0, 5.891, 0.382, 3.71, ash, 1, True)
        for j in (1, 2):
            a.actor(
                (0.725 + 1.08 * j) * s,
                2.846,
                (-84 if j == 1 else 103) * s,
                "hush" if j == 1 else "bow",
                "密談する人",
            )
        if a.l["night"]:
            a.fire(0.976 * s, -0.347, power=2.115)
    elif n == 11:
        a.actor(0, 0, -91 * s, "withdraw", "一人だけ離れている人", lead=True)
        for j, (x, y) in enumerate(
            [
                (2.693, -0.959),
                (1.876, -0.076),
                (2.415, 1.002),
                (3.636, 1.288),
                (3.939, -0.118),
            ]
        ):
            a.actor(
                x * s,
                y,
                face((2.994 - x) * s, 0.286 - y),
                "stand" if j in [2, 3] else "sit",
                "家の人",
                height=1.26 if j == 1 else None,
            )
        table(a, 3.01 * s, 0.101, 0.704, 0.531, 0.357, "低い食卓")
        a.object("lamp", "食卓の土灯", [3.01 * s, 0.101, 0.357])
        if a.l["night"]:
            a.fire(0.873 * s, 0.404, power=3.82)
    else:
        a.actor(0, 0, (151 + 7 * k) * s, "leave", "道を引き返す人", lead=True)
        a.actor(2.678 * s, 2.89, 114 * s, "call", "指し示す人", colour=blue)
        a.actor(3.907 * s, 3.38, 123 * s, "stand", "立ち会う人")


def setting(a):
    n, s, k = a.index, a.s, a.k
    inside = n in (1, 5, 7, 10, 11)
    if n == 12:
        for i in [-1, 0, 1]:
            x = 20 * i
            width = 36.636 if i else 3.362
            g = a.box(
                "道の土" if not i else "道の縁",
                x,
                0,
                -0.32,
                width,
                80,
                0.32,
                [0.475, 0.349, 0.221] if not i else [0.159, 0.129, 0.077],
                0,
            )
            a.ground.append(g["id"])
    else:
        a.base(c=ash if inside or n == 4 else earth, material=1 if inside else 0)
    if n == 6:
        a.post(-0.73 * s, 3.519, 4.71, 0.244, c=stone)
        a.post(3.844 * s, 3.519, 4.71, 0.244, c=stone)
    if n in (8, 9, 12):
        for j in [-1, 1]:
            a.object(
                "olive",
                "道端の木",
                [j * 6.32, 3.655 if j != s else 8.536, 0],
                yaw=k * 48 + j * 12,
                cast=True,
            )
            a.box("道の外の壁", j * 8.056, 16.4, 0, 10.432, 0.706, 3.63, stone, 1, True)
        if n in (8, 12):
            a.object("urn", "道に残る水がめ", [1.494 * s, -0.953, 0], cast=True)
    elif inside:
        y = 6.68
        q = 2.311 * s
        for lo, hi in [(-14, q - 0.863), (q + 0.863, 14)]:
            a.box("石の壁", (lo + hi) / 2, y, 0, hi - lo, 0.52, 5.98, stone, 1, True)
            a.box(
                "壁の足元",
                (lo + hi) / 2,
                y - 0.373,
                0,
                hi - lo - 0.002,
                0.224,
                0.496,
                ash,
            )
        a.box("腰壁", q, y, 0, 1.721, 0.52, 1.667, stone, 1, True)
        a.box("窓の縦木", q, y, 1.667, 0.097, 0.393, 3.311, timber, 2, True)
        a.box("窓上の壁", q, y, 4.978, 1.721, 0.52, 1.002, stone, 1, True)
        for j in [-1, 1]:
            a.post(j * 5.346, 4.99, 5.881, 0.389, c=ash)
    else:
        for j in [-1, 1]:
            a.box("家の壁", j * 5.717, 7, 0, 8.213, 1.04, 3.916, stone, 1, True)
            a.box("木の扉", j * 3.827, 6.429, 0, 1.47, 0.101, 2.326, timber, 2)
        if n == 2:
            a.object("olive", "庭の木", [-4.71 * s, 2.145, 0], yaw=72, cast=True)
        elif n in (3, 6):
            a.box("庭の塀", 0, 13, 0, 25, 0.512, 1.22, ash, 1, True)


def foreground(a):
    n, k, c, s = a.index, a.k, a.c, a.s
    order = [-s, s] if k % 2 else [s, -s]
    for side in order:
        for u in [0.436, 0.519, 0.344, 0.666, 0.272]:
            x = c["eye"][0] + a.width * 0.47 * u * side
            y = c["eye"][1] * (1 - u)
            w = max(0.097, 0.052 * u * a.width)
            if any(
                np.hypot(x - b["at"][0], y - b["at"][1]) < w + 0.966
                for b in a.all
                if b["id"] not in a.ground
            ):
                continue
            kind = (k + n) % 4
            if (
                kind in (2, 3)
                and k < 3
                and y > c["eye"][1] + 1.3
                and n in (1, 3, 7, 8, 9, 11, 12)
            ):
                a.actor(
                    x,
                    y,
                    face(-x, -y),
                    "stand",
                    "端から見守る人",
                    colour=[0.061, 0.055, 0.052],
                    cast=True,
                )
            elif kind == 0 or n in (1, 6, 10, 11):
                a.post(x, y, 5.417, w, c=ash)
            elif kind == 1 and n in (3, 6, 8, 12, 9) and k < 3:
                a.object(
                    "urn", "手前の水がめ", [x, y, 0], [0.469, 0.469, 1.147], cast=True
                )
            elif n in (8, 9, 12):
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
    if a.l["night"]:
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
    gathering(a)
    setting(a)
    foreground(a)
    lightcut(a)
    return a.finish((n * 17 + 43 * k) % 83 - 41)
