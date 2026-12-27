"""Five distinct views of each physical arrangement, in metres and degrees."""

import numpy as np
from model import matrix, shape, people, geometry
from src.geometry import spin, unit

A = np.array
brief = [
    (
        "朝凪の舟",
        "小舟",
        "空と湖の間に、漕ぎ出す前の短い静けさ。",
        "舷の細い照り返しが左から右へ移り、舟が数センチ上下する。",
    ),
    (
        "波の谷",
        "波間の帆船",
        "波に隠れかけた船の重さを感じる。",
        "手前の波が船腹を隠し、一拍遅れて帆が風をはらむ。",
    ),
    (
        "舷の上の暗雲",
        "雲を切る帆柱",
        "頭上の逃げ場のなさを見せる。",
        "帆が一度鳴るように張り、裂け目の光が索を横切る。",
    ),
    (
        "戻った船",
        "沖の船を待つ人",
        "船を見分けた瞬間の安堵。",
        "沖の帆が少し大きくなり、岸の人が片方の肩を下げる。",
    ),
    (
        "川の二人",
        "浅瀬で向き合う二人",
        "急流の音の中の静かな会話。",
        "上流側の人がかすかにうなずき、流れが膝の周りで分かれる。",
    ),
    (
        "橋の下",
        "川を渡る石橋",
        "重い橋と下を抜ける水の速さを比べる。",
        "橋上の旅人が一歩進み、橋脚の陰から波紋が出る。",
    ),
    (
        "出帆の支度",
        "荷物の間を行き交う人々",
        "岸に残る時間の短さ。",
        "積み手が振り向き、待つ二人が間隔を詰める。",
    ),
    (
        "岩礁",
        "岩に向かう船首",
        "船の向きと岩との隙間で切迫感を出す。",
        "波が船首を半歩押し、岩との間を白い泡が横切る。",
    ),
    (
        "水の道",
        "光の筋",
        "人のいない広さの中に、渡れるような方向を作る。",
        "小さな波が進み、光の筋の端が手前まで伸びて戻る。",
    ),
    (
        "引き網",
        "網を持つ人たち",
        "一つの重さを皆で引き受ける。",
        "左右の手が網の端を少し引き上げ、中央の水が落ちる。",
    ),
    (
        "井戸端",
        "井戸を挟む二人",
        "距離が少し縮まる直前の間。",
        "水がめの方へ一人が目を落とし、ヤシの影が縁石を動く。",
    ),
    (
        "対岸の影",
        "遠い岸の一人",
        "見覚えはあるがまだ声が届かない距離。",
        "対岸の人が半身になり、手前の葦が一度揺れる。",
    ),
]
# Target point, horizontal frame span at subject, azimuth offsets.
designs = [
    ((0, 0, 0.64), [14, 19, 24, 16, 28], [-18, 17, 56, -58, 38]),
    ((0, 0, 5.3), [43, 37, 60, 49, 32], [-7, 36, -46, 11, -29]),
    ((0, 0, 6), [16, 15, 22, 13, 17], [0, 0, 0, 0, 0]),
    ((0, 0, 1.4), [8, 11, 15, 10, 17], [-34, 16, 36, -8, 5]),
    ((0, 0, 1.02), [6, 8, 5.2, 11, 7.3], [-20, 34, -46, 4, 74]),
    ((0, 0, -1.18), [30, 40, 51, 33, 49], [-17, 30, -24, 14, 32]),
    ((0, 0, 1.13), [12, 18, 25, 17, 28], [-31, 35, -56, 18, -10]),
    ((2.7, 0, 4.5), [35, 43, 39, 51, 42], [24, 56, -37, -58, 12]),
    ((0, 0, 0.1), [24, 45, 32, 54, 40], [-31, 27, 68, -55, 4]),
    ((0, 0, 0.89), [6.4, 9.6, 6.9, 12, 8.7], [-8, 31, -47, 19, -20]),
    ((0, 0, 1.02), [8.7, 9.2, 7.3, 10.5, 8.75], [-7, 29, -37, 65, -24]),
    ((0, 0, 0.97), [16, 11, 19, 9, 18], [-39, 17, -20, 30, 2]),
]
depth = ["手前", "中景", "奥"]
paint = dict(
    stone=[0.39, 0.294, 0.195],
    sand=[0.51, 0.364, 0.21],
    wood=[0.14, 0.067, 0.022],
    earth=[0.19, 0.155, 0.088],
    cream=[0.69, 0.54, 0.34],
    green=[0.092, 0.15, 0.128],
    coal=[0.054, 0.045, 0.036],
    red=[0.38, 0.071, 0.028],
)
words = dict(
    wool="毛織りの外衣の人",
    linen="仕事着の人",
    brother="黒い修道服の人",
    water="水面",
    lake="湖面",
    sea="海面",
    river="川面",
    storm="高波",
    small="小舟",
    sail="角帆の商船",
    well="井戸",
    jar="水がめ",
    bundle="巻いた網",
    net="引き網",
    rock="岩",
    date="ヤシ",
    reeds="葦",
    bridge="石橋",
    pole="丸太",
    box="石積み",
)


