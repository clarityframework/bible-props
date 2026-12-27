"""Staging twelve small actions, indexed by subject and camera height."""

import numpy as np

from frame import base, local, spin
from plan import Plate, camera, daylight, earth, face, stone, timber, vector

ash = [0.344, 0.295, 0.24]
clay = [0.426, 0.142, 0.055]
blue = [0.083, 0.138, 0.16]
inside = (1, 2, 7, 9, 12)
fields = (4, 8, 11)


def view(n, k):
    s = 1 if (n + k) % 2 else -1
    lens = [24, 35, 50, 85, 35][(k + n * 2) % 5]
    width = [
        2.813,
        2.493,
        4.814,
        4.436,
        4.631,
        4.477,
        3.672,
        6.82,
        4.274,
        4.13,
        3.625,
        1.585,
    ][n - 1] * [1.151, 0.938, 1.028, 0.745, 1.375][k]
    anchor = [
        0.629,
        0.416,
        0.625,
        1.124,
        0.862,
        1.187,
        0.669,
        1.274,
        0.857,
        1.075,
        0.601,
        0.891,
    ][n - 1]
    eye = [0.387, 1.003, 1.562, 2.843, 5.239][k]
    frac = [0.205, 0.157, 0.202, 0.16, 0.143][k]
    if n in (1, 2, 3, 7, 11):
        eye = [0.236, 0.604, 1.271, 2.169, 3.079][k]
    if n in (5, 6, 9, 10):
        frac *= 0.92
    if n == 3:
        width *= 1.121 if k == 2 else 1
    if n == 8:
        width *= 0.853
        anchor = 1.039
    if n == 11:
        anchor = 0.626
        frac = 0.171
    if n == 4 and k == 3:
        width *= 1.178
    if n == 9:
        anchor += 0.039 if k != 1 else -0.061
    if n == 6:
        frac = 0.217
        width *= 1.151
    if n == 2:
        eye = [0.39, 0.717, 1.135, 1.81, 2.659][k]
        lens = [50, 85, 35, 85, 50][k]
    if n == 12:
        eye = [0.713, 0.938, 1.317, 1.659, 2.309][k]
        width = [1.64, 1.23, 2.45, 1.195, 2.311][k]
        lens = [50, 85, 35, 85, 50][k]
    # The tight variants leave room for the hands to move across the light.
    if (n, k) == (1, 2):
        width *= 0.891
        anchor = 0.548
        eye = 1.182
        frac = 0.163
    if (n, k) == (2, 3):
        width *= 1.238
        eye = 1.683
        anchor = 0.457
        frac = 0.063
    if (n, k) == (3, 1):
        width *= 0.917
        eye = 0.714
        anchor = 0.647
        frac = 0.191
    if (n, k) == (4, 1):
        width *= 1.099
        eye = 0.891
        anchor = 0.981
    if (n, k) == (5, 0):
        width *= 0.902
        eye = 0.637
        anchor = 0.782
        frac = 0.177
    if (n, k) == (6, 1):
        width *= 0.972
        eye = 1.215
        anchor = 1.016
    if (n, k) == (7, 2):
        width *= 0.909
        eye = 1.185
        anchor = 0.623
        frac = 0.15
    if (n, k) == (8, 0):
        width *= 0.962
        eye = 0.603
        anchor = 1.094
        frac = 0.172
    if (n, k) == (9, 3):
        width *= 1.118
        eye = 3.181
        anchor = 0.75
        frac = 0.186
    if (n, k) == (10, 0):
        width *= 0.962
        eye = 0.622
        anchor = 1.027
        frac = 0.146
    if (n, k) == (11, 2):
        width *= 0.931
        eye = 1.073
        anchor = 0.573
        frac = 0.187
    if (n, k) == (12, 3):
        width *= 0.856
        eye = 1.371
        anchor = 0.857
        frac = 0.111
    c, r = camera(0, 0, 0, anchor, eye, lens, width * lens / 36, 0.5 - s * frac)
    az = [-114, 67, 38, -88, 123, 101, -141, 74, -57, 142, -65, -103][(k * 3 + n) % 12]
    el = [19, 32, 41, 23, 31, 18, 47, 37, 27, 49, 17, 31][(n - 2 * k) % 12]
    if n in (1, 12):
        el = [17, 28, 14, 21, 23][k]
    if n == 2:
        az, el = [(-86, 27), (72, 34), (-92, 41), (-77, 31), (128, 46)][k]
    if n == 10:
        az, el = [(-119, 27), (88, 34), (-92, 41), (-117, 31), (128, 46)][k]
    if n == 8:
        az, el = [(-48, 11), (72, 16), (25, 9), (-67, 14), (136, 12)][k]
    if n == 8 and k in (0, 2):
        el = 13
        az = [-64, 0, 53][k]
    if n in (2, 7, 9, 10) and abs(az) < 54:
        az += 110 * s
    dark = n in (1, 12)
    light = daylight(n, k, az, el, dim=dark, inside=n in inside)
    light.update(
        haze=0.009 if n in inside else 0.013,
        exposure=0.57 if not dark else 0.724,
        key=3.345 if not dark else 0.667,
    )
    a = Plate(f"{n:02}-{k + 1}", n, k, c, light)
    a.s = s
    a.width = r * 36 / lens
    a.depth = r
    a.az = az
    return a


