"""Twelve studies of gesture, architecture and light. Metres. +Z up."""

import numpy as np
from model import matrix, shape, people
from src.geometry import spin

A = np.array
brief = [
    (
        "落ち穂",
        "麦を拾う女性",
        "広い畑のうち、拾ってよい穂はごくわずか。",
        "右手が残った穂を寄せ、風が奥の列だけを寝かせる。",
    ),
    (
        "昼の井戸",
        "一人で水をくみに来た女性",
        "ほかの人が去った時刻の暑さと孤独。",
        "壺のそばで足を止め、井戸の奥に顔を向ける。",
    ),
    (
        "葦の朝",
        "川に浮かぶ子のかごと見送る母",
        "戻せなくなる前の一瞬を二つの輪郭の間に残す。",
        "指が離れ、かごが一握りほど流れ、葦の先がそちらへ倒れる。",
    ),
    (
        "呼ばれぬ歩み",
        "高座に向かう女性",
        "一人で越えねばならない広い床。",
        "すそが床を払い、二歩進んで止まると上段の手が上がる。",
    ),
    (
        "香油",
        "戸口で香油の壺を抱く女性",
        "外の光が手元に残る、入る直前のためらい。",
        "壺を両手で少し引き寄せ、半歩だけ敷居を越える。",
    ),
    (
        "夜が明ける前",
        "墓へ向かう女性",
        "朝の最初の光を遠くに残し、入口の暗さを見せる。",
        "灯が岩をかすめ、頭布の先が揺れて入口へ近づく。",
    ),
    (
        "声にしない祈り",
        "祈る女性の背",
        "答えがない静けさを背中と空いた床で伝える。",
        "背を向けたまま唇だけが動き、壁の灯の影がわずかに伸びる。",
    ),
    (
        "知らせの朝",
        "窓の方を向く女性",
        "いつもの朝が変わることを、空いた窓辺で感じさせる。",
        "戸の外の影が去り、窓の筋を受けた人が手を胸に寄せる。",
    ),
    (
        "紫を商う",
        "紫布を売る女性",
        "暗い店の中から通りへ色があふれ出す。",
        "手が布の端を引き、折り目から濃い色が浮かぶ。",
    ),
    (
        "門の外へ",
        "手をつないで町を離れる二人",
        "大きな門を背に、小さい歩幅に合わせる。",
        "子が一度振り返り、大人の手を握り直して踏み出す。",
    ),
    (
        "待つこと",
        "笑顔を交わす老夫婦",
        "時間を重ねた二人が同じ知らせを喜ぶ距離。",
        "片方が口元をほころばせるともう片方が肩を揺らして笑う。",
    ),
    (
        "港の便り",
        "港で手紙を運ぶ女性",
        "これから渡る海の大きさと、手に収まる一通。",
        "手紙の向きを直し、待っていた舟に向けて肩を返す。",
    ),
]
designs = [
    ((0.08, 0, 0.48), [4.45, 6.27, 4.36, 4.22, 8.71], [-34, 48, -7, -56, 26]),
    ((0, 0, 0.94), [8.3, 6.63, 5.92, 10.2, 14.6], [23, -39, 7, -53, 52]),
    ((0, -0.04, 0.4), [4.29, 5.66, 3.41, 5.7, 8.8], [-68, 45, 32, 6, 64]),
    ((0, 0, 1.14), [10.7, 8.9, 6.65, 12.64, 17.8], [-27, 18, -15, 21, -8]),
    ((0, 0, 1.024), [5.13, 4.13, 3.55, 5.36, 7.55], [-46, 21, -13, 43, -28]),
    ((0, 0, 0.985), [7.21, 6.814, 5.356, 7.716, 10.81], [47, -25, 11, -41, 27]),
    ((0, 0, 0.64), [5.92, 4.22, 4.59, 6.81, 7.93], [21, -5, 42, -41, 15]),
    ((0, 0, 1.05), [6.92, 4.99, 4.54, 7.73, 9.77], [-11, 38, -23, 14, -32]),
    ((0, 0, 1.07), [6.81, 5.14, 4.71, 8, 11.22], [-27, 36, -8, 61, 19]),
    ((0, 0, 0.924), [9.1, 6.64, 5.29, 8.07, 13.54], [-19, 43, 11, -49, 26]),
    ((0, 0, 1.12), [7.47, 5.42, 4.31, 6.42, 9.38], [35, -13, 5, -51, 43]),
    ((0, 0, 1.04), [8.7, 5.9, 4.47, 9.04, 14.33], [-5, 48, -37, 17, -28]),
]
poses = {
    "veil": ("立位", 1.63),
    "traveler": ("歩行の両足支持", 1.63),
    "bearer": ("両手を上げる", 1.63),
    "glean": ("ひざをついて前傾", 1.63),
    "kneel": ("ひざをつく", 1.63),
    "young": ("手をつないで立つ", 1.48),
    "royal": ("立位", 1.82),
    "sage": ("立位", 1.68),
    "wait": ("前傾して立つ", 1.63),
    "linen": ("立位", 1.7),
}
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