def xyz(p):
    return np.asarray(p).round(6).tolist()


def height_of(part, x, y):
    v, f = geometry(part)
    a = v[f, :3]
    u = a[:, 1] - a[:, 0]
    w = a[:, 2] - a[:, 0]
    d = [x, y] - a[:, 0, :2]
    det = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (d[:, 0] * w[:, 1] - d[:, 1] * w[:, 0]) / det
        t = (u[:, 0] * d[:, 1] - u[:, 1] * d[:, 0]) / det
        yes = (s >= -1e-5) & (t >= -1e-5) & (s + t <= 1.00001)
    return float((a[yes, 0, 2] + s[yes] * u[yes, 2] + t[yes] * w[yes, 2]).max())


def lens(i, j):
    return [24, 35, 50, 85][(i + j * 3) % 4]


def view(i, j):
    target, spans, aa = designs[i - 1]
    p = A(target, dtype=float)
    yaw = aa[j]
    w = spans[j]
    f = lens(i, j)
    level = [0.49, 1.03, 1.64, 5.24, 17.2][j]
    sea = {4: -0.82, 5: 0.46, 6: -4.26, 7: -1.1, 10: 0.16, 11: -1.42, 12: -0.54}.get(i, 0)
    if i in [1, 2, 6, 8, 9]:
        level += sea
    if i == 2:
        level = [2, 4.3, 7.6, 12, 26][j]
    if i == 8:
        level = [21, 25, 34, 43, 58][j]
        f = [24, 35, 50, 35, 24][j]
    if i in (5, 10):
        level += sea
    if i in (5, 10, 11):
        level = min(level, 7.1)
    if i in (4, 7):
        level = min(level + 0.16, 10.3)
    if i == 12:
        level = [0.62, 1.1, 1.65, 3.8, 7.4][j]
        f = [50, 85, 35, 85, 50][j]
    u, b, _ = spin(yaw)
    R = max(2, w * f / 36)
    fx = [0.352, 0.651, 0.404, 0.59, 0.425][j]
    fy = [0.598, 0.61, 0.52, 0.497, 0.529][j]
    if i in (5, 10, 11):
        fx = [0.45, 0.622, 0.43, 0.582, 0.48][j]
    if i == 1 and j == 0:
        fx = 0.403
        fy = 0.605
    if i == 4:
        fy = [0.63, 0.651, 0.627, 0.705, 0.731][j]
        fx = [0.278, 0.78, 0.349, 0.624, 0.42][j]
    if i == 6 and j == 1:
        fx = 0.55
        fy = 0.523
    if i == 8 and j == 2:
        fy = 0.621
    if i == 8:
        fx = [0.52, 0.616, 0.485, 0.505, 0.434][j]
    if i == 11 and j == 0:
        fx = 0.451
        fy = 0.436
    if i == 11 and j == 2:
        fx = 0.395
    if i == 9:
        fx = [0.305, 0.695, 0.442, 0.628, 0.467][j]
        fy = 0.565
    beta = np.arctan2(p[2] - level, R) - np.arctan((0.5 - fy) * 20.25 / f)
    d = b * np.cos(beta) + [0, 0, np.sin(beta)]
    o = p - b * R
    o[2] = level
    o = o - u * ((fx - 0.5) * 36 / f * np.dot(p - o, d))
    if i == 3:
        o = A(
            [
                [-5.5, -0.81, 1.32],
                [4.29, 0.67, 1.83],
                [-2.52, 1.53, 2.47],
                [6.1, -0.78, 1.25],
                [-4.45, -1.12, 2.12],
            ][j]
        )
        p = A(
            [
                [0.1, 1.73, 6.2],
                [-1.21, -2.92, 4.43],
                [2.33, 4.28, 5.21],
                [1.33, 2.13, 3.86],
                [-2.94, -6.27, 5.8],
            ][j]
        )
        f = [24, 35, 24, 50, 35][j]
        level = o[2]
        d = unit(p - o)
        R = np.linalg.norm(p - o)
        b = unit(d * [1, 1, 0])
        u = np.cross(b, [0, 0, 1])
        yaw = np.degrees(np.arctan2(u[1], u[0]))
    return (
        dict(
            eye_m=xyz(o),
            look_m=xyz(o + d * R),
            axis=xyz(d),
            lens_mm=f,
            eye_height_m=round(float(level), 5),
            aspect=[16, 9],
            sensor_width_mm=36,
            move="固定",
        ),
        sea,
        b,
        u,
        yaw,
    )