def table(a, x, y, w, d, h, role="机"):
    a.box(role, x, y, h - 0.063, w, d, 0.063, [0.294, 0.15, 0.06], 2, True)
    for j in (-1, 1):
        a.box(
            "脚板",
            x + j * (w * 0.5 - 0.107),
            y,
            0,
            0.069,
            d - 0.088,
            h - 0.063,
            timber,
            2,
        )
    a.box("貫", x, y, h * 0.312, w - 0.284, 0.052, 0.061, timber, 2)


def play(a):
    n, k, s = a.index, a.k, a.s

    def worker(x, y, how, role, **opts):
        return a.actor(x, y, face(-x, -y), how, role, **opts)

    if n == 1:
        a.hero = a.fire(0, 0, 0, 2.314)
        for i in range(11):
            theta = i * 24 - 120
            x, y, z = spin(theta) @ [0, 0.366, 0]
            a.box("かまどの縁", x, y, 0, 0.127, 0.123, 0.346, clay, 4, True, theta)
        worker(0.712 * s, 0.753, "mend", "火を起こす人", colour=[0.552, 0.36, 0.226])
        a.object("bowl", "こね鉢", [-0.571 * s, 0.311, 0])
        a.object("urn", "朝の水", [-0.856 * s, 0.55, 0])
        a.object(
            "log", "燃料", [1.078 * s, -0.22, 0], [0.694, 0.121, 0.124], yaw=5 * k - 11
        )
    if n == 2:
        h = 0.308
        table(a, 0.121 * s, 0, 1.438, 0.671, h, "食卓")
        a.hero = a.object(
            "bread",
            "分けるパン",
            [0, 0.073, h],
            [0.362, 0.335, 0.074],
            yaw=-16,
            cast=True,
            colour=[1.71, 1.685, 1.281],
        )
        for j in [-1, 1]:
            a.object("cup", "杯", [j * 0.452, 0.211, h])
            a.object(
                "figs" if j == s else "bowl",
                "食べ物",
                [j * 0.396, -0.095, h],
                [0.241, 0.237, 0.111],
            )
        worker(
            s * 0.023,
            0.922,
            "mend",
            "分ける人",
            colour=[0.396, 0.204, 0.146],
            height=1.645,
        )
        worker(1.57 * s, 0.166, "sit", "受け取る人")
        if k != 3:
            worker(-s * 1.289, 0.004, "sit", "隣の人")
        a.object("urn", "水がめ", [0.774 * s, 0.916, 0])
    if n == 3:
        a.actor(0, 0, (103 + 11 * k) * -s, "mend", "ほつれ目を探す人", lead=True)
        worker(1.912 * s, 0.114 if k % 2 else 0.66, "mend", "糸を渡す人", colour=clay)
        a.object("net", "繕う網", [s * 0.909, -0.574, 0], [0.802, 0.377, 0.166], yaw=-9)
        a.object(
            "mesh",
            "干し台と網",
            [s * 1.194, 1.826, 0],
            [2.654, 0.54, 1.314],
            yaw=9 * s,
            cast=True,
        )
        a.object("rope", "引き綱", [-0.761 * s, 0.107, 0], yaw=73)
        a.object("skiff", "陸に上げた舟", [-1.729 * s, 4.377, 0], yaw=61 * s, cast=True)
    if n == 4:
        a.actor(
            0,
            0,
            -s * (79 + 10 * k),
            "work",
            "風に向かう人",
            lead=True,
            choice=0,
            height=1.635,
        )
        table(a, 0.773 * s, 0, 0.674, 0.825, 0.798, "ふるい台")
        a.object(
            "sieve",
            "盛った穀粒と箕",
            [0.799 * s, 0, 0.798],
            [0.576, 0.542, 0.194],
            yaw=5,
            cast=True,
        )
        for j in range(4):
            a.object(
                "barley",
                "刈った麦",
                [-s * (0.918 + 0.393 * j), 0.213 + 0.521 * j, 0],
                yaw=90 * s,
                cast=True,
            )
        a.object("sack", "集めた実", [-s * 0.629, -0.477, 0])
        worker(-s * 3.527, 2.678, "work", "風を待つ人")
    if n == 5:
        a.actor(
            0,
            0,
            -s * (69 + 12 * k),
            "haul",
            "引き上げた水を前に息を継ぐ人",
            lead=True,
            choice=1,
            cast=True,
        )
        a.object("well", "井戸枠", [s * 1.868, 0.934, 0], cast=True)
        a.object(
            "tube",
            "水面",
            [s * 1.868, 0.934, 0],
            [1.173, 1.173, 0.08],
            colour=blue,
            material=14,
        )
        a.object("bucket", "水桶", [0.507 * s, -0.441, 0], [0.362, 0.364, 0.636])
        a.object("rope", "引き上げ綱", [0.911 * s, -0.893, 0], yaw=11)
        a.object("urn", "汲み置き", [-0.723 * s, 0.362, 0], [0.405, 0.385, 0.665])
        worker(2.522 * s, 3.185, "stand", "順を待つ人")
    if n == 6:
        a.actor(0, 0, -s * (83 + 8 * k), "call", "値を張る人", lead=True, cast=True)
        worker(
            2.036 * s,
            0.35 if k % 2 else -0.111,
            "anger" if k in (0, 3) else "call",
            "買い手",
            colour=blue,
        )
        table(a, s * 1.01, 0, 0.749, 1.346, 0.691, "市の台")
        a.object("basket", "売り籠", [1.023 * s, -0.259, 0.691], [0.553, 0.46, 0.284])
        a.object("bowl", "秤の側の鉢", [1.031 * s, 0.323, 0.691])
        for i in range(4):
            worker(
                s * ([-2.193, -1.096, 3.343, 4.814][i]),
                2.604 + 0.621 * (i % 2),
                "walk" if i % 2 else "stand",
                "市の通行人",
            )
        for j in range(3):
            a.object(
                "sack", "荷", [-s * (0.642 + j * 0.461), 0.767, 0], yaw=-11 + j * 9
            )
    if n == 7:
        a.actor(0, 0, -s * (67 + 19 * k), "mend", "針を止めた人", lead=True, choice=1)
        a.box("裁ち台", 0.777 * s, -0.144, 0, 0.339, 0.347, 0.219, timber, 2)
        a.object(
            "fabric",
            "縫いかけの布",
            [0.766 * s, -0.149, 0.219],
            [0.421, 0.382, 0.062],
            yaw=-18 * s,
        )
        a.object("basket", "針仕事の籠", [-0.586 * s, 0.052, 0], [0.308, 0.306, 0.229])
        a.object(
            "tube",
            "糸巻",
            [0.591 * s, -0.451, 0],
            [0.059, 0.059, 0.093],
            colour=clay,
            material=2,
        )
        a.actor(1.17 * s, 5.691, -58 * s, "walk", "庭の子", height=1.271, colour=clay)
        a.actor(2.223 * s, 6.097, 86 * s, "walk", "呼ぶ子", height=1.319, colour=blue)
    if n == 8:
        a.actor(
            0,
            0,
            -s * (29 + 6 * k),
            "call",
            "戻る群れを数える人",
            lead=True,
            colour=[0.596, 0.324, 0.158],
            cast=True,
        )
        for j in range(16):
            if s == 1 and j == 0:
                continue
            size = a.rng.uniform(0.812, 1.086)
            a.object(
                "sheep",
                "遠くの羊",
                [
                    s * ((j % 6) * 1.512 - 1.037) + a.rng.uniform(-0.074, 0.074),
                    6.13 + 1.498 * (j // 6) + a.rng.uniform(-0.228, 0.225),
                    0,
                ],
                np.array([1.041, 0.43, 0.804]) * size,
                a.rng.uniform(-46, 47) + 90 * (1 + s),
                cast=True,
            )
    if n == 9:
        a.actor(
            0,
            0,
            -s * (78 + 4 * k),
            "work",
            "木目を読む職人",
            lead=True,
            height=1.607,
            choice=0,
        )
        table(a, s * 1.193, 0.021, 1.409, 0.674, 0.803, "作業台")
        a.box(
            "削る板",
            1.316 * s,
            0,
            0.803,
            1.54,
            0.334,
            0.121,
            [0.588, 0.329, 0.151],
            2,
            True,
        )
        a.object(
            "chips", "作業台の木くず", [1.161 * s, -0.654, 0], [1.34, 0.593, 0.041]
        )
        a.object("log", "荒木", [-1.012 * s, 0.588, 0], yaw=80)
        a.object("seat", "腰掛け", [-0.738 * s, -0.561, 0])
        a.object("log", "用材", [1.191 * s, 1.634, 0])
    if n == 10:
        a.actor(
            0,
            0,
            s * (127 + 10 * k),
            "walk",
            "久しぶりに戸を出た人",
            lead=True,
            choice=2,
            cast=True,
        )
        worker(s * 1.037, 1.744, "stand", "戸の内から見送る人", colour=blue)
        a.object("urn", "戸口にある水", [-0.877 * s, -0.194, 0])
    if n == 11:
        a.actor(
            0, 0, -s * (72 + 10 * k), "glean", "落ち穂を拾う人", lead=True, choice=0
        )
        a.object(
            "ear", "地面の穂", [0.894 * s, -0.203, 0], [0.771, 0.346, 0.038], yaw=13
        )
        a.object(
            "basket", "摘んだ穂を入れる籠", [-0.643 * s, 0.17, 0], [0.43, 0.422, 0.311]
        )
        for j in range(3):
            a.actor(
                s * (1.523 + j * 1.507),
                2.155 + j * 0.81,
                -s * (81 - 25 * j),
                "glean" if j != 1 else "stand",
                "先をゆく人",
            )
    if n == 12:
        h = 0.776
        table(a, 0.234 * s, 0.072, 1.413, 0.648, h, "灯を置く卓")
        lamp = a.object("lamp", "油の灯", [0, 0, h], yaw=31 * k - 94, cast=True)
        v, f = local(lamp)
        wick = base("lamp")[0][:, 0] > 0.049
        tip = v[wick, :3]
        q = tip[np.argmax(tip[:, 2])]
        a.hero = a.object("blaze", "安息日にともす灯", q, [0.019, 0.018, 0.07])
        a.l.update(mode="lamp + moon", origin=vector(q + [0, 0, 0.031]), power=0.655)
        a.object("bread", "夕べのパン", [0.448 * s, -0.014, h], [0.248, 0.241, 0.064])
        a.object("cup", "杯", [0.283 * s, 0.217, h])
        a.actor(
            0.794 * s,
            1.734,
            138 * s,
            "work",
            "静かに立つ人",
            colour=[0.134, 0.093, 0.062],
        )


def setting(a):
    n, k, s = a.index, a.k, a.s
    a.base(c=ash if n in inside else earth, material=1 if n in inside else 0)
    if n in fields or n == 3:
        a.object(
            "slope",
            "対岸の丘",
            [0, 30.1 if (n, k) == (4, 4) else 26.5, 0],
            [38, 19, 3.09],
            yaw=180,
            colour=[0.266, 0.232, 0.118],
            material=0,
        )
        if n != 3:
            for j in [-1, 1]:
                a.object(
                    "olive",
                    "境の木",
                    [9.606 * j, 4.192 if n != 8 else 2.78, 0],
                    yaw=33 * k + j * 51,
                    cast=True,
                )
            if n != 8:
                for j in [-1, 1]:
                    a.object("field", "畑の刈株", [2.797 * j, 6.204, 0], cast=True)
        else:
            a.box("波打ち際", 0, 8.7, 0, 31, 4.774, 0.037, blue, 14)
            a.box("水面", 0, 12.6, 0, 31, 3.019, 0.037, blue, 14)
            a.object(
                "skiff", "もう一艘の舟", [4.29 * s, 4.494, 0], yaw=72 * s, cast=True
            )
    elif n in inside or n == 10:
        y = 3.766 if n != 10 else 0.829
        q = (1.543 if n == 7 else 0.279 if n == 10 else 1.335) * s
        gap = 1.107 if n in (7, 10) else 0.782
        for lo, hi in [(-14, q - gap), (q + gap, 14)]:
            a.box("壁", (lo + hi) / 2, y, 0, hi - lo, 0.426, 4.11, stone, 1, True)
            a.box(
                "壁の足元",
                (lo + hi) / 2,
                y - 0.337,
                0,
                hi - lo - 0.002,
                0.235,
                0.299,
                ash,
            )
        b = 2.607
        if n not in (7, 10):
            a.box("腰壁", q, y, 0, 2 * gap - 0.003, 0.426, 1.179, stone, 1, True)
            a.box("窓の縦木", q, y, 1.179, 0.057, 0.204, b - 1.179, timber, 2, True)
        a.box("梁", q, y, b, 2 * gap - 0.003, 0.424, 4.11 - b, timber, 2, True)
        if n == 7:
            a.object("olive", "庭木", [4.547 * s, 7.331, 0], yaw=73, cast=True)
            a.box("土塀", 0, 13.034, 0, 24, 0.313, 1.762, ash)
        elif n == 10:
            a.box("奥の壁", 0, 5.29, 0, 21, 0.373, 4.1, ash)
        else:
            a.object("urn", "壁際の壺", [-1.314 * s, 2.862, 0])
            a.object("sack", "袋", [1.533 * s, 3.001, 0])
    else:
        for j in [-1, 1]:
            a.box("人家", j * 5.739, 7.6, 0, 8.213, 1.04, 3.716, stone, 1, True)
            a.box("木の扉", j * 3.827, 7.029, 0, 1.47, 0.101, 2.326, timber, 2)
        a.object("olive", "日陰の木", [-5.884 * s, 3.428, 0], yaw=96, cast=True)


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
                and k == 2
                and y > c["eye"][1] + 1.3
                and n in (3, 6, 8, 11)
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
            elif kind == 0 or n in (6, 10):
                a.post(x, y, 5.417, w, c=ash)
            elif kind == 1 and n in (3, 6, 9, 2) and k < 3:
                a.object(
                    "urn", "手前の水がめ", [x, y, 0], [0.469, 0.469, 1.147], cast=True
                )
            elif n in (8, 4, 11, 3):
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
    if a.l["night"] or a.index in (3, 8, 11, 4, 7):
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
    play(a)
    setting(a)
    foreground(a)
    lightcut(a)
    return a.finish((n * 17 + 43 * k) % 83 - 41)