words.update(
    veil="頭布の女性",
    traveler="歩く女性",
    bearer="両手を上げた女性",
    glean="身をかがめた女性",
    kneel="ひざまずく女性",
    young="子ども",
    royal="王",
    sage="老いた男性",
    wait="老いた女性",
    oil="香油の壺",
    letter="筒状に巻いた手紙",
    creel="葦のかご",
    wrap="くるみに包まれた子",
    bale="織物の巻き",
    hanging="紫の織物",
    wheat="麦の一群",
    sheaf="小さな麦束",
    entry="町の門",
    wheel="墓の円石",
    lamp="油皿",
    flame="灯心",
    spool="巻物",
    table="作業台",
)


def view(i, j):
    target, spans, aa = designs[i - 1]
    p = A(target, dtype=float)
    yaw = aa[j]
    w = spans[j]
    f = [24, 35, 50, 85][(i + j * 3) % 4]
    h = [0.43, 1.02, 1.62, 3.61, 8.34][j]
    if i in (1, 3):
        h = [0.227, 0.93, 1.52, 2.68, 7.08][j]
    if i in (5, 7, 8, 9, 11):
        h = [0.52, 1.09, 1.58, 3.29, 5.66][j]
    u, b, _ = spin(yaw)
    R = w * f / 36
    fx = [0.321, 0.652, 0.407, 0.582, 0.447][j]
    fy = [0.60, 0.516, 0.539, 0.458, 0.481][j]
    if i in (4, 6, 10):
        fy = [0.664, 0.632, 0.564, 0.577, 0.544][j]
    if i == 11 and j == 0:
        fy = 0.766
    if i in (3, 5, 9, 11):
        fx = [0.393, 0.619, 0.477, 0.385, 0.56][j]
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
    if i == 2:
        alt = [69, 74, 81, 66, 78][j]
    if i in (3, 6, 8, 11):
        alt = [9, 16, 13, 6, 22][j]
    if i == 6:
        alt = [2, 5, 4, 3, 1][j]
    if i in (4, 5, 7, 8, 9):
        turn = [19, -56, 52, -131, 149][(i + j) % 5]
    if i == 8:
        turn = [8, 53, -4, 38, -39][j]
        alt = [19, 37, 27, 29, 22][j]
    a, r = np.radians([alt, turn])
    v = (b * np.cos(r) + u * np.sin(r)) * np.cos(a) + [0, 0, np.sin(a)]
    low = alt <= 16
    sun = [1, 0.54, 0.276] if low else [1, 0.841, 0.624]
    fill = [0.159, 0.183, 0.223] if low else [0.201, 0.248, 0.314]
    horizon = [1.443, 0.853, 0.387] if low else [0.837, 0.836, 0.809]
    zenith = [0.055, 0.185, 0.348]
    cloud = 0.142 if i in (1, 3, 12) else 0.071
    key = 2.73
    haze = 0.0016
    if i in (4, 5, 7, 8):
        fill = [0.096, 0.085, 0.078]
        key = 3.21
        haze = 0.0011
    if i == 4:
        fill = [0.229, 0.214, 0.172]
        key = 2.18
    if i == 5:
        fill = [0.169, 0.147, 0.123]
        key = 2.18
    if i == 8:
        fill = [0.19, 0.154, 0.113]
    if i == 9:
        fill = [0.204, 0.207, 0.196]
        key = 1.757
    if i == 1 and j == 4:
        fill = [0.358, 0.329, 0.261]
    if i == 7:
        fill = [0.058, 0.047, 0.041]
    if i == 6:
        fill = [0.024, 0.047, 0.104]
        key = 0.722 if j in [0, 1] else 0.497
        sun = [0.718, 0.711, 1]
        zenith = [0.004, 0.008, 0.026]
        horizon = [0.326, 0.154, 0.101]
        haze = 0.0048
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
        water_roughness=0.076,
    )


