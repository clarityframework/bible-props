"""Colonnade, threshold, transverse light, and seated and standing assemblies."""

import numpy as np

from frame import spin
from plan import Plate, camera, daylight, face, ink, stone, timber, white

dark = [0.136, 0.167, 0.141]
wine = [0.274, 0.044, 0.051]
gold = [0.86, 0.479, 0.117]
grey = [0.384, 0.349, 0.302]
sun = {
    (1, 1): (-130, 23),
    (1, 3): (-130, 25),
    (2, 0): (-130, 23),
    (2, 1): (-130, 24),
    (2, 4): (116, 26),
    (3, 0): (116, 28),
    (3, 4): (116, 27),
    (4, 0): (-130, 25),
    (4, 3): (116, 27),
    (4, 4): (-130, 24),
    (5, 1): (116, 26),
    (5, 3): (116, 28),
    (6, 2): (-130, 24),
    (6, 3): (-130, 25),
    (8, 0): (-130, 24),
    (8, 2): (-130, 21),
    (8, 4): (-130, 23),
    (9, 1): (-130, 21),
    (9, 3): (-130, 23),
    (10, 0): (116, 25),
    (10, 2): (-110, 23),
    (10, 4): (116, 29),
    (11, 0): (-130, 22),
    (12, 0): (-130, 23),
    (12, 1): (116, 28),
    (12, 2): (-130, 25),
}
sun[5, 2] = (-129, 19)


def view(n, k):
    eye = [0.569, 1.105, 1.628, 3.862, 7.54][k]
    if n == 4:
        eye = [3.735, 4.386, 5.832, 7.17, 8.98][k]
    if n == 9:
        eye = [0.31, 0.96, 1.431, 2.534, 4.56][k]
    lens = [24, 35, 50, 85, 35][(k + 3 * n) % 5]
    width = [6.56, 5.31, 7.16, 10.502, 8.311][(k + n) % 5]
    if n in (1, 4, 10):
        width += 3.3
    if n == 9:
        width = [13.82, 15.416, 16.7, 19.76, 17.02][k]
        lens = [24, 35, 50, 24, 35][k]
    if n == 11:
        width *= 0.881
    if n in (3, 6, 12) and k == 2:
        width = 5.46
    if n == 1 and k == 2:
        lens = 85
    s = 1 if (n * 7 + k) % 2 else -1
    if n in (2, 5, 10):
        s = -s
    side = [0.127, 0.21, 0.152, 0.104, 0.206][k] * s
    if n == 9 and k == 1:
        side = -0.076
    if n == 2 and k in (1, 4):
        side = 0.103 * s
    z = {
        1: 1.71,
        2: 1.113,
        4: 0.94,
        6: 0.932,
        8: 0.814,
        9: 4.642,
        10: 0.585,
        11: 1.218,
    }.get(n, 1.231)
    high = z + (0.236 if k < 2 else 0 if k == 2 else -0.31)
    if n == 9:
        high = [2.845, 3.797, 3.833, 4.623, 4.056][k]
    if n in (2, 5) and k in (3, 4):
        width += 3.15
    if n == 4 and k in (0, 3):
        width -= 2.451
    if n == 6:
        high -= 0.136
    if n == 6 and k == 2:
        width = 6.23
    if n == 3 and k == 3:
        width += 1.21
        high += 0.486
    if n == 4 and k == 2:
        width += 0.654
        high -= 0.481
    if n == 12 and k in (1, 4):
        width *= 0.831
    chosen = k + 1 == [3, 5, 3, 4, 3, 4, 1, 4, 4, 5, 2, 4][n - 1]
    if chosen:
        width *= [
            0.94,
            0.901,
            1.068,
            1.012,
            0.959,
            1.09,
            1.035,
            0.863,
            1.049,
            0.911,
            1.046,
            0.95,
        ][n - 1]
        high += [
            0.038,
            0.231,
            -0.054,
            -0.219,
            0.078,
            0.292,
            0.111,
            0.048,
            0.21,
            0.052,
            -0.011,
            0.116,
        ][n - 1]
        if n == 2:
            side = -0.142
        if n == 3:
            side *= 1.15
        if n == 9:
            side *= 1.06
        if n == 11:
            side *= 0.81
    cam, dist = camera(0, 0, 0, high, eye, lens, width * lens / 36, 0.5 - side)
    az = [59, 112, -119, 78, -65, 132, 103, -75, 127, -98, 53, -58][(2 * k + n) % 12]
    e = [21, 29, 15, 28, 19, 13, 31, 17, 23, 14, 25, 33][(3 * k + n) % 12]
    if n == 7:
        az = [13, -17, 31, -29, 21][k]
        e = [16, 25, 19, 12, 26][k]
    if n in (10, 3):
        az = [59, -67, 118, -124, 47][k]
    if n != 7:
        az, e = sun.get((n, k), (az, e))
    light = daylight(n, k, az, e, dim=(n, k) in [(8, 1), (11, 2)], inside=True)
    light.update(
        key=3.89 if not light["night"] else 1.43,
        haze=0.015 if n != 1 else 0.0091,
        exposure=0.639 if not light["night"] else 0.76,
    )
    a = Plate(f"{n:02}-{k + 1}", n, k, cam, light)
    if chosen:
        a.l["haze"] *= 0.794
        a.l["exposure"] *= 0.869 if n in (1, 6, 7, 9, 10, 12) else 0.941
    a.s = s
    a.width = dist * 36 / lens
    a.depth = dist
    a.az = az
    a.h = 10.92 if n == 9 else 9.552
    a.end = 2.392 if n == 7 else 8.616
    return a