def illuminant(i, j, c, b, u):
    k = (i - 1 + (i - 1) // 4 + 2 * j) % 5
    alt = [10, 34, 67, 6, 21][k]
    turn = [-64, 78, -142, 13, -26][k]
    if i == 1:
        alt = [6, 15, 12, 4, 11][j]
    if i == 9:
        alt = [4, 6, 9, 7, 12][j]
        turn = [-9, 11, -4, 3, -6][j]
    if i in (2, 3):
        alt = [18, 11, 23, 31, 13][j]
    a, r = np.radians([alt, turn])
    v = (b * np.cos(r) + u * np.sin(r)) * np.cos(a) + [0, 0, np.sin(a)]
    if i == 9:
        g = unit(-A(c["eye_m"]) * [1, 1, 0])
        v = g * np.cos(a) + [0, 0, np.sin(a)]
        turn = round(np.degrees(np.arctan2(v @ u, v @ b)), 3)
    low = alt <= 15
    sun = [1, 0.57, 0.28] if low else [1, 0.84, 0.615]
    fill = [0.161, 0.199, 0.265] if low else [0.225, 0.258, 0.296]
    h = [1.42, 0.85, 0.464] if low else [0.78, 0.795, 0.73]
    z = [0.079, 0.195, 0.284]
    cloud = 0.115
    key = 2.51 if not low else 2.8
    if i in (2, 3, 8):
        fill = [0.19, 0.25, 0.3]
        h = [0.69, 0.70, 0.6]
        z = [0.024, 0.045, 0.07]
        cloud = 0.365
        key = 1.79
    if i == 1:
        fill = [0.2, 0.234, 0.3]
        h = [1.43, 1.06, 0.64]
        z = [0.112, 0.282, 0.37]
    if i == 9:
        fill = [0.074, 0.103, 0.17]
        h = [0.47, 0.204, 0.084]
        z = [0.021, 0.05, 0.13]
        cloud = 0.19
        key = 1.59
    return dict(
        toward_sun=xyz(v),
        sun_altitude_deg=alt,
        side_deg=turn,
        key_rgb=sun,
        key=key,
        fill_rgb=fill,
        key_to_fill=round(key / np.mean(fill), 3),
        horizon_rgb=h,
        zenith_rgb=z,
        cloud=cloud,
        haze_per_m=0.0016 if i in (2, 3, 6, 7, 8, 9) else 0.0039,
        water_roughness={2: 0.83, 3: 0.74, 8: (0.34 if j == 2 else 0.58), 1: 0.084, 9: 0.146}.get(
            i, 0.176
        ),
    )


def layout(i, j):
    name, hero, aim, action = brief[i - 1]
    c, sea, b, u, yaw = view(i, j)
    illum = illuminant(i, j, c, b, u)
    o = A(c["eye_m"])
    d = A(c["axis"])
    f = c["lens_mm"]
    objs = []

    def put(
        k,
        pos,
        rot=0,
        size=1,
        layer=1,
        role="",
        focus=False,
        tint=(1, 1, 1),
        mat=None,
        tag=None,
        lean=0,
        base=None,
    ):
        dims = xyz(size) if k in ("box", "pole") else []
        scale = A([1.0, 1.0, 1.0]) * (1 if dims else size)
        v, _ = shape(k, tuple(dims))
        if isinstance(tint, str):
            tint = paint[tint]
        m = (
            mat
            if mat is not None
            else (
                1
                if k in ["river", "lake", "sea", "storm"]
                else 6
                if k in ["date", "reeds"]
                else 3
                if k in ["rock", "well", "box", "bridge"]
                else 4
                if k in ["pole", "sail", "small"]
                else 0
            )
        )
        key = "Body" if k in people else ("Water" if m == 1 else "Plant" if m == 6 else tag or k)
        obj = dict(
            id=key + str(len(objs)),
            asset=k,
            words=[words[k], k],
            role=role or words[k],
            layer=depth[layer],
            is_subject=focus,
            at_m=xyz(pos),
            yaw_deg=round(float(rot), 5),
            scale=xyz(scale),
            size_m=xyz(np.ptp(v[:, :3], axis=0) * scale),
            material=m,
            tint_linear=xyz(tint),
        )
        if dims:
            obj["dimensions"] = dims
        if lean:
            obj["pitch_deg"] = float(lean)
        if base:
            obj["on"] = base["id"]
        if k in people:
            obj["pose"] = "立位"
            obj["height_m"] = round(float(scale[2] * (1.70 if k != "brother" else 1.70)), 4)
        objs.append(obj)
        return obj

    def box(x, y, top, D, H, tint="sand", rot=0, layer=1, role="岸"):
        return put("box", [x, y, top - H], rot, [*D, H], layer, role, tint=tint)

    def bank(x, y, top, D, rot=0, layer=1, tint="sand"):
        return box(x, y, top, D, abs(top - sea) + 2.1, tint, rot, layer)

    def actor(x, y, z, yaw, base, key="linen", layer=1, focus=False, size=1, tint=(1, 1, 1), lean=0):
        return put(key, [x, y, z + 0.0009], yaw, size, layer, "人物", focus, tint, base=base, lean=lean)

    def ship(key, x, y, ang, focus=True, layer=1, lean=0, driver=True):
        q = put(key, [x, y, sea], ang, 1, layer, "帰る舟" if i == 4 else words[key], focus, lean=lean)
        if driver:
            a = A([1.5936, 0, 0.086]) if key == "small" else A([-3.813, 0, 0.82])
            pos = a @ matrix(q) + q["at_m"]
            actor(*pos, ang, q, layer=layer, focus=focus, lean=lean, tint=[1, 0.73, 0.47])
        return q

    def rock(x, y, size, layer, rot=0, z=None, focus=False):
        return put(
            "rock",
            [x, y, sea - 0.16 * size if z is None else z],
            rot,
            [size * 8.1, size * 6.8, size * 6.1],
            layer,
            "水際の岩",
            focus,
            [2.3, 2, 1.7],
        )

    def ridge(dist, high=1):
        for a in range(9):
            v = dist * (b + u * (a - 4) * 0.256)
            w = dist * (0.428 + 0.32 * np.sin(a * 4.675) ** 2)
            put(
                "rock",
                [v[0], v[1], sea - dist * 0.081],
                a * 46,
                [7.45 * w, 4.85 * w, high * (0.968 + 0.34 * np.cos(4.2 * a)) * dist],
                2,
                "対岸の丘",
                False,
                [1.6, 1.85, 1.95],
                lean=6 * np.sin(1.89 * a),
            )

    water = put(
        "storm" if i in (2, 3) else "river" if i in (5, 6, 12) else "lake" if i in (1, 10) else "sea",
        [0, 0, sea],
        yaw if i != 3 else 0,
        1,
        1,
        "波の谷" if i == 2 else "水面",
        i == 9,
        [0.005, 0.053, 0.069] if i != 9 else [0.003, 0.014, 0.025],
    )
    if i not in (2, 3, 9):
        ridge(111, 0.91 if i not in (5, 10) else 0.65)
    if i == 1:
        ship("small", 0, 0, [5, 35, 27, -27, 39][j])
    elif i in (2, 8):
        ship(
            "sail",
            0,
            0,
            [-16, 13, 34, -12, -20][j] if i == 2 else -5,
            lean=[10, -8, 13, -10, 6][j] if i == 2 else -4,
        )
        if i == 8:
            for k in range(5):
                rock(14.65 + 1.47 * k, 1.56 * k - 1.91, 4.4 + k % 2, 1, k * 70, focus=True)
            rock(12, -5.7, 2, 1, 30)
        else:
            rock(*(b * 54 + u * 18)[:2], 8, 2)
    elif i == 3:
        ship("sail", 0, 0, 0)
        # The near bulwark and ropes belong to the camera boat.
        ship("small", -15, 17, 7, False, 2, driver=False)
    elif i == 4:
        edge = bank(0, -14.1, 0, [68, 30], layer=1)
        actor(0, 0, 0, 83, edge, "wool", 1, True)
        ship(
            "sail",
            *(b * ([36, 66, 33, 23, 17][j]) + u * ([5, -11, 6, -8, 6][j]))[:2],
            -37 + j * 11,
            True,
            2,
        )
        put("pole", [2.08, 1.54, -1.45], 0, [0.41, 0.41, 2.34], 1, "係留柱", tint="wood")
        put("jar", [-1.24, 0.31, 0.0008], 0, 1, 0, base=edge)
    elif i == 5:
        bed = bank(0, 0, 0, [52, 40], tint="earth")
        actor(-0.87, 0.05, 0, 13, bed, "linen", 1, True, tint=[1, 0.68, 0.48])
        actor(0.87, -0.1, 0, 158, bed, "wool", 1, True)
        bank(0, 19.4, 1.07, [80, 13], layer=2)
        for k in (0, 1, 2):
            put("date", [7 * k - 9, 14.2, 0.98], 41 * k, 0.69 + 0.13 * k, 2)
        for k in range(5):
            rock(-3 + k * 1.49, 4.52 + k * 0.5, 0.57 + 0.24 * (k % 2), 2, 31 * k)
    elif i == 6:
        bridge = put("bridge", [0, 0, 0], 0, 1, 1, "橋の上とアーチ", True)
        actor(1.8, -1.49, height_of(bridge, 1.8, -1.49), 0, bridge, "brother")
        for side in [-1, 1]:
            bank(side * 29.9, 6.35, -0.21, [30, 28.4], layer=2)
            for k in range(3):
                box(
                    side * (18 + 2 * k),
                    6.3 + k * 4.53,
                    5 + k % 2,
                    [5.3, 4.6],
                    5.3 + k % 2,
                    "stone",
                    k * 8,
                    2,
                    "門外の壁",
                )
    elif i == 7:
        wharf = bank(0, -16.65, 0, [68, 40])
        for k, x in enumerate([-6.7, -5.25, -4.3, -2.4, -1.6, -0.1, 0.9, 2.74, 3.68, 5.95, 6.9]):
            y = [0.3, 1.7, 2.3, 0.16, -0.4, 1.67, 0.22, 1.34, 1.9, -0.72, 0.58][k]
            actor(
                x,
                y,
                0,
                [72, 34, 114, 56, -26, 112, 154, 200, 33, 140, 47][k],
                wharf,
                "linen" if k % 3 else "wool",
                1,
                k in (3, 4, 5, 6, 7),
                0.94 + 0.03 * (k % 5),
                [1, 0.6 if k % 2 == 0 else 1, 0.35 if k % 3 else 1],
            )
        for x in (-5.8, -2.7, 0.18, 2.98, 6.54):
            for k in range(2 + int(x < 0)):
                put(
                    "jar",
                    [x + k * 0.419, -1.61 + 0.52 * np.sin(x) - 0.142 * k, 0.0008],
                    k * 46,
                    1.03 + 0.14 * np.sin(3 * x + k),
                    1,
                    base=wharf,
                )
        for x in [-8, 8]:
            put("pole", [x, 1.64, -0.35], 0, [0.42, 0.42, 1.53], 1, "係留柱", tint="wood")
        ship("sail", -5, 14, -7, False, 2, driver=False)
        ship("small", 9, 6, 9, False, 2, driver=False)
    elif i == 9:
        ship("small", *(u * [7.4, -9.2, -6.9, 10, 6][j] + b * 11)[:2], yaw - 23, False, 2)
        for k in (-1, 1):
            rock(*(b * 61 + u * k * 36)[:2], 10 if k == 1 else 13, 2, 30 * k)
    elif i == 10:
        bed = bank(0, 0, 0, [35, 27], tint="earth")
        for side in [-1, 1]:
            actor(
                side * 1.382,
                0,
                0,
                -90,
                bed,
                "linen",
                1,
                True,
                tint=[0.78, 0.42, 0.27] if side == 1 else [1, 0.95, 0.75],
            )
        put("net", [0, 0, 0], 0, 1, 1, "二人で持つ網", True, [0.58, 0.39, 0.175])
        ship("small", 1.54, 5.13, 5, False, 2, driver=False)
        bank(0, 13, 0.42, [45, 10], layer=2)
    elif i == 11:
        floor = bank(0, 0, 0, [60, 56], tint="sand")
        put("well", [0, 0, 0], 0, 1, 1, "井戸の口", True)
        for s in (-1, 1):
            actor(
                (2.09 if s > 0 else 1.83) * s,
                -0.12 * s,
                0,
                177 if s > 0 else -8,
                floor,
                "wool" if s > 0 else "linen",
                1,
                True,
                0.95 if s == 1 else 1.03,
            )
        put("jar", [-1.61, -0.67, 0.0008], 67, 1, 1, base=floor)
        for h, x in enumerate([-6.9, 8.92, 13.6, -11.86]):
            put("date", [x, 4 + 0.57 * h, 0], h * 66, 0.81 + 0.087 * h, 2)
        for k in range(4):
            box(
                -7.26 + k * 5.5,
                16 + 0.46 * k,
                3 + k % 2,
                [5.02, 5.12],
                3.23 + k % 2,
                "stone",
                k * 6,
                2,
                "土壁",
            )
    elif i == 12:
        far = bank(0, 8, 0, [62, 18], layer=2)
        actor(0, 0, 0, -90 + yaw, far, "wool", 2, True, tint=[0.42, 0.5, 0.55])
        for k in range(4):
            put(
                "date",
                [[-11.9, -7.5, 5.44, 11.2][k], 4.97 + 2.7 * (k % 2), 0],
                k * 41,
                0.62 + 0.073 * k,
                2,
            )
        for k in range(4):
            rock(-4.1 + 2.65 * k, -1.2, 0.52 + (k % 3) * 0.12, 1, k * 22)
    # Near framing object. Align it to a frame edge in camera coordinates.
    if i != 3:
        side = [-1, 1, 1, -1, -1][j]
        h = max(0.64, o[2] - sea)
        dist = max(0.55, (d @ (-o)) * 0.43)
        if i == 6:
            dist = min(dist, (d @ (-o)) * 0.37)
        if i == 8:
            dist = float((-o) @ b) * 0.62
        if i in (4, 7, 11):
            dist = float((-o) @ b) * 0.45
        dist = max(0.47, dist)
        horizontal = dist * float(d @ b)
        if j == 4:
            horizontal = float((-o) @ b) * 0.52
        spot = o + b * horizontal
        sz = max(0.63, dist * 36 / f * 0.215)
        if i in (4, 7, 11):
            if i == 4 and j == 3:
                spot -= u * 1.47
            if i == 11 and j in [3, 4]:
                spot -= u * (1.08 if j == 3 else 1.88)
            spot += side * u * max(0.5, dist * 36 / f * 0.48)
            if j in (0, 2):
                put(
                    "pole",
                    [*spot[:2], -0.28],
                    0,
                    [max(0.16, sz * 0.48)] * 2 + [h * 0.68 + 0.6],
                    0,
                    "近い柱",
                    tint="wood",
                )
            else:
                put("date", [*spot[:2], 0], yaw, 0.73, 0, "手前のヤシ")
        else:
            spot += side * u * max(0.59, dist * 36 / f * 0.46)
            up = np.cross(u, d)
            ray = d + side * 0.434 * 36 / f * u - 0.326 * 20.25 / f * up
            zh = sea + max(0.32 * h, 0.36)
            rr = (zh - o[2]) / min(-0.02, ray[2])
            if rr > 0 and rr < 1.29 * dist:
                spot = o + ray * rr
            if i == 8:
                spot = o + (d + side * 0.45 * 36 / f * u - 0.277 * 20.25 / f * up) * (
                    (0.143 * h + sea - o[2]) / min(-0.13, (d - 0.277 * 20.25 / f * up)[2])
                )
                sz = 3.5
            if i in (1, 9) and j == 0:
                spot = o + (d + side * 0.464 * 36 / f * u - 0.213 * 20.25 / f * up) * 1.88
                sz = 0.527
            if i in (5, 10) and j == 0:
                spot -= u * (0.076 if i == 5 else 0.22)
            if (i in (5, 10, 12) and j >= 3) or (i == 2 and j == 4):
                ray = d + side * 0.423 * 36 / f * u - 0.335 * 20.25 / f * up
                zh = sea + (0.9 if i != 2 else 2.23)
                spot = o + ray * ((zh - o[2]) / ray[2])
            if i in (5, 10, 12) and j != 4:
                for a in range(3):
                    pos = spot + side * u * 0.134 * a
                    put(
                        "reeds",
                        [*pos[:2], 0 if i in (5, 10) else sea],
                        yaw + a * 44,
                        1.1 + 0.23 * a,
                        0,
                        "前景の葦",
                    )
            elif i in (5, 10, 12):
                rock(*spot[:2], min(1.33, max(sz, 0.22 * h)), 0, j * 42)
            else:
                rock(
                    *spot[:2],
                    max(2.5, 0.15 * h)
                    if i == 8
                    else (
                        2.8
                        if (i, j) == (2, 4)
                        else min(max(sz, 0.38 * h), 0.233 * (d @ (spot - o)) * 36 / f)
                    ),
                    0,
                    j * 42,
                )
    else:
        # The camera peers through the rigging. A secured coil sits on the deck.
        put("bundle", [-2.3, 0.67, 0.821], 35, 1, 0, "甲板の網", base=objs[1])
        # A belaying post rises from the deck near the eye.
        pos = o + b * 0.914 + u * ((0.241 if j == 1 else 0.39) * 36 / f * (1 if j % 2 else -1))
        post = put(
            "pole",
            [*pos[:2], 0.815],
            yaw,
            [0.089, 0.089, float(o[2] - 0.45 if j != 4 else o[2] - 0.37)],
            0,
            "舷の係索柱",
            tint="wood",
        )
    datum = 0.82 if i == 3 else sea if i in [2, 6, 8, 9] else 0
    h = c["eye_height_m"] - datum
    c.update(
        datum_m=datum,
        height_over_datum_m=round(h, 5),
        height_class=["膝", "腰", "目", "上階", "鳥瞰"][np.digitize(h, [0.8, 1.45, 2.25, 8])],
    )
    illum["direction_sector_deg"] = 45 * round(illum["side_deg"] / 45)
    if (i, j) in ((1, 4), (8, 3), (8, 4)):
        water["layer"] = "奥"
        water["role"] = "船の先の広い水面"
    return dict(
        backdrop=dict(layer="奥", words=["曇天" if i in (2, 3) else "空", "sky"], light_source="light"),
        code=f"{i:02}{'ABCDE'[j]}",
        name=name,
        subject=hero,
        aim=aim,
        camera=c,
        light=illum,
        water_m=sea,
        objects=objs,
        casters=[p["id"] for p in objs if p["material"] != 1],
        motion_5s=action,
    )