def layout(i, j):
    name, hero_text, aim, action = brief[i - 1]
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
                if k in ["date", "reeds", "olive", "dry", "pine", "wheat", "sheaf"]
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
            obj["pose"] = poses[k][0]
            obj["height_m"] = round(float(scale[2] * poses[k][1]), 4)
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
                distance * (0.141 + 0.068 * np.sin(n * 4.65 + 0.63 * j)) * (0.83),
                n * 62,
                2,
                [1.49, 1.93, 1.79],
            )

    def lamp(x, y, h=0.69):
        post(x, y, -0.056, h + 0.056, 0.162, 1, "灯台")
        put("lamp", [x, y, h - 0.002], 0, 1, 1, "油皿")
        put("flame", [x, y, h - 0.002], 0, 1, 1, "灯", mat=7)
        illum.update(
            lamp_m=[x, y, h + 0.173], lamp_W=0.77 if i == 6 else 0.584, lamp_rgb=[1, 0.421, 0.127]
        )

    def pair(x, y, angle, key="veil", focus=True, base=None, z=0, layer=1):
        support = floor if base is None else base
        return actor(x, y, z, angle, support, key, layer, focus)

    def attached(person, k, offset, rot=0, tint=(1, 1, 1), role=""):
        pos = A(person["at_m"]) + A(offset) @ matrix(person)
        r = {"letter": 1.43745, "oil": 1.071}.get(k, 1)
        p = put(k, pos, person["yaw_deg"] + rot, [r, r, 1], 1, role, True, tint, base=person)
        return p

    def pier(x, y, z=0, layer=1, scale=1):
        return put("column", [x, y, z], 0, scale, layer, "石の柱", tint=[1.36, 1.23, 1.12])

    def leaves(x, y, h=1):
        put("olive", [x, y, 0], 29, h, 2)

    def threshold(y, width, top, layer=2):
        for s in (-1, 1):
            block(
                s * (width * 0.5 + 3.68), y, -0.241, 7.36, 0.81, top + 0.241, "sand", layer, "開口の脇"
            )
            block(
                s * (width * 0.5 + 0.065),
                y - 0.441,
                -0.098,
                0.248,
                0.216,
                top + 0.137,
                "stone",
                layer,
                "戸の縁",
            )
        block(0, y, top - 0.083, 15.551, 0.79, 1.49, "sand", layer, "開口の上")
        block(0, y - 0.364, top - 0.21, width + 0.91, 0.352, 0.35, "wood", layer, "まぐさ", mat=4)

    def house(x, y, n=1):
        h = 3.54 + 0.42 * n
        block(x, y, -0.208, 4.71, 3.65, h + 0.208, "sand", 2, "家")
        block(x, y, h - 0.05, 5.073, 4, 0.196, "wood", 2, "軒", mat=4)
        block(x, y - 1.83, -0.108, 1.133, 0.167, 2.253, "wood", 2, "戸", mat=4)
        for s in (-1, 1):
            block(x + s * 1.381, y - 1.847, 1.735, 0.526, 0.159, 0.88, "coal", 2, "小窓")

    def sill(y, side):
        # The horizontal band comes from a real clerestory.
        block(0, y, -0.263, 14, 0.55, 1.09, "earth", 2, "窓の腰壁")
        block(0, y, 2.872, 14, 0.55, 1.428, "sand", 2, "窓の上")
        for s in (-1, 1):
            block(side + s * 4.737, y, 0.811, 6.83, 0.55, 2.097, "sand", 2, "窓の袖壁")
        for n in range(-2, 3):
            block(side + n * 0.54, y, 0.783, 0.083, 0.47, 2.133, "wood", 2, "窓の桟", mat=4)
        block(side, y, 2.013, 2.78, 0.487, 0.117, "wood", 2, "窓の横桟", mat=4)

    if i in (3, 12):
        end = 0 if i == 3 else 1.652
        sea = -0.108 if i == 3 else -0.832
        floor = block(
            0,
            end - 60,
            -1.774,
            260,
            120,
            1.774,
            "earth" if i == 3 else "sand",
            1,
            "川岸" if i == 3 else "埠頭",
        )
        water = put(
            "river" if i == 3 else "lake",
            [0, 0, sea],
            0,
            1,
            1,
            "川" if i == 3 else "港の水面",
            False,
            [0.021, 0.105, 0.097] if i == 3 else [0.003, 0.064, 0.134],
            1,
        )
    else:
        floor = block(
            0,
            0,
            -0.71,
            345,
            345,
            0.71,
            "cream" if i == 2 else "sand" if i in (4, 5, 8, 9, 10, 11) else "earth",
            1,
            "地面" if i in (1, 2, 6, 10, 11) else "床",
        )
    if i not in (4, 7, 8):
        landscape(96)
    if i == 1:
        hero = pair(0, 0, -29 if j == 3 else 28, "glean")
        root = A(hero["at_m"]) + A([0.40603, -0.293, -0.003]) @ matrix(hero)
        put("sheaf", root, hero["yaw_deg"] + 180, 0.784, 1, "手を伸ばした穂", True)
        for m in range(-6, 7):
            for n in range(3):
                put(
                    "wheat",
                    [m * 1.041, 2.28 + n * 0.738, 0],
                    (n + 2 * m) * 9,
                    1 + np.sin(n * m + 1) * 0.111,
                    2,
                    "残った麦",
                )
        put("pine", [5.697, 8.68, 0], 72, 1, 2)
        pair(-3.81, 5.697, 42, "linen", False, layer=2)
        for m in range(-5, 5):
            put("dry", [m * 0.911, 0.91 + 0.26 * np.sin(m), 0], m * 53, 0.86, 1)
    elif i == 2:
        put("well", [-1.298, 0.803, 0], 0, 1, 1, "石の井戸")
        pair(0.555, -0.14, 147, "traveler")
        put("jar", [0.098, -0.594, 0], 63, 1.338, 1, "水がめ", True)
        for s in (-1, 1):
            house(s * (11.852 if j == 1 else 6.97), 13, 1 + s)
        put("date", [0.55, 10.6, 0], 35, 1, 2)
    elif i == 3:
        pair(-0.512, -0.622, 46, "kneel")
        boat = put(
            "creel", [0.165, 0.257, sea - 0.04], 13, 1, 1, "子を乗せたかご", True, mat=8, base=water
        )
        attached(boat, "wrap", [0.012, 0, 0.05437], 0, [1.054, 1.026, 1.00])
        for s in (-1, 1):
            for n in range(8):
                mound(
                    s * (1.18 + n * 0.55),
                    -0.12 + 0.14 * np.sin(n),
                    -0.36,
                    0.826,
                    0.987,
                    0.457 + 0.072 * np.sin(n * 3),
                    37 * n,
                    2,
                    [0.854, 0.731, 0.39],
                )
            for n in range(7):
                put(
                    "reeds",
                    [s * (1.68 + 0.306 * n), 0.418 + n * 0.284, sea - 0.016],
                    n * 52,
                    1 + 0.282 * np.cos(n),
                    2,
                    "水辺の葦",
                )
        block(0, 34, -1.167, 119, 25, 1.428, "earth", 2, "対岸")
        put("date", [6.91, 25, 0.21], 23, 1, 2)
    elif i == 4:
        pair(0.05, -0.39, 85, "traveler")
        for k in range(4):
            rise = block(
                0,
                5.17 + 0.21 * k,
                -0.116,
                5.94 - 0.49 * k,
                3.572 - 0.297 * k,
                0.304 + 0.179 * k,
                "cream",
                2,
                "高座の段",
            )
        pair(-0.12, 5.018, -88, "royal", False, rise, 0.725, 2)
        block(0, 6.82, 0.722, 2.304, 0.31, 3.218, [0.194, 0.023, 0.019], 2, "王の背後の壁")
        for s in (-1, 1):
            block(6.734 * s, 6.02, -0.347, 0.605, 5.52, 7.42, "sand", 2, "広間の側壁")
        block(0, 8.57, -0.329, 21, 0.5, 8.21, "earth", 2, "広間の壁")
        for s in (-1, 1):
            for n in range(4):
                pier(s * 3.69, n * 1.926 + 0.95, 0, 2, 1.586)
            block(s * 3.69, 3.68, 5.737, 1.24, 9.536, 0.79, "cream", 2, "柱の梁")
            pair(s * 2.18, 2.715, -73, "linen", False, layer=2)
    elif i == 5:
        threshold(0.865, 2.172, 2.891)
        hero = pair(0.018, 0.163, -89, "bearer")
        attached(hero, "oil", [0.438, 0.002167, 1.103], tint=[1.6, 1.32, 0.884])
        block(-0.846, 0.614, -0.122, 0.294, 1.684, 2.679, "wood", 1, "開いた戸", -24, 4)
        put("table", [2.521, -0.764, 0], 83, 1, 1, "脇卓")
        put("jar", [2.594, -0.893, 0.77], 41, 0.64, 1)
        put("date", [3.57, 12, 0], 11, 1, 2)
        if j in (0, 1, 3, 4):
            lamp(1.427, 0.131)
    elif i == 6:
        pair(-0.111, -0.489, 77, "traveler")
        threshold(3.458, 1.807, 2.47)
        block(0.053, 5.493, -0.17, 7.22, 1.318, 3.357, "coal", 2, "墓の暗い奥")
        put("wheel", [1.362, 2.682, 0], 0, 1.329, 2, "転がした円石")
        lamp(-0.767, 1.324, 0.587)
        leaves(-3.12, 2.386)
        for n in range(6):
            mound(-3.396 + 0.36 * n, 1.36, -0.16, 1.23, 0.85, 0.556 + 0.29 * np.sin(n) ** 2, 42 * n, 2)
    elif i == 7:
        pair(0.0, -0.095, 87, "kneel")
        for s in (-1, 1):
            for n in [0, 1, 2]:
                pier(s * 2.36, 0.8 + n * 1.751, 0, 2, 1.2)
        sill(5.612, 1.28)
        lamp(-1.074, 0.846, 0.617)
        block(0, 3.728, -0.124, 2.58, 0.97, 1.052, "stone", 2, "石卓")
    elif i == 8:
        pair(-0.267, -0.318, 43, "bearer")
        for side in [-1, 1]:
            block(side * 3.408, 1.234, -0.267, 0.423, 2.913, 4.823, "earth", 2, "室内の側壁")
            block(side * 3.111, 1.257, -0.072, 0.201, 2.83, 0.632, "wood", 2, "腰板", mat=4)
        for h in [0.528, 2.811]:
            block(0, 2.08, h, 6.221, 0.238, 0.11, "wood", 2, "壁の横木", mat=4)
        for n in range(-2, 3):
            block(n * 1.288, 1.493, 3.563, 0.147, 1.807, 0.163, "wood", 2, "天井の梁", mat=4)
        sill(2.43, 1.135)
        put("table", [-1.723, 0.777, 0], 12, 1, 1)
        put("spool", [-1.506, 0.908, 0.771], 23, 1, 1)
        put("jar", [-2.402, 0.578, 0.771], 51, 0.714, 1)
        put("jar", [1.248, 1.444, 0], 28, 1.44, 1)
        leaves(3.58, 7.46)
        if j in (1, 3):
            lamp(1.926, 0.972, 1)
        block(0, 1.852, 3.662, 7.29, 1.477, 0.227, "wood", 2, "天井の奥", mat=4)
        if j == 3:
            illum["fill_rgb"] = [0.271, 0.226, 0.181]
            illum["key_to_fill"] = round(illum["key"] / np.mean(illum["fill_rgb"]), 3)
    elif i == 9:
        pair(-0.132, -0.17, -71, "bearer")
        for n in range(4):
            put(
                "hanging",
                [-2.205 + 1.163 * n, 0.913, 2.57],
                0,
                1,
                2,
                "垂らした反物",
                n == 2,
                [0.35 + 0.062 * n, 0.416 + 0.077 * n, 0.629 + 0.053 * n],
                mat=9,
            )
        for s in (-1, 1):
            post(s * 2.481, 0.899, -0.117, 2.854, 0.145, 2, "店の支柱")
        block(0, 0.914, 2.534, 5.288, 0.172, 0.174, "wood", 2, "横木", mat=4)
        put("table", [1.74, -0.429, 0], -18, 1, 1)
        for n in range(3):
            put(
                "bale",
                [1.189 + 0.447 * n, -0.213 - 0.143 * n, 0.77],
                16,
                1,
                1,
                "巻いた紫布",
                False,
                [0.359, 0.073, 0.414],
                mat=9,
            )
        for s in (-1, 1):
            house(s * 3.55, 8, 1)
    elif i == 10:
        hero = pair(0, 0.073, -81, "traveler")
        xy = A(hero["at_m"]) + A([0.116, 0.83479, 0]) @ matrix(hero)
        pair(*xy[:2], -81, "young")
        put("entry", [0, 7.419, 0], 0, 0.81, 2, "市門")
        put("date", [-5.22, 4.775, 0], 51, 0.82, 2)
    elif i == 11:
        pair(-0.652, -0.218, 2, "wait")
        pair(0.638, 0.138, -162, "sage")
        leaves(-2.661 if j == 0 else -1.38, 2.61, 0.851 if j == 0 else 1.15)
        put("jar", [1.688, 0.578, 0], 33, 1.54, 1)
        house(3.26, 5.744)
        house(-3.68, 7.68)
        block(0, 3.682, -0.108, 12, 0.484, 1.069, "stone", 2, "庭の低い塀")
    elif i == 12:
        hero = pair(0.051, -0.056, -59, "bearer")
        attached(hero, "letter", [0.432, 0.002076, 1.018], tint=[1.289, 1.291, 1.289])
        put("sail", [4.36 if j == 2 else 2.615, 12.441, sea], 16, 1, 2, "停泊した帆船")
        put("small", [-3.128, 5.881, sea], -26, 1, 2, "岸近くの舟")
        for n in range(-3, 4):
            post(n * 2.476, 1.494, -0.252, 1.048, 0.222, 1, "係船柱")
        for n in range(3):
            put("jar", [-1.635 - n * 0.462, 0.237 + 0.318 * n, 0], 22 * n, 1.343, 1)
    # A nearby architectural or natural silhouette, independently anchored on land.
    sign = -1 if j % 2 == 0 else 1
    up = np.cross(u, d)
    R = np.linalg.norm(o - A(designs[i - 1][0]))
    dist = R * [0.276, 0.412, 0.341, 0.556, 0.658][j]
    ray = d + sign * 0.464 * 36 / f * u - 0.254 * 20.25 / f * up
    spot = o + ray * dist
    if i in (3, 12) and spot[1] > (-0.34 if i == 3 else 1.24):
        dist = dist * 0.465
        spot = o + ray * dist
    w = max(0.156, dist * 36 / f * 0.168)
    if i in (1, 3):
        dist = min(0.824 * R, o[2] * 0.941 / max(0.018, -ray[2]))
        spot = o + ray * dist
        if i == 3:
            put("reeds", [*spot[:2], 0], -25, min(2.75, max(0.52, w * 1.623)), 0, "岸の葦")
        else:
            put("wheat", [*spot[:2], 0], 32, [w * 1.142, w * 1.348, max(0.68, w * 1.997)], 0, "手前の麦")
    elif i in (2, 6, 10):
        h = max(0.33, spot[2] + 0.209 * w)
        mound(*spot[:2], -0.16 * h, w, w * 0.92, h * 1.21, 57 * j, 0)
    elif i in (4, 7):
        pier(*spot[:2], 0, 0, max(0.56, w / 0.922))
    elif i in (5, 8, 9, 11, 12):
        post(*spot[:2], -0.123, max(0.77, spot[2] + 0.96), w * 0.686, 0, "近い柱")
    return dict(
        code=f"{i:02}{'ABCDE'[j]}",
        name=name,
        subject=hero_text,
        aim=aim,
        camera=c,
        light=illum,
        water_m=sea,
        backdrop=dict(layer="奥", words=["空", "sky"], light_source="light"),
        objects=objs,
        casters=[p["id"] for p in objs if p["material"] not in (1, 7)],
        motion_5s=action,
    )