def on_axis(x, y, yaw, dx, dy):
    return np.array([x, y]) + (spin(yaw) @ np.array([dx, dy, 0]))[:2]


def chair(a, x, y, yaw, role="列席者", lead=False, empty=False):
    if empty:
        return a.object("hallseat", "空いた椅子", [x, y, 0], yaw=yaw, cast=True)
    who = a.actor(
        x,
        y,
        yaw,
        "sit",
        role,
        lead=lead,
        height=1.714 if lead else a.rng.uniform(1.585, 1.746),
    )
    scale = who["scale"][2]
    # The little riser stops short of the lower folds, leaving the feet free.
    sx, sy = on_axis(x, y, yaw, 0, -0.021 * scale)
    h = 0.4559 * scale
    seat = a.box(
        "箱椅子",
        sx,
        sy,
        0,
        0.548 * scale,
        0.406 * scale,
        h,
        [0.205, 0.101, 0.044],
        2,
        True,
        yaw,
    )
    bx, by = on_axis(x, y, yaw, 0, -0.263 * scale)
    a.box(
        "椅子の背",
        bx,
        by,
        0,
        0.547 * scale,
        0.0778 * scale,
        0.882 * scale,
        timber,
        2,
        False,
        yaw,
    )
    who["seat_id"] = seat["id"]
    return who


def rows(a, r, start, stop, count, shift=0, except_at=99):
    for j in [-1, 1]:
        for i, y in enumerate(np.linspace(start, stop, count)):
            x = j * r + shift + 0.042 * a.rng.normal()
            if abs(y) < 0.511 and j == except_at:
                continue
            if y < 0 and not a.visible(x, y, 0.74):
                continue
            chair(a, x, y, -90 * j + a.rng.uniform(-7, 7))


def papers(a, x, y, yaw=0, w=1.5):
    # Solid reading desk. Use the proportions of the trestles of the low table.
    extra = 0.255 if a.index == 12 else 0.036
    a.box(
        "書見台の板",
        x,
        y,
        0.696 + extra,
        w,
        0.631,
        0.087,
        [0.306, 0.123, 0.04],
        2,
        True,
        yaw,
    )
    for j in [-1, 1]:
        tx, ty = on_axis(x, y, yaw, j * (w * 0.5 - 0.134), 0)
        a.box("脚板", tx, ty, 0, 0.095, 0.56, 0.696 + extra, timber, 2, True, yaw)
    a.box("貫", x, y, 0.226, w - 0.364, 0.087, 0.078, timber, 2, True, yaw)
    if a.index == 12:
        a.box(
            "書見台の飾り縁",
            x,
            y,
            0.658 + extra,
            0.802,
            0.529,
            0.038,
            gold,
            1,
            False,
            yaw,
        )

    def put(k, role, u, v, t):
        return a.object(
            k, role, [*on_axis(x, y, yaw, u, v), 0.783 + extra], yaw=yaw + t
        )

    put("inkpot", "机の墨壺", -0.451, 0.161, 0)
    put("reed", "葦ペン", 0.327, -0.062, 145)
    doc = put("sheet", "机の文書", -0.044, 0.012, -5)
    doc["colour"] = [1.46, 1.423, 1.507]
    return doc


