"""Portrait studies in metres. Fixed 9:16 gate, normal perspective."""

import numpy as np
from model import shape, people, matrix
from src.geometry import spin, unit

A = np.array
brief = [
    (
        "上へ続く段",
        "石段の先の人",
        "まだ先があると感じさせる。",
        "上の人が一段分進み、石の間を細い影が渡る。",
    ),
    (
        "井戸の底",
        "井戸の深い口",
        "縁の明るさから足元の暗さへ引き込む。",
        "縄が少し緩み、水に小さな輪が広がる。",
    ),
    (
        "門の外",
        "大門の前の人",
        "空が狭くなるほどの高さを感じさせる。",
        "人が仰いで一歩ためらい、扉の影が内へ動く。",
    ),
    (
        "水平線",
        "空と波の間の船",
        "近づくまでの長い時間を空の量で示す。",
        "帆が一度張り、船の影が波で途中だけ切れる。",
    ),
    (
        "ほどける巻物",
        "縦に垂れた巻物",
        "読み終わるまでの長さを見せる。",
        "下の巻き癖が一度ゆるみ、紙面の細い陰が移る。",
    ),
    (
        "天窓の下",
        "一条の光の中の人",
        "高い天井から足元に光が届く静けさ。",
        "空気中の埃が流れ、人が光に手をかざす。",
    ),
    (
        "岩壁の小径",
        "崖の下の旅人",
        "覆いかぶさる岩に道の細さを感じる。",
        "旅人が一歩進み、道端の草が斜めに倒れる。",
    ),
    (
        "手もとの火",
        "灯を下げた人",
        "高い闇のうち歩ける範囲だけが見える。",
        "灯の取っ手がゆっくり揺れ、壁を照らす位置が変わる。",
    ),
    (
        "空を切る塔",
        "石の塔",
        "足元から胸壁の縁へ目を押し上げる。",
        "入口の人が仰ぎ、雲の影が塔の上を通る。",
    ),
    (
        "窓のあいだ",
        "上下の窓で向き合う二人",
        "届きそうで届かない高さの違い。",
        "上の人が窓辺に寄り、下の人は少し顔を上げる。",
    ),
    (
        "根から梢へ",
        "根から伸びる古木",
        "根の重さを残したまま木漏れ日へ視線を運ぶ。",
        "枝先が先に揺れ、葉の穴の光が幹を滑る。",
    ),
    (
        "石の際",
        "入口の石と光の隙間",
        "わずかな外の明るさに次の一歩を予感させる。",
        "隙間を横切る影が短くなり、床に細く日がのびる。",
    ),
]
# aiming point, projected vertical span and azimuth by variant
designs = [
    ((0, 7, 4.9), [15, 18, 13.8, 16, 27], [-8, 9, -5, -16, 12]),
    ((0, 0, 0.24), [5, 4.3, 5, 6.4, 5.5], [-13, 41, -61, 115, 9]),
    ((0, 0, 6.3), [24, 21, 29, 18, 28], [5, 19, -28, 2, 34]),
    ((0, 0, 7), [57, 42, 64, 47, 61], [-22, 21, -48, 39, 8]),
    ((0, 0, 1.14), [3.48, 3.8, 3.12, 4.85, 4.3], [10, -31, 34, -14, 41]),
    ((0, 0, 4.45), [14, 12, 14, 11.7, 17], [-3, 24, -18, 8, 31]),
    ((-0.7, 0, 4.6), [16, 21, 14, 19.2, 25], [-10, 15, 9, -9, 23]),
    ((0, 0, 1.69), [4.5, 5.1, 4.95, 5.85, 6.9], [-19, 33, -37, 17, -9]),
    ((0, 0, 8.62), [31, 25.79, 33, 33.83, 37], [-20, 27, -56, 68, 2]),
    ((0, 0, 4.46), [9, 11, 9.5, 11.1, 14], [7, -16, 11, -21, 16]),
    ((0, 0, 3.08), [8.1, 9.2, 11.6, 10.8, 12.7], [-33, 35, -87, 142, 12]),
    ((0, 0, 1.01), [3.45, 3.28, 4.19, 3.8, 4.45], [3, -18, 23, -26, 9]),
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
    olive="オリーブ",
    entry="大門と城壁",
    tower="丸塔",
    column="石柱",
    wheel="入口の円石",
    courtyard="井戸まわりの床",
    shaft="井戸の内壁",
    coping="井桁",
    lamp="油皿",
    bail="持ち手",
    flame="灯芯と火",
    spool="巻き軸",
    table="書見台",
    parchment="巻物",
    inkpot="筆と壺",
)


