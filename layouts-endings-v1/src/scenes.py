from math3d import *
from ink import skies

titles = [
    "帰ってきた食卓",
    "光が満ちる部屋",
    "残った荷と去る人",
    "閉じた本と開いた戸",
    "朝の無人の道",
    "離れた指先",
    "同じ場所に立つ人",
    "灯がともる町",
    "埋まった席",
    "海を隔てた陸",
    "岩窟の外の朝",
    "文字を待つ空",
]
intent = [
    "同じ食卓で、杯の位置だけが変わったことに気づく",
    "一筋の光が床に届き、人がいない部屋に温かみが戻る",
    "去る背中と残る持ち物の距離を感じる",
    "読む時間が終わり、外に続く時間が始まる",
    "道は空でも朝が来る",
    "空いた手の間に別れの一瞬を残す",
    "印は残り、立つ人だけが替わる",
    "遠い家にも暮らしがあると感じる",
    "空席のあとで人が腰を下ろす重みを感じる",
    "水を越えた先にも暮らす場所がある",
    "低い入口の前に、いつもの水運びの跡がある",
    "視線を空に休ませ、最後の一行を読めるようにする",
]
motion = [
    "手前の杯だけが元の位置から少し滑って止まり、縁の光も止まる。",
    "戸が外で開くにつれて床を走る光が広がり、奥の壁の下に届く。",
    "人は振り向かずに二歩進む。手前の袋の影だけがそのまま残る。",
    "最後の頁に表紙が重なったあと、戸が開き、床の光が本の側面まで延びる。",
    "朝日が道の右端を照らし、木の影の先が道の縁まで動く。",
    "触れていた指がほどけ、手の間に細い光が一筋入って、そのまま止まる。",
    "一人が敷物を離れる。もう一人が同じ位置で足を止め、肩を下ろす。",
    "窓の明かりが三つ、奥の家から一つずつゆっくり増える。消える灯はない。",
    "空いていた腰掛けに腰を下ろし、手が膝に落ち着く。隣の席は動かない。",
    "水平線は動かさず、浅いさざ波の反射だけが手前に進む。",
    "小枝の影が水がめを横切り、戸口には光が入らない。",
    "低い雲がわずかに右へ流れ、地面の影は動かない。最後の一秒は静止。",
]
names = dict(
    slab="石敷き",
    soil="地面",
    road="土の道",
    water="海面",
    ridge="遠い稜線",
    boulder="石灰岩",
    tree="糸杉",
    wall="石壁",
    shadow="奥の暗い壁",
    wood="木材",
    door="木の戸",
    column="石柱",
    lintel="石の梁",
    lamp="素焼きの灯",
    bag="旅袋",
    book="綴じ本",
    mat="敷物",
    jar="水がめ",
    amphora="石の容器",
    flask="細首の瓶",
    bread="パン",
    cup="杯",
    wheel="転がした丸石",
    stool="腰掛け",
    body_walk="歩き去る人",
    body_right="右から手を伸ばす人",
    body_left="左から手を伸ばす人",
    body_still="立ち止まった人",
    body_away="退く人",
    body_sit="腰を下ろした人",
    house="暗い家",
    light_house="灯のともる家",
    roof="陸屋根",
)
# Entries give the horizontal span at the focal point, focus height, and focus depth.
metrics = [
    (1.33, 0.83, 0.0),
    (6.24, 1.09, 0.05),
    (4.74, 0.94, 1.31),
    (2.72, 1.02, 0.47),
    (8.6, 1.4, 4.5),
    (4.15, 0.994, 0),
    (4.82, 0.93, 0.1),
    (39, 5.13, 20),
    (4.22, 0.77, 0),
    (34, 1.48, 18),
    (5.8, 1.16, 0.05),
    (16, 4.33, 9.1),
]
heights = [
    [9, 25, 54, 14, 76],
    [-2, 8, 29, 13, 44],
    [-2, 2, 15, 6, 29],
    [11, 16, 33, 4, 49],
    [-2, 2, 9, 4, 22],
    [-6, 9, 27, 2, 52],
    [-5, 1, 16, 7, 32],
    [-4, 1, 15, 6, 24],
    [-2, 9, 22, 4, 43],
    [-2, 1, 2.7, 3, 4.6],
    [-5, 5, 25, 8, 37],
    [-8, -6, -3, -6, -2],
]
angles = [
    [-36, 16, 48, -14, 12],
    [-19, 12, -37, 34, 3],
    [11, -21, 39, -8, -39],
    [-13, 7, 23, 2, -33],
    [-10, 8, 21, -16, 0],
    [-17, 13, -38, 35, 2],
    [21, -20, 34, -7, -38],
    [-9, 16, -24, 8, 0],
    [-29, 20, -44, 1, 42],
    [-12, 5, -3, 18, -9],
    [-15, 23, -37, 5, 32],
    [-21, 6, 29, -12, 17],
]
lenses = [
    [35, 50, 85, 24, 50],
    [24, 50, 35, 85, 35],
    [35, 85, 50, 24, 35],
    [50, 85, 35, 24, 50],
    [35, 85, 24, 50, 35],
    [24, 50, 35, 85, 50],
    [24, 85, 50, 35, 50],
    [35, 85, 50, 24, 35],
    [35, 85, 24, 50, 35],
    [24, 85, 50, 35, 50],
    [35, 50, 24, 85, 35],
    [35, 50, 85, 24, 35],
]
offsets = [0.157, -0.139, 0.137, -0.16, 0.077]
closeups = [1.15, 0.93, 1.24, 0.83, 1.34]
mood = ["gold", "sunrise", "high", "rose", "gold"]
columns = ["横の戸", "低い窓", "高窓", "斜めの窓", "頭上の桟"]
fields = ["横の光", "低い光", "雲間の光", "斜光", "雲の影"]