def scene(a):
    n, k, s = a.index, a.k, a.s
    if n == 1:
        for i in range(4):
            a.box(
                "壇の段",
                0,
                0,
                0.17 * i,
                5.26 - i * 0.638,
                3.803 - i * 0.51,
                0.17,
                white if i % 2 == 1 else grey,
                1,
                True,
            )
        a.hero = a.object(
            "throne",
            "遠い王座",
            [0, 0, 0.68],
            yaw=181 + s * (3 + 4 * k),
            colour=[1.46, 1.274, 1.081],
            cast=True,
        )
        for j in (-1, 1):
            a.actor(j * 3.169, 1.116, -j * 142, "stand", "控える人", colour=ink)
            if k != 1:
                for t in range(2):
                    chair(a, j * 3.398, -2.771 - t * 1.621, 88 * j)
    if n == 2:
        chair(a, 0, 0, -90 * s, "席で向き合う人", True)
        for x, j in [(0, s), (3.416 * s, -s)]:
            for t in range(-3, 5):
                if t == 0 and j == s:
                    continue
                y = t * 1.247
                if a.visible(x, y, 0.64):
                    chair(a, x + 0.147 * s * y, y, -90 * j + a.rng.uniform(-8, 8))
    if n == 3:
        a.actor(0, 0, -114 * s, "call", "柱の間の話し手", lead=True)
        for j in [-1, 1]:
            for t in range(4):
                y = -0.538 + t * 1.281
                chair(a, j * (1.639 + 0.366 * t), y, face(-j * 2, -y))
    if n == 4:
        a.actor(0, 0, -93 * s, "call", "輪の中央の発言者", lead=True)
        for theta in np.linspace(-161, 161, 14):
            x = 3.74 * np.sin(np.radians(theta))
            y = 3.224 * np.cos(np.radians(theta))
            if a.visible(x, y, 0.656):
                chair(a, x, y, face(-x, -y))
        a.object("table", "中央の机", [1.282 * s, 0.815, 0], [1.11, 0.637, 0.592])
        a.object("sheet", "机の紙", [1.282 * s, 0.815, 0.592])
    if n == 5:
        a.actor(0, 0, -112 * s, "stand", "立ち上がった人", lead=True)
        chair(a, -s * 0.628, 0.574, 61 * s, empty=True)
        for x, j in [(0, s), (3.844 * s, -s)]:
            for t in range(-3, 5):
                if j == s and t in (0, 1):
                    continue
                if t == -3 and a.depth < 6.71:
                    continue
                y = t * 1.24
                if a.visible(x, y, 0.62):
                    chair(a, x + 0.082 * s * y, y, -j * 92 + a.rng.uniform(-12, 13))
    if n == 6:
        a.actor(0, 0, 164 * s, "read", "順番が来た人", lead=True)
        papers(a, 0.198 * s, -0.791, 7 * s)
        for i in range(5):
            x = (1.094 + 0.476 * i + 0.431 * (i % 2)) * s
            y = 1.049 + i * 1.232
            a.actor(x, y, face(-x, -y), "stand", "順を待つ人")
        chair(a, 1.852 * s, -1.038, 91 * s)
    if n == 7:
        a.actor(
            0,
            0,
            -147 * s,
            "stand",
            "戸口に立つ人",
            lead=True,
            colour=[0.114, 0.117, 0.102],
        )
        for j in (-1, 1):
            a.actor(2.941 * j, -0.674, 83 * j, "stand", "迎える人", colour=ink)
            for y in [-2.074, -3.426]:
                if a.visible(2.55 * j, y):
                    chair(a, 2.55 * j, y, face(-2.51 * j, -y))
    if n == 8:
        a.actor(-3.294 * s, 6.449, -71 * s, "walk", "奥を去る人", colour=ink)
        a.hero = a.object(
            "hallseat",
            "一脚だけ光の中に残る椅子",
            [0, 0, 0],
            yaw=-119 * s,
            cast=True,
            colour=[2.11, 1.713, 1.147],
        )
        for j in [-1, 1]:
            for i in range(6):
                x = j * (1.59 + a.rng.uniform(-0.288, 1.056))
                y = 1.43 * i - 2.158
                chair(a, x, y, a.rng.uniform(-68, 74) + j * 95, empty=True)
        for x, y in [(0.743 * s, -0.371), (-0.593 * s, 0.863), (0.164, 2.089)]:
            a.object("sheet", "落ちた紙", [x, y, 0], yaw=a.rng.uniform(-170, 170))
        if k == 1:
            a.fire(-0.961 * s, -0.351, power=3.57)
    if n == 9:
        a.actor(
            0,
            0,
            17 * s,
            "stand",
            "高い天井の下の人",
            lead=True,
            colour=[1.198, 0.766, 0.397],
        )
        a.actor(3.856 * s, 4.731, 141 * s, "walk", "奥に向かう人", colour=ink)
    if n == 10:
        a.actor(0, 0, s * (-50 - 24 * k), "walk", "格子の光を踏む人", lead=True)
        for j in (-1, 1):
            a.actor(j * 3.519, 3.03, 161 * j, "stand", "奥の立会人")
    if n == 11:
        a.actor(
            0,
            0,
            -98 * s,
            "stand",
            "声を落とす人",
            lead=True,
            colour=[1.034, 0.779, 0.411],
        )
        a.actor(
            0.912 * s,
            -0.141,
            66 * s,
            "stand",
            "耳を寄せる人",
            colour=[0.082, 0.147, 0.164],
        )
        a.post(-1.109 * s, 0.728, a.h, 0.661, c=dark)
        for i in range(3):
            chair(a, 2.688 * s, i * 1.216 + 2.049, 131 * s)
        if k == 2:
            a.fire(0.303 * s, -1.415, power=4.108)
    if n == 12:
        a.actor(0, 0, -132 * s, "read", "告知する人", lead=True)
        papers(a, 0.291 * s, -0.822, -9 * s, 1.421)
        rows(a, 2.491, -2.26, 3.712, 6)