def view(i, j):
    target, span, angles = designs[i - 1]
    p = A(target, dtype=float)
    yaw = angles[j]
    u, b, _ = spin(yaw)
    lens = [24, 35, 50, 85][(i + 3 * j) % 4]
    h = [0.39, 1.04, 1.63, 4.54, 10.3][j]
    if i in (1, 3, 7, 9):
        h = [0.49, 1.2, 1.68, 5.48, 15.3][j]
    if i == 2:
        h = [2.21, 3.24, 4.16, 5.85, 8.84][j]
        lens = [24, 35, 24, 35, 50][j]
    if i == 4:
        h = [0.54, 1.42, 3.73, 11.4, 28][j]
    if i in (5, 8, 12):
        h = [0.41, 1.1, 1.61, 2.29, 3.23][j]
    if i == 6:
        h = [0.49, 1.05, 1.66, 4.66, 7.55][j]
        lens = [24, 35, 35, 50, 24][j]
    if i == 11:
        h = [0.16, 1.32, 0.81, 1.77, 0.31][j]
        lens = [24, 35, 50, 35, 24][j]
    if i == 12:
        lens = [24, 35, 50, 24, 35][j]
        h = [0.41, 1.13, 1.61, 0.97, 1.9][j]
    R = span[j] * lens / 36
    if i == 1:
        R = max(R, 10.68)
    if i == 2:
        R = [3.7, 4.92, 2.85, 1.93, 3.94][j]
    if i == 11:
        R = [7.96, 12.98, 17.83, 11.8, 10.18][j]
    fx = [0.397, 0.619, 0.355, 0.544, 0.471][j]
    fy = [0.557, 0.56, 0.616, 0.474, 0.422][j]
    if i in (5, 10, 12, 2):
        fx = [0.47, 0.588, 0.442, 0.548, 0.42][j]
        fy = [0.491, 0.537, 0.567, 0.457, 0.49][j]
    if i == 9 and j == 3:
        fy = 0.62
        fx = 0.677
    if i == 7:
        fx = [0.581, 0.623, 0.511, 0.542, 0.553][j]
        fy = [0.542, 0.512, 0.482, 0.498, 0.444][j]
    if i == 4:
        fy = [0.673, 0.694, 0.47, 0.557, 0.415][j]
    if i == 3 and j == 3:
        fx = 0.466
        fy = 0.43
    if i == 4 and j == 0:
        fx = 0.539
    if i == 5 and j == 0:
        fx = 0.379
        fy = 0.522
    if i == 9 and j == 1:
        fy = 0.559
        fx = 0.622
    if i == 8 and j == 0:
        fx = 0.362
        fy = 0.514
    if i == 6:
        fy = [0.492, 0.472, 0.511, 0.486, 0.446][j]
        fx = [0.408, 0.622, 0.569, 0.515, 0.381][j]
    if i == 2:
        fy = [0.392, 0.423, 0.401, 0.486, 0.394][j]
        fx = [0.412, 0.531, 0.413, 0.58, 0.545][j]
    if i == 10:
        fx = [0.497, 0.566, 0.522, 0.48, 0.523][j]
    if i == 11:
        fx = [0.362, 0.629, 0.335, 0.566, 0.343][j]
    if i == 11:
        fy = [0.815, 0.718, 0.719, 0.693, 0.714][j]
    beta = np.arctan2(p[2] - h, R) - np.arctan((0.5 - fy) * 36 / lens)
    d = b * np.cos(beta) + [0, 0, np.sin(beta)]
    o = p - b * R
    o[2] = h
    o = o - u * ((fx - 0.5) * 20.25 / lens * np.dot(p - o, d))
    return (
        dict(
            eye_m=xyz(o),
            look_m=xyz(o + d * R),
            axis=xyz(d),
            lens_mm=lens,
            eye_height_m=h,
            aspect=[9, 16],
            sensor_width_mm=20.25,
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
    alt = [12, 32, 57, 7, 21][k]
    turn = [-64, 78, -142, 13, -26][k]
    if i == 5:
        turn = [-103, 109, -137, 89, -82][j]
    if i == 6:
        alt = [77, 72, 69, 81, 75][j]
    if i == 8:
        alt = 23
    if i == 7:
        turn = [137, 57, 79, 14, -152][j]
    if i == 10:
        turn = [-131, 161, -143, 141, -118][j]
    if i == 12:
        turn = [12, -7, 41, -22, 8][j]
        alt = [11, 23, 38, 18, 29][j]
    a, r = np.radians([alt, turn])
    v = (b * np.cos(r) + u * np.sin(r)) * np.cos(a) + [0, 0, np.sin(a)]
    low = alt <= 15
    sun = [1, 0.548, 0.225] if low else [1, 0.848, 0.645]
    fill = [0.151, 0.188, 0.247] if low else [0.202, 0.239, 0.281]
    zenith = [0.048, 0.142, 0.228]
    horizon = [1.25, 0.667, 0.337] if low else [0.79, 0.793, 0.714]
    key = 2.63 if low else 2.27
    haze = 0.00247
    cloud = 0.149
    if i == 4:
        cloud = [0.049, 0.37, 0.2, 0.25, 0.095][j]
        haze = 0.00182
    if i in (2, 5, 7, 11):
        fill = [0.155, 0.192, 0.213]
    if i in (6, 12):
        fill = [0.099, 0.092, 0.092]
        key = 2.75
        haze = 0.00039
    if i == 8:
        fill = [0.019, 0.028, 0.048]
        key = 0.079
        sun = [0.13, 0.258, 0.63]
        horizon = [0.03, 0.035, 0.07]
        zenith = [0.002, 0.004, 0.012]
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
        water_roughness=0.26,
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
                if k in ["olive", "date"]
                else 3
                if k in ["rock", "well", "box", "wheel", "column", "tower", "entry", "courtyard"]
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

    def box(x, y, top, D, H, tint="sand", rot=0, layer=1, role="床"):
        return put("box", [x, y, top - H], rot, [*D, H], layer, role, tint=tint)

    def actor(x, y, z, yaw, base, key="linen", layer=1, focus=False, size=1, tint=(1, 1, 1), lean=0):
        return put(key, [x, y, z + 0.0009], yaw, size, layer, "人物", focus, tint, base=base, lean=lean)

    def slab(x, y, z0, z1, w, l, tint="stone", layer=1, name="側壁", focus=False, angle=0):
        return put("box", [x, y, z0], angle, [w, l, z1 - z0], layer, name, focus, tint)

    def hill(x, y, z, w, l, h, ang=0, layer=2):
        return put(
            "rock",
            [x, y, z],
            ang,
            [w / 0.15, l / 0.126, h / 0.145],
            layer,
            "岩肌",
            False,
            [2.75, 2.35, 1.92],
        )

    def pole(x, y, z, h, w, role="柱", layer=1, focus=False, tint="wood"):
        return put("pole", [x, y, z], 0, [w, w, h], layer, role, focus, tint)

    def person(pos, angle, support, cloth="linen", focus=True, layer=1, tint=(1, 1, 1)):
        return actor(*pos, angle, support, cloth, layer, focus, tint=tint)

    # Keep a support under the feet even for cameras above the subject.
    if i not in (2, 4):
        floor = box(
            0,
            0,
            0,
            [190, 190],
            0.49,
            "sand" if i not in (6, 8, 12) else "earth",
            layer=2 if i in (6, 8, 12) else 1,
        )
    if i == 1:
        for k in range(39):
            slab(
                0,
                0.18 + 0.36 * k,
                -0.085 + k * 0.171,
                0.171 * (k + 1),
                5.38,
                0.365,
                "cream" if k % 3 else "sand",
                name="踏み石",
            )
            for side in (-1, 1):
                slab(
                    side * 2.93,
                    0.16 + 0.36 * k,
                    -0.2 + 0.171 * k,
                    0.171 * k + 0.737,
                    0.538,
                    0.367,
                    "stone",
                    name="側石",
                )
        top = box(0, 16.14, 39 * 0.171, [9.6, 4.23], 7.4, "stone", layer=2)
        person((0.24, 14.64, 39 * 0.171), [75, 151, 90, 131, 48][j], top, "wool")
        for x in [-4.16, 4.16]:
            put("column", [x, 15.1, 6.663], 0, 1.79, 2)
            slab(x * 1.9, 16, -0.09, 11.45, 6.51, 5.42, "stone", 2, "遠壁")
    elif i == 2:
        land = put("courtyard", [0, 0, 0], 0, 1, 2, "広場", False, "sand")
        put("shaft", [0, 0, 0], 0, 1, 1, "下へ続く石積み", False, "earth", 8)
        put("coping", [0, 0, 0], 0, 1, 1, "井桁", True, "cream", 8)
        put("pole", [0, 0, -8.341], 0, [2.26, 2.26, 0.257], 2, "井戸水", False, [0.022, 0.096, 0.118], 1)
        axis = u * np.cos(0.38) + b * np.sin(0.38)
        for side in (-1, 1):
            pole(*(axis * (1.256 * side))[:2], 0.54, 1.78, 0.092, "滑車の柱")
        put(
            "pole",
            xyz(-axis * 1.276 + [0, 0, 2.24]),
            yaw + np.degrees(0.38),
            [0.123, 0.123, 2.552],
            1,
            "つるべの軸",
            False,
            "wood",
            lean=90,
        )
        pole(0.039, 0.003, -8.15, 10.4, 0.025, "つるべ縄", tint="cream")
        person(xyz(b * 1.96 + u * 0.16), yaw - 90, land, "linen", False, 2)
        put("jar", xyz(u * 1.84 + b * 0.56 + [0, 0, 0.0005]), 16, 1, 2)
    elif i == 3:
        put("entry", [0, 0, 0], 0, 1, 1, "二塔の門", False)
        person((-0.36, -2.33, 0), yaw + 85, floor, "wool")
        for s in [-1, 1]:
            slab(8 * s, 19, -0.04, 4.16, 11.69, 7.5, "sand", 2, "門内の家")
        put("date", [2.11, 18.44, 0], 91, 1.24, 2)
    elif i == 4:
        put("sea", [0, 0, 0], yaw, 1, 1, "海", False, [0.006, 0.049, 0.078], 1)
        ship = put(
            "sail", [0, 0, 0], [-15, 2, 18, -19, 36][j], 1, 1, "帆船", True, lean=[4, -7, 5, -6, 2][j]
        )
        person0 = A([-3.813, 0, 0.82]) @ matrix(ship) + ship["at_m"]
        actor(*person0, ship["yaw_deg"], ship, focus=True, lean=ship["pitch_deg"])
        for k in range(-3, 4):
            v = b * 119 + u * 26 * k
            hill(*v[:2], -6, 47, 34, 12 + 4 * np.sin(k * 2), k * 48)
    elif i == 5:
        # Top roller and side frame are connected all the way to the floor.
        plate = put("parchment", [0, 0, 0], 0, 1, 1, "垂れる紙", True, "cream", 9)
        put("spool", [0, 0, 1.786], 0, [1, 0.38, 1], 1, "上の巻き軸", True)
        for s in [-1, 1]:
            pole(s * 0.274, 0.005, -0.006, 1.9, 0.051, "支え")
            slab(s * 0.274, 0.005, -0.011, 0.036, 0.17, 0.55, "wood", name="台脚")
        put("pole", [-0.336, 0, 1.829], 0, [0.035, 0.035, 0.672], 1, "軸芯", True, "wood", lean=90)
        put("table", [-1.18, 2.25, 0], -6, 1, 2)
        put("inkpot", [-0.95, 2.27, 0.771], -6, 1, 2)
        person((0.781, 1.16, 0), -141, floor, "wool", False, 2)
        for x in (-3.37, 3.41):
            slab(x, 4.96, -0.05, 6, 4.7, 0.58, "earth", 2, "奥の壁")
        put("column", [2.07, 3.49, -0.008], 0, 1.15, 2)
    elif i == 6:
        sun = A(illum["toward_sun"])
        high = 8.9
        P = sun * high / sun[2]
        illum.update(beam_base_m=[0, 0, 0], beam_width_m=0.635, roof_m=high)
        gap = 0.693
        x, y = P[:2]
        for s in [-1, 1]:
            slab(x + s * (12 + gap), 0, high, high + 0.21, 24, 60, "earth", 2, "天井")
            slab(x, y + s * (13 + gap), high, high + 0.21, 2 * gap, 26, "earth", 2, "天井")
            for yy in [-4.5, 1.4, 7.63]:
                put("column", [s * (6.84 if yy < 0 else 5.43), yy, -0.03], 0, 2.463, 2, "列柱")
        slab(0, 10, -0.15, 9.25, 50, 0.81, "stone", 2, "奥の壁")
        person((-0.13, 0.11, 0), yaw + 57, floor, "linen")
    elif i == 7:
        # Rotate the path with the viewpoint, bend the distant end.
        theta = np.degrees(np.arctan2(-o[0] + 0.44, -o[1]))

        def path(x, y):
            return np.r_[x + 0.44 + (max(y, 0) * 0.12) ** 1.2, y, 0.0] @ spin(-theta)

        for k in range(13):
            y = -21 + k * 4.92
            hill(
                *path(-8.25 - 0.54 * np.sin(k * 2.69), y)[:2],
                -2.2,
                11.97 + 1.48 * np.cos(1.32 * k),
                10.52,
                15 + 9.93 * np.sin(1.22 * k) ** 2,
                -theta + 25 * k,
                1,
            )
            for t in range(2):
                hill(
                    *path(-4.18 - 0.74 * np.cos(3.12 * k + t), y + t * 2.6)[:2],
                    -0.91,
                    3.3,
                    5.73,
                    1.69 + 3.16 * np.sin(t + 2.23 * k) ** 2,
                    26 * k + t * 47,
                    1,
                )
            hill(
                *path(8.09, y)[:2],
                -2.1,
                9.34,
                8.74,
                3.27 + 2.13 * np.cos(1.62 * k) ** 2,
                -theta + k * 17,
                2,
            )
        slab(0.44, 0, -0.088, 0.009, 2.89, 145, "cream", 1, "道", angle=-theta)
        person((0.44, 0, 0.009), 83, objs[-1], "wool")
        for k in range(4):
            hill((k - 2) * 16, 53, -2, 28, 22, 11 + k, 21 * k)
    elif i == 8:
        # The bail hangs just below the near hand.
        angle = [-73, -108, -61, -113, -55][j]
        body = person((0, 0, 0), angle, floor, "linen", True)
        loc = A([0.148, 0.315, 0.373]) @ matrix(body)
        put("bail", loc, angle, 1, 1, "提げ手", True, [0.34, 0.152, 0.027], base=body)
        bowl = put("lamp", loc, angle, 1, 1, "油皿", True, base=body)
        put("flame", loc, angle, 1, 1, "灯火", True, [4.8, 1.68, 0.28], 7, base=bowl)
        illum.update(lamp_m=xyz(loc + [0, 0, 0.173]), lamp_W=0.675)
        for xx in [-2.7, 2.64]:
            put("column", [xx, 1.8, 0], 0, 1.74, 2)
            slab(xx, 3, -0.06, 8, 3.9, 0.64, "earth", 2, "奥の壁")
        slab(0, 11, -0.08, 10, 60, 0.6, "coal", 2, "奥の壁")
    elif i == 9:
        put("tower", [0, 0, 0], 19, 1, 1, "円塔", True)
        person((0.07, -5.29, 0), 79, floor, "brother", False)
        for x in (-1, 1):
            slab(x * 10.12, 2, -0.085, 6.82, 15, 1.9, "stone", 2, "城壁")
            for k in range(11):
                slab(x * (3.74 + 1.35 * k), 2, 6.76, 7.47, 0.77, 1.86, "stone", 2, "狭間")
    elif i == 10:
        # Staggered wings face the same open street. Different depths reveal both sills.
        for s in [-1, 1]:
            x = s * 1.31
            z = 1.62 + 3.02 * (s > 0)
            y = s * 0.32
            base = slab(x, y + 1.51, z - 0.22, z, 2.66, 3.23, "stone", 2, "室内の床")
            slab(x, y + 3.1, -0.28, 9.71, 2.68, 0.35, "earth", 2, "背壁")
            slab(x, y, -0.17, z + 0.62, 2.61, 0.4, "sand", 1, "腰壁")
            slab(x, y, z + 2.12, 10.1, 2.61, 0.4, "sand", 1, "壁")
            for a in [-1, 1]:
                slab(x + a * 0.975, y, z + 0.60, z + 2.14, 0.67, 0.386, "sand", 1, "窓の脇")
            for h in (0.62, 2.17):
                slab(x, y, z + h - 0.087, z + h, 1.67, 0.515, "wood", 1, "窓枠")
            slab(x, y + 0.066, z - 0.27, z - 0.08, 2.61, 0.765, "cream", 1, "段形")
            for a in [-1, 1]:
                slab(x + 0.671 * a, y - 0.207, z + 0.61, z + 2.06, 0.087, 0.113, "wood", 1, "窓の縦枠")
            person(
                (x - s * 0.088, y + 0.677, z), -140 if s > 0 else -46, base, "linen" if s > 0 else "wool"
            )
            slab(x + s * 3.33, y + 0.18, -0.25, 9.3, 4.07, 2.1, "stone", 2, "隣家")
    elif i == 11:
        put("olive", [0, 0, 0], -5, 2.01, 1, "見上げるオリーブ", True)
        person(
            xyz(u * 1.52 + b * [5.58, 3.55, 3.56, 1.55, 3.55][j]), yaw + 164, floor, "linen", False, 2
        )
        for k in (-1, 1):
            hill(*(b * 26 + k * u * 11)[:2], -2, 27, 18, 6.4, 27 * k)
    elif i == 12:
        # An offset circular closing slab outside a narrow opening.
        width = 0.505
        for s in [-1, 1]:
            slab(s * (3 + width), 0, -0.24, 3.41, 6, 0.41, "stone", 1, "入口脇")
        slab(0, 0, 1.52, 3.39, width * 2, 0.41, "earth", 1, "まぐさ")
        wheel = put(
            "wheel",
            [[0.448, 0.786, 0.437, 0.885, 0.572][j], 0.396, -0.125],
            0,
            1.25,
            1,
            "戸石",
            True,
            [1.2, 0.99, 0.86],
        )
        slab(0, -0.57, -0.12, 0.103, 5.8, 0.53, "earth", 1, "内側の段")
        person((-0.69, 3.42, 0), -82, floor, "linen", False, 2)
        put("olive", [1.39, 6.41, -0.012], 51, 0.88, 2)
    # Frame a narrow strip at a real finite distance from the eye.
    up = np.cross(u, d)
    side = [-1, 1, -1, 1, -1][j]
    R = np.linalg.norm(o - A(designs[i - 1][0]))
    if i == 2:
        ray = d + side * 0.436 * 20.25 / f * u - 0.306 * 36 / f * up
        pt = o + ray * ((0.385 - o[2]) / ray[2])
        if np.linalg.norm(pt[:2]) < 1.64:
            pt = unit(pt * [1, 1, 0]) * 1.734
        put("jar", [*pt[:2], 0.0005], yaw, 1.5, 0, "前の瓶")
    elif i == 4:
        ray = d + side * 0.433 * 20.25 / f * u - 0.334 * 36 / f * up
        pt = o + ray * ((0.17 * o[2] - o[2]) / min(-0.016, ray[2]))
        z = abs(d @ (pt - o)) * 20.25 / f
        hill(*pt[:2], -0.026 * z, 0.269 * z, 0.23 * z, 0.24 * z, yaw, 0)
    else:
        r = R * [0.29, 0.46, 0.37, 0.34, 0.58][j]
        if i == 7:
            r = R * 0.47
        if i == 1:
            r = min(r, 0.71 * abs(o[1]))
        if i == 11:
            r *= 0.57
        ray = d + side * 0.496 * 20.25 / f * u
        spot = o + ray * r
        scale = r * 20.25 / f
        top = max(0.51, spot[2] + scale * [0.32, -0.12, 0.74, 0.54, 0.13][j])
        if i == 7:
            side = 1
            spot = o + (d + side * 0.464 * 20.25 / f * u) * r
            top = min(3.82, top)
        if i in (7, 11):
            hill(*spot[:2], -top * 0.22, scale * 0.31, scale * 0.41, top * 1.31, yaw, 0)
        elif i in (5, 8, 10, 12) or j in [0, 2]:
            pole(
                *spot[:2],
                -0.026,
                top,
                max(0.036, scale * 0.188),
                "近い柱",
                0,
                False,
                "wood" if i not in (6, 9, 12) else "earth",
            )
        else:
            slab(*spot[:2], -0.083, top, scale * 0.243, scale * 0.32, "earth", 0, "手前の石", angle=yaw)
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
        casters=[p["id"] for p in objs if p["material"] not in (1, 7)],
        motion_5s=action,
    )