def camera(n, j):
    width, z, y = metrics[n - 1]
    t = heights[n - 1][j]
    az = angles[n - 1][j]
    mm = lenses[n - 1][j]
    off = offsets[j] * (-1 if n in (2, 4, 7, 10) else 1)
    width *= closeups[j]
    if n == 4:
        y = 0.245 if j in (2, 4) else 0.342
        z = [1.05, 1.115, 1.16, 1.05, 1.18][j]
        off = [-0.093, 0.136, -0.133, 0.074, -0.071][j]
    if n == 3:
        width *= [1, 1.17, 1.05, 1.23, 1.02][j]
        off = [0.128, -0.092, 0.006, -0.042, -0.085][j]
    if n == 7:
        off = [-0.014, 0.054, -0.052, 0.021, -0.073][j]
    if n == 9:
        off = [0.014, -0.066, 0.012, -0.063, 0.094][j]
    if n == 6 and j == 3:
        z = 1.078
        off = -0.082
    if n == 6 and j == 1:
        off = -0.012
        az = 3
        width *= 0.958
    if n == 4 and j == 3:
        width *= 1.016
        z = 0.989
        off = -0.082
    if n == 1 and j == 1:
        width *= 0.893
        off = -0.069
    if n == 7 and j == 1:
        width *= 1.068
    if n == 7 and j == 3:
        z = 0.86
        width *= 1.146
    if n == 9 and j == 3:
        width *= 0.951
        off = -0.098
    if n == 11 and j == 1:
        width *= 0.951
        z = 1.068
        off = -0.083
    if n == 5 and j == 2:
        z = 1.225
    if n == 2 and j == 1:
        width *= 0.912
    if n == 3 and j == 1:
        off = -0.036
        z = 0.971
    if n == 8 and j == 3:
        z = 5.648
        off = -0.046
    if n == 10 and j == 0:
        t = 0.588
    if n == 12 and j == 3:
        z = 4.263
        t = -7.4
    if n == 9 and j == 3:
        z = 0.706
    if n in (10, 12):
        off *= 0.55
    v, e = np.deg2rad([az, t])
    f = V([sin(v) * cos(e), cos(v) * cos(e), -sin(e)])
    right = unit(np.cross(f, Z))
    look = V([0, y, z]) - off * width * right
    eye = look - f * width * mm / 36
    return dict(
        eye=eye, look=look, direction=f, lens_mm=mm, eye_height_m=eye[2], azimuth_deg=az, pitch_deg=t
    ), width


