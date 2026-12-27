"""Fixed-camera atmospheric and seasonal studies. Metres, +Z up."""

import numpy as np
from model import matrix, shape, people
from src.geometry import spin, unit

A = np.array
brief = [
    (
        "雨の手前",
        "畑の縁に立つ人",
        "明るい空と黒い畝の間に、雨を待つ時間を置く。",
        "雲の影が手前の畝まで来て、人が空を見上げる。",
    ),
    (
        "雪の入口",
        "雪に埋もれる小さな門",
        "かすかな道の先に帰る場所を感じさせる。",
        "斜めに落ちる雪が少しの間だけ門の向こうに流れる。",
    ),
    (
        "風のかたち",
        "風を受けた布",
        "ほかのものが静かだからこそ分かる風の強さ。",
        "人は立ち止まったまま、布の端と草だけが同じ側に倒れる。",
    ),
    (
        "霧の切れ目",
        "霧から現れる人",
        "姿を見分けられるぎりぎりの距離。",
        "人が二歩出てくると、霧の下から先に足元が見え始める。",
    ),
    (
        "薄日",
        "食の縁の光",
        "昼間に急に光が失われたときの静けさ。",
        "光の細い弧が縮み、丘の稜線から暖色が引く。",
    ),
    (
        "夏の昼",
        "人のいない日向の通り",
        "昼の強い光に道まで空になった感じ。",
        "閉めた戸は動かず、軒の布の端だけが一度持ち上がる。",
    ),
    (
        "谷を渡る影",
        "明暗で分かれる谷筋",
        "遠くまで届く雲一つの大きさ。",
        "雲の境が斜面を下って道を横切り、次の丘を暗くする。",
    ),
    (
        "初めの一滴",
        "乾いた土の上の雨の跡",
        "乾きがほどける最初の瞬間。",
        "大きな雨粒が数滴落ち、濃い斑点が足元に広がる。",
    ),
    (
        "雨上がりの街",
        "濡れた石に映る町",
        "空が晴れた後も残る雨の名残。",
        "薄い虹の端が消え、雲の明るい縁が水たまりを横切る。",
    ),
    (
        "星の重み",
        "頭上に密集する星",
        "空が地上より近く感じられる夜。",
        "人が空を仰ぎ、星明かりに浮く木の枝が少し傾く。",
    ),
    (
        "収穫の斜面",
        "色づいたぶどうの列",
        "実りの重さを坂の繰り返しで見せる。",
        "低い日差しの中、葉がめくれて房がのぞく。",
    ),
    (
        "波のあと",
        "静かな水面の小舟",
        "嵐が去ったばかりの余韻を水平線で残す。",
        "薄い雲の端が開き、舟が残ったうねりでゆっくり上がる。",
    ),
]
designs = [
    ((0, 0, 0.865), [18, 24, 14, 32, 49], [-27, 22, -47, 51, -8]),
    ((0, 0, 1.17), [12, 14, 12, 20, 24], [-9, 18, -28, 37, 7]),
    ((0, 0, 2.02), [10.7, 14, 8.7, 16, 21], [-18, 35, -29, 15, 51]),
    ((0, 0, 0.91), [8, 11, 6.6, 14, 18], [43, -23, 5, -46, 26]),
    ((0, 0, 1.46), [23, 40, 15, 21, 37], [-11, 54, -72, 32, 96]),
    ((0, 0, 1.32), [9, 14, 7, 17, 19], [-7, 4, 1, -6, 4]),
    ((0, 0, 1.2), [58, 80, 64, 95, 131], [-7, 11, -32, 19, 26]),
    ((0, 0, 0.21), [2.26, 3.82, 3.39, 6.7, 5.1], [-28, 31, -14, 68, 16]),
    ((0, 0, 1.26), [12, 16, 10, 17, 25], [5, 2, 11, -5, -11]),
    ((0, 0, 1.61), [21, 31, 16, 32, 52], [8, -64, 39, -26, 85]),
    ((0, 4, 1.14), [14, 18, 15, 16, 32], [-31, 24, -8, 47, -29]),
    ((0, 0, 1.04), [23, 30, 18, 48, 52], [-25, 16, 36, -52, 4]),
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


words.update(
    hill="丘陵",
    bare="冬木",
    fir="雪を受ける針葉樹",
    dry="枯れ草",
    pine="松",
    olive="オリーブ",
    cloth="下げ布",
    vine="ぶどうの木",
    column="石柱",
)


def view(i, j):
    target, spans, aa = designs[i - 1]
    p = A(target, dtype=float)
    yaw = aa[j]
    w = spans[j]
    f = [24, 35, 50, 85][(i + j * 3) % 4]
    h = [0.49, 1.03, 1.64, 4.93, 11.6][j]
    if i == 7:
        h = [2.81, 5.29, 12.46, 28.7, 44.5][j]
    if i == 8:
        h = [0.218, 0.74, 1.2, 2.74, 4.97][j]
    if i in (5, 10):
        h = [0.24, 0.92, 1.54, 2.85, 4.65][j]
    if i in (3, 4):
        h = min(h, 6.82)
    if i in (6, 9):
        f = [24, 35, 50, 24, 35][j]
    if i == 10:
        f = [24, 35, 50, 24, 35][j]
    if i == 5:
        f = [35, 24, 85, 50, 24][j]
    u, b, _ = spin(yaw)
    R = w * f / 36
    fx = [0.321, 0.67, 0.406, 0.582, 0.461][j]
    fy = [0.62, 0.517, 0.541, 0.451, 0.427][j]
    if i in (5, 10):
        fy = [0.775, 0.669, 0.744, 0.717, 0.764][j]
    if i in (6, 9):
        fx = [0.459, 0.558, 0.498, 0.523, 0.438][j]
        fy = [0.638, 0.566, 0.59, 0.536, 0.39][j]
    if i == 11:
        fx = [0.321, 0.67, 0.406, 0.425, 0.461][j]
    if i == 7:
        fx = [0.428, 0.553, 0.36, 0.671, 0.533][j]
    if i == 8:
        fy = [0.679, 0.61, 0.532, 0.5, 0.465][j]
    if i == 12:
        fy = [0.594, 0.658, 0.513, 0.47, 0.447][j]
    if j == 2 and i in (2, 11):
        fy = 0.704 if i == 11 else 0.679
    beta = np.arctan2(p[2] - h, R) - np.arctan((0.5 - fy) * 20.25 / f)
    d = b * np.cos(beta) + [0, 0, np.sin(beta)]
    o = p - b * R
    o[2] = h
    o = o - u * ((fx - 0.5) * 36 / f * np.dot(p - o, d))
    return (
        dict(
            eye_m=xyz(o),
            look_m=xyz(o + d * R),
            axis=xyz(d),
            lens_mm=f,
            eye_height_m=h,
            aspect=[16, 9],
            sensor_width_mm=36,
            move="固定",
            datum_m=0,
            height_over_datum_m=h,
            height_class=["膝", "腰", "目", "上階", "鳥瞰"][np.digitize(h, [0.8, 1.45, 2.25, 8])],
        ),
        0,
        b,
        u,
        yaw,
    )


def illuminant(i, j, c, b, u):
    k = (i - 1 + (i - 1) // 4 + 2 * j) % 5
    alt = [12, 38, 64, 8, 21][k]
    turn = [-64, 78, -142, 13, -26][k]
    if i == 5:
        alt = [14, 17, 7.4, 8.5, 19][j]
        turn = [9, -24, 3, -5, -12][j]
    if i == 6:
        alt = [68, 75, 79, 62, 72][j]
    if i == 9:
        alt = [22, 26, 34, 38, 42][j]
        turn = [158, -157, 166, 146, -162][j]
    if i == 10:
        alt = [14, 28, 22, 35, 29][j]
    if i == 12:
        alt = [7, 12, 8, 14, 26][j]
        turn = [13, -16, 6, 16, -32][j]
    a, r = np.radians([alt, turn])
    v = (b * np.cos(r) + u * np.sin(r)) * np.cos(a) + [0, 0, np.sin(a)]
    low = alt <= 15
    sun = [1, 0.625, 0.322] if low else [1, 0.84, 0.623]
    fill = [0.15, 0.177, 0.25] if low else [0.205, 0.25, 0.31]
    horizon = [1.26, 0.759, 0.458] if low else [0.871, 0.831, 0.79]
    zenith = [0.063, 0.162, 0.297]
    cloud = 0.16
    key = 2.47
    haze = 0.0014
    if i == 1:
        haze = 0.00048
        cloud = 0.324
        fill = [0.045, 0.059, 0.081]
        key = 0.49
        horizon = [1.39, 1.23, 0.956]
        zenith = [0.089, 0.157, 0.221]
    if i == 2:
        cloud = 0.368
        horizon = [0.98, 1, 1.13]
        zenith = [0.337, 0.399, 0.535]
        key = 1.09
        haze = 0.0067
    if i == 4:
        cloud = 0.074
        horizon = [0.936, 0.846, 0.647] if low else [0.669, 0.752, 0.792]
        zenith = [0.3, 0.386, 0.435]
        key = 0.71
        haze = [0.041, 0.012, 0.033, 0.017, 0.019][j]
    if i == 5:
        cloud = 0.074
        horizon = [0.285, 0.149, 0.071]
        zenith = [0.006, 0.019, 0.04]
        key = 0.124
        fill = [0.047, 0.065, 0.085]
    if i == 6:
        cloud = 0.014
        horizon = [1.25, 1.18, 1]
        key = 2.29
        fill = [0.196, 0.234, 0.286]
        haze = 0.0047
    if i == 7:
        cloud = 0.246
        key = 2.97
        haze = 0.00043
    if i == 8:
        cloud = 0.274
        key = 1.01
    if i == 9:
        cloud = 0.238
        key = 1.97
        horizon = [1.04, 0.658, 0.332]
        zenith = [0.05, 0.129, 0.223]
    if i == 10:
        cloud = 0.027
        horizon = [0.036, 0.042, 0.076]
        zenith = [0.0009, 0.0021, 0.009]
        sun = [0.42, 0.6, 1]
        fill = [0.008, 0.009, 0.024]
        key = 0.086
        haze = 0.0013
        key = 0.275
        fill = [0.012, 0.017, 0.031]
    if i == 11:
        cloud = 0.121
        sun = [1, 0.616, 0.32]
        haze = 0.0008
    if i == 12:
        cloud = [0.46, 0.23, 0.34, 0.165, 0.34][j]
        zenith = [0.069, 0.144, 0.199]
        haze = 0.002
    return dict(
        toward_sun=xyz(v),
        sun_altitude_deg=alt,
        side_deg=turn,
        direction_sector_deg=45 * round(turn / 45),
        key_rgb=sun,
        key=key,
        fill_rgb=fill,
        key_to_fill=round(key / np.mean(fill), 3),
        horizon_rgb=horizon,
        zenith_rgb=zenith,
        cloud=cloud,
        haze_per_m=haze,
        water_roughness=0.103,
        seed=round(0.82 * i + 1.741 * j, 4),
        wind_deg=[12, -18, 24, -7, 17][j],
        rain={2: 0.097, 8: 0.084}.get(i, 0),
        wet=0.962 if i == 9 else 0,
        eclipse_radius_deg=[0.704, 1.27, 0.455, 0.625, 1.53][j] if i == 5 else 0,
        cloud_scale_m=29.7 if i == 7 else 12.9,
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
                if k in ["date", "reeds", "olive", "dry", "pine", "fir", "bare", "vine"]
                else 3
                if k in ["rock", "hill", "well", "box", "column"]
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

    def box(x, y, top, D, H, tint="sand", rot=0, layer=1, role="地面"):
        return put("box", [x, y, top - H], rot, [*D, H], layer, role, tint=tint)

    def bank(x, y, top, D, rot=0, layer=1, tint="sand"):
        return box(x, y, top, D, abs(top - sea) + 2.1, tint, rot, layer)

    def actor(x, y, z, yaw, base, key="linen", layer=1, focus=False, size=1, tint=(1, 1, 1), lean=0):
        return put(key, [x, y, z + 0.0009], yaw, size, layer, "人物", focus, tint, base=base, lean=lean)

    def block(x, y, z, w, l, h, tint="stone", layer=1, role="壁", rot=0, mat=3, focus=False):
        return put("box", [x, y, z], rot, [w, l, h], layer, role, focus, tint, mat)

    def post(x, y, z, h, w=0.128, layer=1, role="杭", focus=False, tint="wood"):
        return put("pole", [x, y, z], 0, [w, w, h], layer, role, focus, tint)

    def mound(x, y, z, w, l, h, rot=0, layer=1, tint=(2.58, 2.1, 1.72), focus=False):
        if w > 10:
            return put("hill", [x, y, z], rot, [w * 1.45, l * 1.63, h], layer, "丘", focus, tint)
        return put(
            "rock",
            [x, y, z],
            rot,
            [w / 0.15, l / 0.126, h / 0.145],
            layer,
            "岸の岩" if i == 12 else "丘",
            focus,
            tint,
        )

    def landscape(distance):
        for n in range(-4, 5):
            pt = b * distance + u * distance * 0.304 * n
            mound(
                *pt[:2],
                -distance * 0.084,
                distance * (0.48 + 0.16 * np.cos(n) ** 2),
                distance * 0.416,
                distance
                * (0.141 + 0.068 * np.sin(n * 4.65 + 0.63 * j))
                * (0.435 if i == 1 else 0.74 if i == 10 else 1.0),
                n * 62,
                2,
                [1.49, 1.93, 1.79],
            )

    if i != 12:
        floor = block(
            0,
            0,
            -0.635,
            530,
            530,
            0.635,
            {
                1: [0.108, 0.088, 0.031],
                2: [0.817, 0.88, 0.935],
                3: [0.346, 0.222, 0.077],
                4: "earth",
                5: [0.167, 0.146, 0.122],
                6: "sand",
                7: [0.296, 0.216, 0.076],
                8: [0.47, 0.22, 0.093],
                9: [0.344, 0.193, 0.08],
                10: "earth",
                11: [0.277, 0.151, 0.046],
            }[i],
            layer=1,
            role="畑" if i in (1, 11) else "地面",
            mat={1: 10, 8: 8, 9: 9}.get(i, 3),
        )
    if i not in (6, 9):
        landscape(153 if i not in (4, 7) else 270)
    if i == 1:
        actor(0.15, 0, 0, yaw + 46, floor, "linen", focus=True)
        for n in range(-7, 8):
            block(n * 1.31, 6, -0.160, 0.664, 8.1, 0.318, [0.106, 0.114, 0.036], 2, "畝", 17, 10)
        put("pine", [-4.89, 6.33, 0], 17, 0.84, 1)
        for x in [7.57, 11.3, 12.6]:
            post(x, -1.63, -0.116, 1.094)
    elif i == 2:
        for side in [-1, 1]:
            block(side * 3.8, 0, -0.19, 5.8, 0.588, 2.42, "earth", 1, "塀")
            block(side * 3.8, 0, 2.199, 5.92, 0.69, 0.164, [0.86, 0.87, 0.89], 1, "積雪")
            block(side * 1.009, 0, -0.14, 0.33, 0.78, 2.97, "wood", 1, "門柱", mat=4, focus=True)
            for n in range(2):
                put("bare", [side * (5.32 + n * 3), 5.5 + n * 2, 0], 63 * n, 1.56, 2)
        block(0, 0, 2.596, 2.65, 0.82, 0.298, "wood", 1, "門の横木", mat=4, focus=True)
        block(0, 0, 2.87, 2.74, 0.907, 0.142, "cream", 1, "笠木の雪", focus=True)
        put("fir", [-5.86 if j == 1 else -2.55, 7.71, 0], 67, 1, 2)
        actor(0.19, -1.195, 0, 73, floor, "wool", focus=False)
        for n in range(5):
            mound(
                -3.54 + n * 0.547,
                -0.57,
                -0.157,
                0.84,
                0.81,
                0.493 + n % 2 * 0.177,
                n * 31,
                tint=[9, 10, 11],
            )
    elif i == 3:
        post(-1.639, 0, -0.052, 2.975, 0.119, role="布の支柱")
        put("cloth", [-1.663, 0, 2.82], 2, 1, 1, "風の方向を示す布", True)
        actor(-2.47, 0.76, 0, 48, floor, "wool")
        for n in (-1, 1):
            put("bare", [n * 6.98, 8.71, 0], -36 * n, 0.92, 2)
        put("dry", [1.91, -0.68, 0], 31, 2.59, 1)
    elif i == 4:
        actor(0, 0, 0, -77 + yaw, floor, "wool", focus=True, tint=[0.53, 0.62, 0.72])
        for n in range(7):
            pos = b * (3.5 + n * 3.1) + u * ((1 if n % 2 else -1) * (2.23 + 2 * np.sin(n) ** 2))
            put("bare", pos, n * 46, 1.22 + 0.53 * np.cos(1.334 * n), 2)
        for s in [-1, 1]:
            for n in range(4):
                pos = b * (1.08 + n * 2.37) + u * s * 1.42
                post(*pos[:2], -0.23, 1.04, 0.139, 2)
    elif i in (5, 10):
        actor(0, 0, 0, 83 + yaw, floor, "linen", focus=True, tint=[0.76, 0.68, 0.523])
        near = unit(b + [0, 0, 0]) * 5.8 + u * (-6.21 if j % 2 == 0 else 7.64)
        put("pine" if i == 5 else "bare", near, 17 * j, 0.85 if i == 5 else 1.193, 2)
        for n in [-1, 1]:
            pt = b * 31 + u * n * 14
            mound(*pt[:2], -2, 28, 19, 5.46, n * 36, 2)
    elif i in (6, 9):
        for side in [-1, 1]:
            for n in range(6):
                y = -9 + n * 5.821
                h = 4.42 + 1.86 * np.cos(2.86 * n + side) ** 2
                x = side * (3.08 + 0.224 * np.sin(n + side))
                tint = ["sand", "cream", "stone"][(n + side + 1) % 3]
                block(x + side * 2.53, y, -0.19, 5, 5.786, h + 0.19, tint, 1, "家並み")
                block(x + side * 2.53, y, h - 0.083, 5.49, 5.84, 0.213, "earth", 1, "軒")
                block(x + side * 2.53, y, h + 0.12, 5.22, 5.81, 0.27, tint, 1, "胸壁")
                block(x, y, -0.08, 0.214, 1.34, 2.31, "wood", 1, "閉めた戸", mat=4)
                block(x, y, 2.15, 0.344, 1.78, 0.227, "earth", 1, "まぐさ")
                for z in (-1, 1):
                    block(x, y + z * 1.49, 3.04, 0.126, 0.816, 0.95, "coal", 1, "窓")
                    block(x, y + z * 1.49, 2.941, 0.38, 1.02, 0.152, "wood", 1, "窓台", mat=4)
                if n % 2 == 1:
                    block(x - side * 0.491, y, 2.693, 1.216, 2.725, 0.13, "wood", 1, "庇", mat=4)
                    for a in [-1, 1]:
                        post(x - side * 0.917, y + a * 1.23, -0.015, 2.795, 0.086)
        # Terminal courtyard: the street is empty. An occupant is behind the solid door.
        block(-2.77, 25, -0.174, 8.748, 3.273, 5.39, "stone", 2, "路地の奥")
        put("date", [2.87, 25.6, 0], 20, 0.8, 2)
        for n in range(3):
            put(
                "jar",
                [1.562 + n * 0.413, 2.497 - 0.15 * n, 0.0009],
                n * 41,
                1.14 + 0.18 * n,
                1,
                "水がめ",
                True,
            )
        if i == 6:
            block(-2.38, 18.49, -0.12, 2.1, 0.348, 3.24, "earth", 2, "戸口")
            actor(-2.17, 19.467, 0, -96, floor, "linen", 2)
        else:
            actor(0.57, 5.74, 0, 72, floor, "linen", 1, True)
    elif i == 7:
        # A low terrace on the valley floor. The slope is independent of the light field.
        for n in range(6):
            for side in [-1, 1]:
                mid = b * (n * 13 - 17) + u * side * (37 + 5.41 * np.cos(n * 1.27))
                mound(
                    *mid[:2],
                    -8,
                    42,
                    33.9,
                    13 + 9.39 * np.sin(n + side) ** 2,
                    yaw + side * n * 7,
                    1,
                    [2.36, 2.71, 1.29],
                )
        road = block(0, 0, -0.153, 1.74, 322, 0.16, "sand", 1, "谷の道", yaw - 5)
        actor(0.1, 0.17, 0.007, yaw + 82, road, "linen")
        for k in range(7):
            loc = b * (k * 6.1 - 7) + u * (8.0 * np.sin(0.68 * k))
            put("pine", loc, k * 69, 0.64 + 0.155 * np.cos(k), 1, "谷の松", focus=k in (1, 2, 3))

    elif i == 8:
        # A wall and the darkened edge of a jar help gauge the size of the drops.
        put("jar", [-0.54 if j == 1 else -0.27, 0.043, 0.0007], 19, 1.016, 1, "水がめ", True)
        actor(0.597, 0.28, 0, -138, floor, "linen")
        put("dry", [-1.11, 0.32, 0], 26, 1.17, 1)
        for n in range(4):
            mound(-1.54 + n * 0.474, 1.33, -0.122, 0.56, 0.43, 0.368 + n * 0.037, 53 * n, 2)
        for n in range(6):
            mound(1.76 * n - 4.14, 6.9, -0.083, 1.91, 1.14, 0.85 + 0.18 * (n % 2), n * 47, 2)
    elif i == 11:
        for n in range(8):
            block(0, 0.46 + n * 2.34, -0.18, 51.12, 2.359, 0.31 + n * 0.464, "earth", 1, "段畑の畦")
            for x in range(-4, 5):
                put(
                    "vine",
                    [x * 2.256, 0.54 + n * 2.34, 0.117 + n * 0.464],
                    3 * x,
                    1.028,
                    1 if n < 4 else 2,
                    "ぶどうの株",
                    n in (0, 1) and x in (-1, 0, 1),
                )
        actor(0.15, -1.24, 0, 94, floor, "linen", focus=True)
        for s in [-1, 1]:
            put("pine", [s * 6.86 - (11.7 if j == 2 else 0.0), 20.28, 0], 27 * s, 1.21, 2)
    elif i == 12:
        put("lake", [0, 0, 0], yaw, 1, 1, "穏やかな海面", False, [0.004, 0.033, 0.057], 1)
        boat = put("small", [0, 0, 0], [5, 42, -4, -36, 55][j], 1, 1, "波の後の舟", True)
        actor(
            *(A([1.5936, 0, 0.086]) @ matrix(boat)),
            boat["yaw_deg"],
            boat,
            focus=True,
            tint=[1, 0.76, 0.634],
        )
    side = [-1, 1, -1, 1, -1][j]
    up = np.cross(u, d)
    R = np.linalg.norm(o - A(designs[i - 1][0]))
    dist = R * [0.35, 0.6, 0.44, 0.5, 0.68][j]
    ray = d + side * 0.452 * 36 / f * u - 0.317 * 20.25 / f * up
    if j >= 3:
        dist = (o[2] * 0.91) / max(0.007, -ray[2])
    spot = o + ray * dist
    w = max(0.192, dist * 36 / f * 0.226)
    if i in (6, 9):
        dist = R * 0.264
        spot = o + (d + side * 0.471 * 36 / f * u) * dist
        post(
            *spot[:2],
            -0.13,
            max(0.526, spot[2] + 0.86),
            max(0.205, dist * 36 / f * 0.126),
            0,
            "近い支柱",
        )
    elif i in (2, 4, 5, 10):
        spot = o + (d + side * 0.46 * 36 / f * u) * dist
        if w * 0.436 > 0.55:
            spot = o + ray * dist
            size = max(w, 0.42 * o[2])
            mound(
                *spot[:2],
                -0.18 * size,
                size * 1.03,
                size * 0.88,
                size * 0.827,
                73 * j,
                0,
                tint=[7.17, 7.63, 7.92] if i == 2 else [1.69, 1.48, 1.41],
            )
        else:
            post(
                *spot[:2],
                -0.133,
                max(0.78, spot[2] + 0.11 * w),
                min(w * 0.436, 0.384),
                0,
                "手前の杭",
                tint="wood",
            )
    elif i in (3, 8):
        dist = (o[2] * 0.939) / max(0.009, -ray[2]) if ray[2] < -0.015 else dist
        spot = o + ray * dist
        w = max(0.175, dist * 36 / f * 0.204)
        put("dry", [*spot[:2], 0], yaw, [w * 2, w * 1.518, w * 2.03], 0, "手前の草")
    else:
        size = max(w, 0.27 * o[2])
        mound(*spot[:2], -0.16 * size, size * 1.12, size * 0.78, size * 0.894, 42 * j, 0)
    return dict(
        code=f"{i:02}{'ABCDE'[j]}",
        name=name,
        subject=hero,
        aim=aim,
        camera=c,
        light=illum,
        water_m=sea,
        backdrop=dict(layer="奥", words=["空", "sky"], light_source="light"),
        objects=objs,
        casters=[p["id"] for p in objs if p["material"] != 1],
        motion_5s=action,
    )