def hall(a):
    n, s, k, H, E = a.index, a.s, a.k, a.h, a.end
    a.base(c=[0.401, 0.343, 0.252], material=6, role="象嵌の石床")
    # Open along both sides so sunlight can strike the rear wall obliquely.
    gap = 1.61 if n == 7 else 1.156
    centre = 0 if n in (7, 9) else -2.271 * s if n in (1, 8, 10) else -1.351 * s
    for left, right in [(-19, centre - gap), (centre + gap, 19)]:
        a.box("壁", (left + right) / 2, E, 0, right - left, 0.434, H, stone, 1, True)
        x = (left + right) / 2
        for z, h, c in [
            (0, 0.286, dark),
            (0.286, 1.311, grey),
            (1.597, 0.105, wine),
            (1.702, 0.091, gold),
        ]:
            a.box("腰壁", x, E - 0.326, z, right - left - 0.003, 0.217, h, c)
    if n != 7:
        a.box("窓下壁", centre, E, 0, 2 * gap - 0.002, 0.432, 2.902, stone)
        for offset in [-0.357, 0.357]:
            a.box(
                "窓の桟",
                centre + offset,
                E,
                2.902,
                0.084,
                0.294,
                3.704,
                timber,
                2,
                True,
            )
        a.box("窓上壁", centre, E, 6.606, 2 * gap - 0.002, 0.432, H - 6.606, stone)
    else:
        a.box("門の上壁", centre, E, 4.27, 2 * gap - 0.002, 0.431, H - 4.27, stone)
        a.box("まぐさ", centre, E, 4.06, 2 * gap - 0.002, 0.512, 0.21, timber, 2, True)
    a.box("天井", 0, E - 20, H, 27.16, 40, 0.341, timber, 2)
    for j in (-1, 1):
        x = 6.474 * j
        for i in range(10):
            y = E - 1.467 - 3.797 * i
            if y < a.c["eye"][1] - 1.2:
                break
            a.post(x, y, H - 1.2, 0.594, c=white if (n + k) % 3 else dark)
        a.box("列柱の梁", x, E - 18.339, H - 1.2, 1.285, 36.19, 1.2, dark, 1, True)
    for i in range(8):
        y = E - 1.467 - 3.797 * i
        if y < a.c["eye"][1] - 2:
            break
        a.box(
            "梁", 0, y, H - 0.479, 11.652, 0.448, 0.479, [0.349, 0.216, 0.113], 2, True
        )