def lighting(n, j, cam, width):
    inside = n in (1, 2, 4, 6, 7, 9)
    a = j
    tone = "room" if inside else mood[j]
    if n == 8:
        tone = ["blue", "dusk", "dusk", "blue", "dusk"][j]
    if n == 12:
        tone = ["gold", "rose", "blue", "sunrise", "high"][j]
    if n in (5, 11):
        tone = ["sunrise", "gold", "high", "sunrise", "gold"][j]
    theta = [-68, 13, 41, 72, -34][j]
    elev = ([24, 31, 48, 18, 69] if inside else [12, 4, 24, 8, 16])[j]
    if n in (10, 12):
        theta = [-36, 14, -8, 27, -12][j]
        elev = [6, 3, 10, 8, 15][j]
    if inside:
        theta = [-102, 158, 47, 107, -29][j]
        elev = [31, 25, 61, 19, 71][j]
        if n == 4:
            theta = [-112, 7, 51, 1, -29][j]
        if n == 6 and j == 0:
            theta = -149
        if n == 9 and j == 1:
            theta = 125
    if n == 11:
        theta = [-123, 131, 119, -155, -115][j]
        elev = [17, 13, 47, 9, 32][j]
    if n == 5 and j == 2:
        tone = "gold"
    if n == 6 and j == 1:
        theta = 139
    if n == 2 and j == 1:
        elev = 33
    if n == 7 and j == 2:
        theta = 139
    if n == 4 and j == 3:
        theta = 9
        elev = 36
    if n == 1 and j == 2:
        theta = 115
        elev = 47
    if n in (3, 5):
        theta = [-67, 123, 61, 83, -75][j]
        elev = [15, 11, 29, 8, 24][j]
    if n == 12:
        reference = json.loads((ROOT / "data/angles.json").read_text())[j]
        elev = reference["alt_deg"]
    al, el = np.deg2rad([theta, elev])
    sun = V([sin(al) * cos(el), cos(al) * cos(el), sin(el)])
    top, hz, f, r, fog = skies[tone]
    if inside:
        f = list(V(f) * 1.51)
        r = list(V(r) * 0.875)
    if n == 12:
        r = V(r) * 0.43 + 0.57 * max(r) * V(reference["beam"])
    if n == 10:
        fog = 0.00174
    if n == 11:
        fog = 0.003
    if n == 5:
        fog = 0.0043
    if n == 11:
        r = list(V(r) * 0.74)
    if n == 8:
        fog = 0.00592
    if n == 12:
        fog = 0.0037
    sky = dict(
        type=(columns if inside else fields)[j],
        reference_height_m=(4.8 if inside else 1000),
        to_light=sun,
        rgb=r,
        fill=f,
        key_fill_ratio=max(r) / max(f),
        exposure=1.26 if n == 8 else 1.0,
        zenith=top,
        horizon=hz,
        haze_m_inv=fog,
        clouds=31.59 * n + 12.73 * j,
        interior=inside,
    )
    if n == 12:
        sky.update(
            source_sample=reference["sample"],
            disc=reference["source"],
            bearing_adjustment_deg=theta - reference["az_deg"],
            angular_span_rad=reference["angular_span_rad"],
        )
        if reference["source"] == "moon":
            sky["type"] = "月明かり"
    axis = V([cos(al + 0.17), -sin(al + 0.17), 0])
    at = V(
        [0, 0, {1: 0.787, 2: 0.06, 3: 0.71, 4: 0.79, 6: 1.111, 7: 0.93, 8: 5.1, 9: 0.88, 11: 0.72}.get(n, 0)]
    )
    if n == 8:
        at[1] = 20
    if n == 3:
        at[1] = 1.16
    if n == 5 and j == 2:
        at[1] = 3.95
    if n == 11:
        at[0] = -0.44
        at[1] = 0.22
    if n == 4:
        at[2] = 0.805
    if n == 8:
        at[1] = 12
    bounds = [[-0.196, 0.291], [-0.271, 0.127], [-0.168, 0.136], [-0.273, 0.143], [-0.112, 0.188]][j]
    caster = dict(
        what=(
            ["半開きの戸口", "奥の窓の縦木", "高窓の横桟", "外廊の柱列", "格子窓の縦木"]
            if inside
            else ["大きな木の外縁", "雲の切れ目", "稜線のくぼみ", "細長い雲の縁", "雲の帯"]
        )[j],
        anchor_m=at,
        axis=axis,
        width_m=width * (0.96 if inside else 2.61),
        edges=bounds,
        penumbra=0.022 if inside else 0.093,
        cut=([0, 1, 2, 3, 1] if inside else [0, 0, 4, 5, 0])[j],
        plane_height_m=3.67 if inside else 135,
    )
    return sky, caster