def frame(a):
    s, k, n = a.s, a.k, a.index
    eye = a.c["eye"]
    # An aisle seen through the edge of a column, rail or passage.
    added = 0
    if n == 4 and k >= 2:
        u = 0.305
        y = eye[1] * (1 - u)
        z = eye[2] * (1 - u) + a.c["look"][2] * u - 0.381 * a.width * u
        if all(abs(o["at"][1] - y) > 0.94 for o in a.people):
            a.box(
                "二階の腰壁",
                eye[0],
                y,
                0,
                min(6, a.width * u * 1.48),
                0.112,
                z - 0.16,
                grey,
                1,
                True,
            )
            a.box(
                "二階の笠木",
                eye[0],
                y,
                z - 0.16,
                min(6, a.width * u * 1.48),
                0.184,
                0.16,
                timber,
                2,
                True,
            )
            return
    for side in [
        s if k % 3 != 1 and n != 5 else -s,
        -s if k % 3 != 1 and n != 5 else s,
    ]:
        for u in (
            [0.492, 0.611, 0.414, 0.706, 0.388, 0.271]
            if n != 4
            else [0.491, 0.333, 0.586]
        ):
            x = eye[0] + side * 0.465 * a.width * u
            y = eye[1] * (1 - u)
            radius = min(0.512, max(0.152, 0.0541 * u * a.width))
            if any(
                np.hypot(x - b["at"][0], y - b["at"][1]) < radius + 0.958
                for b in a.all
                if b["at"][2] < 2 and b["id"] not in a.ground
            ):
                continue
            if abs(x) > 9.217 or abs(abs(x) - 6.474) < radius + 0.661:
                continue
            if n == 4:
                z = eye[2] * (1 - u) + a.c["look"][2] * u
                a.box(
                    "高廊の手すり",
                    x,
                    y,
                    0,
                    radius * 2,
                    0.415,
                    z + 0.105 * a.width * u,
                    timber,
                    2,
                    True,
                )
            elif (n + k) % 3 == 2 and n not in (3, 9):
                a.box("戸の縁", x, y, 0, radius * 2, 0.436, a.h - 0.48, timber, 2, True)
            else:
                a.post(x, y, a.h - 0.48, radius, c=dark if n % 2 else white)
            added += 1
            break
        if n != 3 and added:
            break


def lightcut(a):
    n = a.index
    if n == 7:
        return
    yaw = -a.az
    v = spin(yaw)
    far = 34.03
    step = 1.314 if n == 10 else 2.97
    gap = 0.37 if n == 10 else 0.94 if n in (8, 3) else 0.724
    if n == 11:
        gap = 0.32
    if n == 10:
        gap = 0.67
    for i in range(-4, 5):
        if i == 0:
            continue
        center = v @ np.array([step * i, far, 0])
        wid = step - gap
        if abs(i) == 1:
            wid = 2 * (step - gap) - 0.004 if n != 10 else step - gap
        wid = min(wid, step - 0.012)
        if abs(center[0]) < 20.58 or abs(center[1]) > 36:
            continue
        a.box("画外の遮光柱", *center[:2], 0, wid, 0.31, 26, grey, 1, True, yaw)
    if n == 10:
        for j in range(-2, 3):
            z = far * np.tan(np.radians(a.l["elevation_deg"])) + 0.51 + j * 0.949
            p = v @ np.array([0, far + 0.2432, 0])
            if z > 0.5:
                a.box("格子の横桟", *p[:2], z, 11.97, 0.176, 0.337, dark, 1, True, yaw)


def compose(n, k):
    a = view(n, k)
    scene(a)
    hall(a)
    frame(a)
    lightcut(a)
    return a.finish((n * 19 + 31 * k) % 87 - 43)