def place(n, j):
    cam, width = camera(n, j)
    light, caster = lighting(n, j, cam, width)
    o = []

    def ob(
        k, x, y, z=0, d=None, ang=0, plane="中", role="周囲", parent=0, tint=(1, 1, 1), note=None, anchor=False
    ):
        dims = V(scale_info(k)[1] if d is None else d)
        pos = V([x, y, z], float)
        if anchor:
            pos += scale_info(k)[0] * dims / scale_info(k)[1] @ yaw(ang)
        a = dict(
            asset=k,
            kind=note or names[k],
            role=role,
            plane=plane,
            base_m=pos,
            yaw_deg=ang,
            size_m=dims,
            support=parent,
            tint=tint,
        )
        if k.startswith("body_"):
            a.update(
                mark_m=[x, y, z], standing_height_m=dict(body_sit=1.70).get(k, dims[2]), forward=Y @ yaw(ang)
            )
        o.append(a)
        return len(o) - 1

    M = "主役"
    F = "手前"
    B = "奥"
    inside = light["interior"]
    ob(
        "slab" if inside else "water" if n == 10 else "soil",
        0,
        40,
        -0.14,
        (460, 380, 0.14),
        role="支え",
        plane=B,
        parent=None,
    )

    def high(k, x, y, h, ang=0, plane=B, role="周囲", tint=(1, 1, 1), note=None):
        size = scale_info(k)[1]
        return ob(k, x, y, 0, size * h / size[2], ang, plane, role, tint=tint, note=note)

    def pine(x, y, h, ang=0, plane=B):
        return high("tree", x, y, h, ang, plane)

    def rock(x, y, h, ang=0, plane=B, role="周囲"):
        return high("boulder", x, y, h, ang, plane, role)

    def post(x, y, depth, w=0.39, h=3.6):
        return ob("column", x, y, 0, (w, w, h), plane=depth)

    def far_wall(y, x, gap, h, roof=4.2, kind="wall"):
        for s in (-1, 1):
            ob(kind, x + s * (gap / 2 + 4), y, 0, (8, 0.39, h), plane=B)
        ob("lintel", x, y, h, (16 + gap, 0.39, roof - h), plane=B, parent=len(o) - 2, note="門の上枠")

    def table():
        for i in [-1, 1]:
            for m in [-1, 1]:
                ob("wood", i * 0.604, m * 0.36, 0, (0.092, 0.092, 0.665), note="卓の脚")
        return ob("wood", 0, 0, 0.665, (1.39, 0.91, 0.073), parent=1, note="卓の板")

    dep = (1, -1, 1, -1, 1)[j]
    if n == 1:
        t = table()
        ob("cup", 0, 0, 0.738, ang=[-45, 46, -120, 136, 7][j], role=M, parent=t)
        ob("bread", -0.307, 0.174, 0.738, ang=51, plane=B, parent=t)
        ob("flask", 0.39, 0.241, 0.738, plane=B, parent=t)
        ob("lamp", 0.261, -0.266, 0.738, ang=51, plane=F, parent=t)
        ob("wall", 0, 3.22, 0, (14, 0.23, 3.7), plane=B)
    if n == 2:
        far_wall(2.8, -0.6, 1.46, 2.53)
        ob("wall", 0, 8, 0, (20, 0.42, 5.7), plane=B, tint=(0.66, 0.69, 0.73))
        ob(
            "mat",
            0,
            0.264,
            0,
            (2.12, 1.57, 0.011),
            ang=[0, -14, 33, -21, 5][j],
            role=M,
            note="日差しを受ける織り敷物",
        )
        high("jar", 0.35, 1.83, 0.81, ang=20, plane="中")
        high("flask", -0.423, 1.93, 0.36)
        post(-2.05, 0.71, B, 0.49)
        post(2.17, 1.57, B, 0.58)
    if n == 3:
        ob("bag", [0, 0.33, 0.33, -0.26, -0.46][j], 0.06, 0, ang=[-23, 11, 17, 5, -9][j], plane=F, role=M)
        ob(
            "body_walk",
            [-0.59, 0.76, -0.35, 0.56, 0.25][j],
            [3.64, 3.3, 3.63, 2.94, 3.75][j],
            ang=[-9, 21, 4, -18, 6][j],
            role=M,
            anchor=True,
        )
        for s in [-1, 1]:
            post(s * 1.73, 4.93, B, 0.58)
            ob("wall", s * 4.59, 5.35, 0, (5.1, 0.48, 2.03), plane=B)
            pine(s * 2.3, 7.9, 4.1 + 0.26 * s, j * 44)
    if n == 4:
        t = table()
        ob("book", 0, 0, 0.738, ang=[-17, 22, -41, 35, 6][j], role=M, parent=t)
        ob("lamp", -0.23, -0.125, 0.738, ang=37, plane=F, parent=t)
        far_wall(1.621, 0.195, 1.39, 2.44, 3.86)
        a = [67, 77, 55, 67, 49][j]
        ang = -a
        at = V([-0.477, 1.879, 0]) + X @ yaw(-ang) * 0.64
        ob("door", *at[:2], 0, (1.28, 0.071, 2.4), -ang, plane=B, role="出口")
        pine(2.53, 7.12, 4.18)
        ob("ridge", 0, 116, 0, (198, 54, 9.56), plane=B)
    if n == 5:
        ob("road", 0, 24, 0, ([2.6, 2.15, 3.68, 2.02, 3.2][j], 101, 0.006), role=M)
        for s in [-1, 1]:
            for k in range(3):
                pine(
                    s * (3.63 + 1.44 * k),
                    6.51 + 7 * k + s * (1 + j * 0.71),
                    4.27 + 1.12 * k + 1.24 * s,
                    j * 35 + k * 21,
                )
            for k in range(5):
                rock(
                    s * (2.51 + 0.16 * (k % 2)),
                    k * 2.61 + 1 + s * 0.46,
                    0.31 + 0.036 * k,
                    28 * k,
                    plane=B if k else "中",
                )
    if n == 6:
        x = [0.636, 0.611, 0.697, 0.605, 0.652][j]
        ob("body_left", -x, 0, ang=-90, role=M, anchor=True)
        ob("body_right", x, 0, ang=90, role=M, anchor=True)
        far_wall(2.92, 0, 1.85, 3.03)
        post(-1.45, 1.51, B)
        post(1.63, 1.95, B)
    if n == 7:
        m = ob("mat", 0, 0, 0, (1.22, 1.24, 0.012), ang=0, role="交代の目印")
        ob("body_still", 0, 0, 0.012, ang=[-110, 97, -21, 59, -66][j], role=M, anchor=True, parent=m)
        ob("body_away", -(0.983 if j == 1 else 1.16) * dep, 1.76, ang=15 * dep, plane=B, anchor=True)
        post(1.56 * dep, 1.65, B, 0.46, 3.62)
        ob("wall", 0, 5.41, 0, (23, 0.28, 1.05), plane=B)
        post(-1.93 * dep, 3.55, B, 0.341, 4.54)
    if n == 8:
        gen = np.random.default_rng(2156 + j * 321)
        for r in range(6):
            for i in range(-6, 7):
                x = i * 5.45 + gen.uniform(-0.46, 0.46)
                y = 10 + r * 5.55 + gen.uniform(-0.47, 0.47)
                h = (r // 2 + gen.choice([1, 1, 2])) * 2.57 + gen.uniform(0.26, 0.54)
                w = gen.uniform(3.09, 4.24)
                d = gen.uniform(3, 4.04)
                lit = (abs(i) < 4 and (r + i + j) % 4 in (0, 1)) or gen.random() < 0.147
                key_windows = [[11, 13, 37], [11, 37, 67], [39, 65, 91], [15, 41, 65], [13, 37, 65]]
                role = M if lit and len(o) in key_windows[j] else "周囲"
                block = ob(
                    "light_house" if lit else "house",
                    x,
                    y,
                    0,
                    (w, d, h),
                    plane="中" if r <= 3 else B,
                    role=role,
                    tint=(gen.uniform(0.7, 1.2), gen.uniform(0.72, 1.1), 0.95),
                )
                ob("roof", x, y, h, (w + 0.106, d + 0.133, 0.201), plane="中" if r <= 3 else B, parent=block)
    if n == 9:
        ang = [-127, 117, 68, -111, 151][j]
        for x, y, pl, seat in [(0, 0, "中", True), (1.26 if j == 2 else -1.05 * dep, 1, B, False)]:
            base = ob(
                "stool", x, y, 0, (0.437, 0.437, 0.412), ang, plane=pl, note="腰掛け" if seat else "空の腰掛け"
            )
            ob(
                "wood",
                x,
                y,
                0.412,
                (0.454, 0.454, 0.033),
                ang,
                plane=pl,
                role="着席点",
                parent=base,
                note="座板",
            )
        ob("body_sit", 0, 0, ang=ang, role=M, anchor=True)
        far_wall(3.08, 0.85, 2, 2.68)
        post(-1.58, 1.92, B)
    if n == 10:
        # The platform is the water surface. The three rocks stand on that datum.
        ob(
            "ridge",
            [-49, 24, 62, -55, 55][j],
            226,
            0,
            ([218, 101, 156, 234, 135][j], 72, [11, 6, 8.2, 14, 11][j]),
            plane=B,
            role=M,
            note="対岸の細い陸",
        )
        xx = [-10.67, -8.2, 12.8, 10.6, -14.81][j]
        ob(
            "boulder",
            xx,
            24.23,
            0,
            ([4.2, 3.6, 6.3, 3, 7.1][j], 3.36, [1.08, 0.544, 1.08, 0.886, 0.85][j]),
            [9, -6, 13, -7, 8][j],
            "中",
            tint=(0.31, 0.32, 0.36),
            note="波間の岩",
        )
        ob(
            "boulder",
            xx + (-4.5 if xx > 0 else 4.5),
            27.2,
            0,
            (1.36, 1.73, 0.343),
            11,
            "中",
            tint=(0.29, 0.31, 0.336),
        )
    if n == 11:
        far_wall(0.77, -0.21, 0.892, 1.49, 3.19, "lintel")
        ob("shadow", 0, 1.56, 0, (2.85, 0.35, 2.38), plane=B)
        for side in [-1, 1]:
            ob("shadow", -0.21 + side * 0.526, 1.2, 0, (0.162, 0.364, 1.86), plane=B)
        for side in [-1, 1]:
            ob(
                "lintel",
                -0.21 + side * 0.555,
                0.467,
                0,
                (0.214, 0.216, 1.543),
                plane=B,
                note="戸口の脇石",
                tint=(0.712, 0.691, 0.621),
            )
        ob(
            "lintel",
            -0.21,
            0.467,
            1.543,
            (1.41, 0.216, 0.245),
            plane=B,
            parent=len(o) - 2,
            note="入口のまぐさ石",
            tint=(0.871, 0.853, 0.832),
        )
        ob("wheel", 1.279, 0.33, 0, (0.301, 1.5, 1.5), 90, role=M)
        ob("jar", -0.94, -0.08, 0, ang=28, role=M, note="入口の外の水がめ")
        rock(-2.754, -0.23, 0.61, 3, B)
        ob("boulder", -1.75, -0.113, 0, (0.284, 0.301, 0.196), -16, plane=B)
        ob("boulder", 1.52, -0.132, 0, (0.309, 0.324, 0.16), 46, plane=B)
        ob("flask", -1.21, -0.215, 0, ang=44, plane="中")
    if n == 12:
        ob("ridge", -16, 115, 0, (243, 51, 6.6), plane=B)
        rock(4.7 * dep, 18, 1.44, 18, "中")
        rock(1.68 * dep, 17, 0.72, 51, "中")
    if n not in (1, 2, 4, 8, 10, 12):
        ob("ridge", 0, 110, 0, (276, 65, 14 if n != 5 else 9.66), plane=B)
    if n == 8:
        ob("ridge", 0, 105, 0, (242, 74, 27), plane=B)
    # A near screen anchored by a ground point at the left or right edge.
    if n not in (1, 3, 4) or n == 3 and j in (0, 2, 3):
        pick_near(n, j, cam, width, o, ob)
    rec = dict(
        variant="ABCDE"[j],
        camera=cam,
        light=light,
        objects=o,
        caster=caster,
        caption_xywh=[0, 0, 0.25, 1],
        five_seconds="固定。" + motion[n - 1],
    )
    if n == 1:
        rec["opening"] = {
            "move_index": t + 1,
            "base_m": [-0.155, -0.135, 0.738],
            "only_difference": "杯の中心だけが異なる",
        }
    # The extent includes camera and geometry. Keep a long fetch at sea and a short floor indoors.
    size = [24, 26] if n in [1, 2] else [458, 404] if n == 10 else [320, 300]
    center_y = 0 if n in [1, 2] else 77 if n == 10 else 47
    o[0].update(base_m=[0, center_y, -0.14], size_m=[*size, 0.14])
    if n == 8:
        rec["lit_order"] = [i for i, k in enumerate(o) if k["role"] == M][::-1][:3]
    if n == 12:
        rec["sky_role"] = "主役"
    return rec


def pick_near(n, j, cam, width, o, ob):
    f, r, u = frame(cam)
    dist = width * cam["lens_mm"] / 36
    left = [1, -1, -1, 1, 1][j] * (-1 if n in (7, 11) else 1)
    s = cam["eye"]
    for sign in [left, -left]:
        for k in [0.53, 0.43, 0.72, 0.365, 0.31, 0.62, 0.29, 0.24]:
            if n == 8 and k == 0.72:
                continue
            if n in [10, 12, 5]:
                kind = "boulder" if j % 2 == 0 or n == 10 else "tree"
            elif n == 11:
                kind = "boulder" if j != 3 else "tree"
            else:
                kind = ["column", "wall", "column", "wall", "wood"][j]
            w = width * k
            size = w * [0.174, 0.237, 0.254, 0.142, 0.184][j]
            pos = s + f * dist * k + r * w * (0.518 * sign)
            z = pos[2] + w * (0.3 if kind in ("column", "wall", "tree", "wood") else -0.104)
            z = max(z, 0.176 * w)
            if kind == "column":
                dims = V([size, size, max(z, 2.96)])
            elif kind in ["tree", "boulder"]:
                dims = V([size * 1.35, size, z])
            else:
                dims = V([size, size * 0.59, z])
            a = ob(kind, *pos[:2], 0, dims, -cam["azimuth_deg"], "手前", "縁", tint=(0.51, 0.53, 0.57))
            if all(space(t, o[a]) > 0.021 for t in o[1:-1]):
                return
            o.pop()
    raise ValueError((n, j, "edge"))
