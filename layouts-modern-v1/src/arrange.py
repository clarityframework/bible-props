"""Plan 12 groups of five photographs in SI, Z up. Only recalculate to edit."""

import json, math, sys
from pathlib import Path
import numpy as np
from mesh import spin, unit, ROOT
from math import sin, cos, pi, sqrt, asin, atan2

V = np.asarray
Z = V([0.0, 0.0, 1.0])
D = pi / 180
forms = json.loads((ROOT / "forms.json").read_text())
names = """夜の台所で開く聖書
病院の廊下の長椅子
式を終えた車内
引っ越し箱と祖母の本
学校の図書室の一冊
朝の車窓に浮かぶ顔
扉の外に立つ人
答えを待つ子
展示室の写本と人
雨の墓地
空席のままの夜の机
二世代の歩幅""".splitlines()
wants = """日々の食卓に一日の終わりの静けさが訪れる
長い椅子と廊下の先に待つ時間が続く
すぐには走り出せない人の沈黙
繰り返し開かれた本にふと手が止まる
大勢が読む本の中から一冊と出会う
流れる朝の景色と、動かずにいる自分が重なる
敷居までの数歩がとても遠い
子が見上げた後の言葉のない間
ガラス一枚を隔てて昔の手仕事に向き合う
雨の中、供えた花だけが色を留める
使った物だけが机に残る夜の静けさ
歩幅の違う二人が道を一緒に進む""".splitlines()
motions = """指が頁の端で止まり、上体がひと呼吸分だけ前へ傾く。
奥の戸の下を通る人影が、長椅子の端を一度かすめる。
ハンドルの手前で組んだ両手をゆっくり下ろし、肩が沈む。
段ボールの蓋が少し戻り、本の背に沿って影がずれる。
卓上の紙の角が一度だけ上がり、本にかかる光が残る。
窓の外の柱が片側へ流れ、窓の内側に映る顔は動かない。
戸に向く肩がわずかに動き、一方の靴に重心を移す。
子が顔を上げたまま待ち、親は答えかけて一度目を落とす。
立ち止まった人がガラスの前で少し首を傾げる。
斜めの雨が降り続き、花の先から一粒落ちて水面が揺れる。
消えた画面の縁を外の光が一度なぞり、椅子は動かない。
二人が三歩進み、一人が隣の足取りに少し歩幅を合わせる。""".splitlines()
phase = "kitchen corridor after packing library train threshold question exhibit rain overtime path".split()
eras = ["modern"] * 12
hours = "night day dusk day day day dusk day day day night dusk".split()
terms = dict(
    herb="香草の鉢",
    cutcar="屋根を外した乗用車",
    walker="セーターの人",
    elder="年長の人",
    young="若い人",
    guest="黒い上着の人",
    pupil="子ども",
    reader="椅子に腰掛けた人",
    driver="手を重ねる運転者",
    rider="マフラーの乗客",
    bible="開いた聖書",
    cup="マグカップ",
    desk="木のテーブル",
    counter="調理台と流し",
    car="窓と車内を備えた乗用車",
    bouquet="白い花と花器",
    bench="長椅子",
    marker="墓石",
    rack="学校の書棚",
    screen="消したモニター",
    keyboard="キーボード",
    flowers="花瓶",
    bag="布のかばん",
    book="見開きの写本",
    pine="針葉樹",
    grass="草",
    inkpot="墨入れ",
    chair="椅子",
)
sunstyles = ["横・西", "後ろ・北西", "頭上", "後ろ・北東", "横・東"]
dirs = [
    [-0.912, -0.58, 0.367],
    [-0.55, 1, 0.326],
    [0.23, 0.33, 1.0],
    [0.67, 1.0, 0.623],
    [1, -0.51, 0.479],
]
colors = dict(
    wall=[0.497, 0.552, 0.572],
    floor=[0.195, 0.216, 0.222],
    pillar=[0.221, 0.261, 0.268],
    timber=[0.163, 0.075, 0.032],
    slab=[0.322, 0.336, 0.35],
    chrome=[0.465, 0.512, 0.567],
    teal=[0.035, 0.211, 0.24],
    cloth=[0.079, 0.138, 0.206],
    lamp=[1, 0.744, 0.354],
    ink=[0.021, 0.028, 0.033],
    glass=[0.058, 0.096, 0.117],
    paint=[0.871, 0.893, 0.877],
    paper=[0.854, 0.789, 0.663],
    card=[0.448, 0.265, 0.142],
    foil=[0.808, 0.437, 0.086],
    brick=[0.35, 0.116, 0.062],
    cross=[0.764, 0.458, 0.116],
    slate=[0.073, 0.128, 0.171],
    leaf=[0.154, 0.245, 0.074],
    tome=[0.497, 0.065, 0.037],
    rib=[0.501, 0.035, 0.021],
    earth=[0.137, 0.185, 0.068],
    city=[0.163, 0.218, 0.257],
    panel=[0.071, 0.135, 0.12],
    spine=[0.23, 0.052, 0.023],
    stripe=[0.982, 0.611, 0.118],
    asphalt=[0.078, 0.098, 0.127],
    awning=[0.04, 0.102, 0.113],
)
terms.update(
    dict(
        zip(
            colors,
            "壁 床 角柱 木板 石板 金属の枠 青緑の腰板 布張り 光源 黒い枠 窓ガラス 白い枠 紙 段ボール 金具 れんが 十字架 石材 葉 本 しおり 土 遠い建物 扉 背表紙 黄線 舗装 ひさし".split(),
            strict=True,
        )
    )
)
words = ["膝", "腰", "目", "上階", "俯瞰"]
indoor = (0, 1, 2, 3, 4, 5, 7, 8, 10)
poses = dict(
    walker="standing",
    guest="standing",
    raincoat="standing",
    elder="walking",
    young="walking",
    pupil="standing",
    reader="seated",
    driver="seated",
    rider="seated",
)
terms["raincoat"] = "雨具の人"


def vec(a):
    return [round(float(z), 6) for z in a]


def axis(yaw):
    return V([sin(yaw * D), cos(yaw * D), 0])


def turn(x, y, yaw):
    return (spin(yaw * D) @ V([x, y, 0]))[:2]


def plan_cam(target, elev, lens, bearing, span, u, v):
    # Solve the spherical camera orientation for a desired position on the gate.
    h = target[2] - elev
    dist = max(span * lens / 36, abs(h) * 1.19)
    eye = target - axis(bearing) * sqrt(dist * dist - h * h) - Z * h
    du, dv, fl = u - 0.5, (0.5 - v) * 9 / 16, lens / 36
    alpha = asin(
        np.clip(h / dist * sqrt(1 + du * du / (fl * fl + dv * dv)), -0.99, 0.99)
    ) - atan2(dv, fl)
    a = bearing * D - atan2(du, fl * cos(alpha) - dv * sin(alpha))
    forward = V([sin(a) * cos(alpha), cos(a) * cos(alpha), sin(alpha)])
    right = unit(np.cross(forward, Z))
    up = unit(np.cross(right, forward))
    assert right[0] > 0
    cam = dict(
        eye=vec(eye),
        look=vec(eye + forward * dist),
        forward=vec(forward),
        up=vec(up),
        height_m=elev,
        lens_mm=lens,
        gate_mm=36,
        frame=[16, 9],
        hold=True,
    )
    return cam, eye, forward, right, up


class Design:
    def __init__(self, i, j, finish=False):
        self.i = i
        self.j = j
        self.finish = finish
        self.objs = []
        self.fx = []
        self.sources = []
        self.casters = []
        self.main = []
        self.xid = f"{i + 1:02d}{'abcde'[j]}"
        k = (j + i * 2) % 5
        self.height = [0.446, 0.954, 1.574, 3.26, 5.91][k]
        self.lens = [24, 35, 50, 85][(j + i * 3 + int(j == 4)) % 4]
        self.bin = k
        self.sunidx = (k + (i // 2) * 2 + i % 2) % 5
        self.sun = unit(V(dirs[self.sunidx]))
        self.key = [1.841, 2.11, 1.36, 1.591, 2.05][j]
        self.key *= 1.846
        self.fill = 0.186
        self.haze = 0.0019
        self.hue = [1.0, 0.774, 0.523]
        if hours[i] == "dusk":
            self.key = 3.539
            self.fill = 0.162
            self.hue = [1.0, 0.642, 0.281]
        if hours[i] == "night":
            self.key = 0.183
            self.fill = 0.08
            self.hue = [0.378, 0.545, 1.0]
        self.exposure = 1.0
        self.sign = -1 if ((j + i) % 2 == 0) else 1
        self.yaw = [-24, 9, 26, -7, 18][j]
        self.bg = [1.31, 1.05, 0.88, 1.2, 0.972][j]
        self.plan = phase[i]
        self.adjust = {}
        self.check = [-4.768, -5.695, 0]
        self.hill = []

    def item(
        self,
        k,
        role,
        xy,
        yaw=0,
        size=None,
        scale=1,
        z=0,
        zone="middle",
        hero=False,
        shadow=False,
        base="ground",
        tint=None,
    ):
        if k in forms:
            shape = forms[k]
            sz = V(shape["size"]) * scale
        else:
            sz = V(size)
        pos = V([*xy, z])
        name = "o%03d" % len(self.objs)
        m = dict(
            id=name,
            kind=k,
            word=terms[k],
            role=role,
            at_m=vec(pos),
            yaw_deg=round(float(yaw), 4),
            size_m=vec(sz),
            layer=zone,
            support=base,
            casts=True,
        )
        if tint is not None:
            m["tint"] = vec(tint)
        if k in forms:
            m["scale"] = round(float(scale), 6)
        if k in poses:
            m["stature_m"] = round(
                scale * (1.27 if k == "pupil" else (1.30 if k == "raincoat" else 1.7)),
                5,
            )
            m["pose"] = poses[k]
        if hero:
            self.main.append(name)
        if shadow:
            self.casters.append(name)
        self.objs.append(m)
        return m

    def box(self, k, role, x, y, w, d, h, z=0, zone="middle", **kwargs):
        return self.item(k, role, [x, y], size=[w, d, h], z=z, zone=zone, **kwargs)

    def light(
        self,
        p,
        w,
        parent,
        kind="oil",
        size=0.051,
        col=(1, 0.378, 0.082),
        fx=True,
        wind=0.0,
    ):
        name = parent["id"]
        if fx:
            self.fx.append(
                dict(type=kind, root=vec(p), height=size, from_id=name, lean=wind)
            )
        center = V(p) + Z * size * 0.46
        self.sources.append(
            dict(
                at_m=vec(center),
                height_m=round(float(center[2]), 6),
                color=vec(col),
                power=round(w, 6),
                from_id=name,
                direction="radial",
            )
        )

    def cam(self, p, span, u=None, v=None, yaw=None, scale=1):
        i, j = self.i, self.j
        if u is None:
            u = (
                [0.346, 0.634, 0.311, 0.681, 0.364][j]
                if i % 2 == 0
                else [0.66, 0.334, 0.677, 0.344, 0.618][j]
            )
        if v is None:
            v = [0.492, 0.597, 0.432, 0.607, 0.492][j]
        if yaw is not None:
            self.yaw = yaw
        self.focus = V(p, dtype=float)
        self.camera, self.eye, self.fwd, self.right, self.up = plan_cam(
            self.focus, self.height, self.lens, self.yaw, span * scale, u, v
        )
        self.camera.update(height_band=words[self.bin], focus_m=vec(p), focus_uv=[u, v])
        self.letter = "right" if u < 0.5 else "left"
        self.span = span

    def ray(self, u, v):
        return (
            self.fwd * (self.lens / 36)
            + self.right * (u - 0.5)
            + self.up * ((0.5 - v) * 9 / 16)
        )

    def near(self, k="pillar", fraction=0.181, side=None, dist=0.46, height=0.9):
        # Place a distinct near object on the focal side of the frame.
        s = side or (-1 if self.letter == "right" else 1)
        f = 0.5 + s * (0.5 - fraction * 0.41)
        r = self.ray(f, 0.5)
        depth = float((self.focus - self.eye) @ self.fwd) * dist
        mid = self.eye + r * depth / (r @ self.fwd)
        width = depth * 36 / self.lens
        if k in ("pillar", "wall", "timber"):
            w = max(0.084, width * fraction)
            length = min(w * 0.96, 0.45)
            high = max(0.46, float(mid[2] + height * width * 0.45))
            return self.box(
                k,
                "視野の端を切る近景",
                mid[0],
                mid[1],
                w,
                length,
                high,
                zone="front",
                shadow=True,
                yaw=-self.yaw,
            )
        if k in forms:
            base = V(forms[k]["size"])
            return self.item(
                k,
                "視野を縁取る近景",
                mid[:2],
                (j := self.j) * 27,
                scale=min(1.75, max(0.3, width * fraction / base[0])),
                zone="front",
                shadow=True,
            )

    def ground(self):
        self.box(
            "floor",
            "床面" if self.i in indoor else "地面",
            0,
            4,
            90,
            86,
            0.23,
            z=-0.23,
            zone="middle",
            base="datum",
            tint=[0.155, 0.131, 0.096] if self.i not in indoor else None,
        )

    def export(self):
        i, j = self.i, self.j
        light = dict(
            key_to_source=vec(unit(self.sun)),
            direction=getattr(self, "direction", sunstyles[self.sunidx]),
            elevation_deg=round(math.degrees(asin(unit(self.sun)[2])), 5),
            key_rgb=self.hue,
            key=self.key,
            fill=self.fill,
            ratio_key_fill=round(self.key / self.fill, 4),
            locals=self.sources,
            extinction=self.haze,
            exposure=self.exposure,
        )
        return dict(
            id=self.xid,
            world=eras[i],
            hour=hours[i],
            scene=phase[i],
            ja=names[i],
            intent=wants[i],
            camera=self.camera,
            light=light,
            objects=self.objs,
            emitters=self.fx,
            hero=self.main,
            shadow_casters=self.casters,
            title_safe=[0.75 if self.letter == "right" else 0, 0, 0.25, 1],
            hold_s=5,
            motion=motions[i],
            sky=self.bg,
            hill=self.hill,
            check_stand=self.check,
        )

    def wall(self, y=3, h=7):
        return self.box("wall", "陰を受ける壁", 0, y + 0.16, 48, 0.32, h, zone="back")


def led(a, p, w, support, shade=(1, 0.55, 0.229)):
    a.light(p, w, support, col=shade, fx=False)


def prop(a, b, k, role, x, y, w=None, d=None, h=None, offset=0, rot=0, **etc):
    # Coordinates are relative to the top of the support.
    xy = V(b["at_m"][:2]) + turn(x, y, b["yaw_deg"])
    z = b["at_m"][2] + b["size_m"][2] + 0.000043 + offset
    return a.item(
        k,
        role,
        xy,
        b["yaw_deg"] + rot,
        size=[w, d, h],
        z=z,
        base=b["id"] if not offset else "wall",
        **etc,
    )


def edge(a, dist=0.298, side=None, wide=None):
    front = a.near(
        ["pillar", "timber", "wall", "pillar", "timber"][a.j],
        wide or [0.123, 0.101, 0.119, 0.146, 0.082][a.j],
        side,
        dist,
        1.25,
    )
    front["role"] = [
        "戸口の手前の柱",
        "視野を切る木の端",
        "手前の壁の端",
        "通り抜けた柱",
        "画面端の木枠",
    ][a.j]
    if a.i in (2, 5):
        front.update(tint=[0.024, 0.038, 0.056], role="手前の車両の窓枠")
    if a.i in (9, 11):
        front["role"] = "手前の柵の支柱"
    if a.i == 2:
        front["role"] = "駐車区画の手前の柱"
    return front


def street(a, y=12, n=11):
    for k in range(n):
        a.box(
            "city",
            "窓の遠い建物",
            (k - (n - 1) * 0.5) * 3.779,
            y + 0.841 * math.sin(k),
            3.507,
            1.064,
            2.88 + 5.434 * (0.5 + 0.5 * sin(k * 21 + 1)),
            zone="back",
            shadow=k == 5,
        )


def room(a, y=4.15, width=2.42, x=None, sill=0.775, top=3.102, tone=None):
    if x is None:
        x = (
            y * a.sun[0] / a.sun[1]
            if a.sunidx in (1, 3)
            else [1.272, -1.481, 1.096, -1.557, 1.851][a.j]
        )
    suffix = {"tint": tone or [0.398, 0.448, 0.425], "zone": "back", "shadow": True}
    for s in [-1, 1]:
        a.box(
            "wall",
            "開口のわきの壁",
            x + s * (width * 0.5 + 13),
            y + 0.168,
            26,
            0.336,
            11,
            **suffix,
        )
    b = a.box("wall", "開口の下の壁", x, y + 0.168, width, 0.336, sill, **suffix)
    a.box(
        "wall",
        "窓の上の壁",
        x,
        y + 0.168,
        width,
        0.336,
        11 - top,
        z=top,
        base="wall",
        **suffix,
    )
    for t in [-0.49, -0.224, 0.185, 0.49]:
        a.box(
            "ink",
            "窓から伸びる桟影",
            x + width * t,
            y + 0.041,
            0.038,
            0.082,
            top - sill,
            z=sill,
            base=b["id"],
            shadow=True,
            zone="back",
        )
    for s in [-1, 1]:
        a.box(
            "pillar",
            "奥の壁の見切り",
            x + s * (width * 0.5 + 1.498),
            y - 0.108,
            0.181,
            0.216,
            5.614,
            zone="back",
            shadow=True,
        )
    if a.sunidx in (0, 4):
        # The side opening is behind the camera. Both piers cast shadows.
        sun = unit(a.sun[:2])
        bar = V([-sun[1], sun[0]])
        for s in [-1, 1]:
            a.item(
                "pillar",
                "横から差す光の両脇",
                sun * 8.399
                + bar * s * (1.719 + [0.71, 0.862, 0.62, 0.345, 0.594][a.j]),
                math.degrees(atan2(bar[1], bar[0])),
                size=[3.438, 0.24, 8.5],
                zone="back",
                shadow=True,
            )
    return b


def sit(a, k, xy, face):
    actor = a.item(k, terms[k], xy, face, hero=True, shadow=True)

    def local(kind, role, x, y, w, d, h, z=0, base="ground"):
        return a.item(
            kind,
            role,
            V(xy) + turn(x, y, face),
            face,
            size=[w, d, h],
            z=z,
            base=base,
            shadow=True,
        )

    leg = local(
        "chrome" if k == "rider" else "timber",
        "椅子の脚",
        0,
        0.031,
        0.367,
        0.297,
        0.3734,
    )
    seat = local("cloth", "座面の前縁", 0, 0.023, 0.517, 0.408, 0.07212, 0.3734, "wall")
    local("cloth", "肩の後ろの背", 0, 0.202, 0.503, 0.041, 0.534, 0.44552, seat["id"])
    return actor


def kitchen(a, j):
    room(a, 3.003, 2.748, x=0.163, sill=1.007, top=2.324, tone=[0.371, 0.443, 0.458])
    street(a)
    a.item("counter", "奥の流し台とやかん", [0.0, 2.531], zone="back", shadow=True)
    shelf = a.box(
        "teal", "流しの横の台", -1.823, 2.474, 0.617, 0.717, 1.05, zone="back"
    )
    prop(a, shelf, "herb", "窓辺の香草", 0, 0, zone="back")
    t = a.item("desk", "食卓", [0, 0], shadow=True)
    sit(a, "reader", [0, 0.773], 0)
    prop(a, t, "bible", "開いた頁としおり", 0.0, 0.008, hero=True, shadow=True)
    prop(
        a,
        t,
        "cup",
        "冷めたお茶",
        -0.419 if a.finish else -0.359,
        -0.154,
        rot=15,
        shadow=True,
    )
    s = [-1, 1, 1, -1, -1][j]
    stem = prop(
        a,
        t,
        "chrome",
        "手元灯の支え",
        s * (0.493 if a.finish else 0.598),
        0.126,
        0.018,
        0.017,
        0.471,
    )
    pane = prop(
        a, stem, "lamp", "卓上ランプ", 0, -0.023, 0.18, 0.171, 0.119, hero=False
    )
    pane["support"] = "wall"
    led(a, [s * (0.381 if a.finish else 0.499), 0.099, 1.196], 0.837, pane)
    a.cam(
        [0, 0, 0.972],
        [3.253, 2.664, 3.187, 2.791 if a.finish else 2.918, 4.044][j],
        u=[0.417, 0.632, 0.384, 0.632, 0.432][j],
        v=[0.56, 0.569, 0.539, 0.527, 0.498][j],
        yaw=[-31, 15, 43, -24, -9][j],
    )
    edge(a)


def corridor(a, j):
    # The far wall continues into a bright return at the end of the hall.
    a.key *= 0.641
    a.fill = 0.273
    a.hue = [0.873, 0.974, 1.0]
    phi = [-24, 19, 2, 44, -18][j]
    a.item("bench", "待っていた人が去ったベンチ", [0, 0], phi, shadow=True, hero=True)
    a.item(
        "bag",
        "取り残した布鞄",
        turn(1.157 if a.finish else 0.816, -0.492, phi),
        phi - 15,
        shadow=True,
    )
    for s in (-1, 1):
        a.box(
            "wall",
            "廊下を延ばす壁",
            s * 2.716,
            7.769,
            0.232,
            16.412,
            7.624,
            zone="back",
            shadow=True,
        )
        for k in range(5):
            y = 0.825 + 2.714 * k
            a.box(
                "teal",
                "診察室の開き戸",
                s * 2.562,
                y,
                0.076,
                1.127,
                2.117,
                zone="back",
                shadow=True,
            )
            a.box(
                "paint",
                "小さい窓",
                s * 2.519,
                y,
                0.01,
                0.438,
                0.588,
                z=1.276,
                base="wall",
                zone="back",
            )
            a.box(
                "chrome",
                "縦の取手",
                s * 2.482,
                y + 0.387,
                0.084,
                0.042,
                0.344,
                z=0.888,
                base="wall",
                zone="back",
            )
            a.box(
                "teal",
                "壁沿いの手すり",
                s * 2.542,
                y + 1.358,
                0.116,
                1.533,
                0.108,
                z=0.862,
                base="wall",
                zone="back",
            )
            a.box(
                "lamp",
                "廊下の白い灯",
                s * 2.526,
                y + 1.363,
                0.148,
                0.404,
                0.16,
                z=2.348,
                base="wall",
                zone="back",
            )
    a.box("wall", "病院の廊下の突き当たり", 0, 16.273, 36, 0.51, 10, zone="back")
    a.box("teal", "奥の両開き戸", 0, 15.96, 2.161, 0.116, 2.27, zone="back")
    for n in range(3):
        parent = a.objs[3 + 5 + 10 * n]
        led(a, [-2.17, 2.188 + n * 5.428, 2.37], 2.77, parent, [0.598, 0.939, 1.0])
    # Wall signs are small, unlettered tabs. Give the waiting area a safe handrail.
    if a.finish:
        led(a, [0.851, 7.831, 2.824], 4.3, a.objs[16], [0.574, 0.931, 1.0])
        for s in [-1, 1]:
            a.box(
                "chrome",
                "廊下の縁に沿う金属の幅木",
                s * 2.49,
                7.425,
                0.034,
                15.612,
                0.102,
                zone="back",
            )
    a.cam(
        [0, -0.09, 0.586],
        [4.188, 4.564, 4.812, 4.913, 4.587][j],
        u=[0.573, 0.433, 0.61, 0.403, 0.53][j],
        v=[0.604, 0.508, 0.485, 0.636, 0.601][j],
        yaw=[-5, 25, -14, 3, 10][j],
    )
    edge(a, dist=0.242)


def sedan(a, j):
    a.hue = [1, 0.701, 0.385]
    a.fill = 0.275
    cabin = a.item(
        "cutcar" if j == 0 else "car", "手前の窓枠と運転席", [0, 0], shadow=True
    )
    a.item(
        "driver",
        "手を重ねて座る人",
        [0.383, -0.001],
        z=0.24369,
        base="contact",
        hero=True,
        shadow=True,
    )
    a.item(
        "bouquet",
        "助手席に残る花",
        [-0.383, -0.068],
        z=0.50719,
        scale=0.907,
        base="contact",
        shadow=True,
        hero=True,
    )
    led(
        a,
        [0.007, -0.295, 1.087],
        0.213 if a.finish else 0.146,
        cabin,
        [1, 0.642, 0.377],
    )
    for s in [-1, 1]:
        a.box("paint", "駐車区画の側線", s * 1.26, 0, 0.085, 5.329, 0.003, zone="back")
    street(a, 7.561)
    a.box("brick", "式場の門", -2.56, 4.258, 2.582, 0.355, 3.922, zone="back")
    # The small white memorial programme has one black band.
    fold = a.box(
        "paper",
        "式を終えた後の二つ折り",
        -0.38,
        -0.909,
        0.186,
        0.103,
        0.007,
        z=0.86222,
        base="contact",
        hero=True,
    )
    prop(a, fold, "ink", "細い黒い帯", -0.056, 0, 0.031, 0.102, 0.001)
    a.cam(
        [0.219, -0.048, 1.044],
        [3.521, 2.437, 4.286, 3.091, 3.755][j],
        u=[0.422, 0.582, 0.422, 0.595, 0.426][j],
        v=[0.486, 0.538, 0.483, 0.562, 0.485][j],
        yaw=[34, 68, -69, 19, -66][j],
    )
    edge(a, dist=0.188 if j == 2 else 0.149, wide=0.066)


def carton(a, x, y, w, d, h, phi=0, opened=False):
    k = a.item(
        "card",
        "箱の底" if opened else "畳んで閉じた箱",
        [x, y],
        phi,
        size=[w, d, 0.013 if opened else h],
        shadow=True,
        zone="middle" if opened else "back",
    )
    if opened:
        for s in (-1, 1):
            prop(
                a,
                k,
                "card",
                "箱の長辺",
                0,
                s * (d * 0.5 - 0.005),
                w,
                0.01,
                h,
                shadow=True,
            )
            prop(
                a,
                k,
                "card",
                "箱の短辺",
                s * (w * 0.5 - 0.005),
                0,
                0.01,
                d - 0.02015,
                h,
                shadow=True,
            )
        return k
    prop(a, k, "paper", "ふたのテープ", 0, 0, 0.065, d - 0.008, 0.001, zone="back")


def packing(a, j):
    room(a, 3.746, 2.425)
    phi = [21, -11 if a.finish else -29, 8, -42, 13][j]
    for k, (x, y) in enumerate([(-1.172, 1.265), (0.671, 1.576), (1.242, 0.762)]):
        carton(a, x, y, 0.584, 0.47, 0.28 + 0.115 * k, phi=k * 18)
    a.item("bag", "包みを運ぶかばん", [-0.688, 0.248], -17, zone="back", shadow=True)
    pack = carton(a, 0, 0, 0.638, 0.463, 0.266, phi, True)
    old = prop(a, pack, "cloth", "本を包んだ服", 0, 0, 0.593, 0.424, 0.211)
    b = prop(
        a,
        old,
        "tome",
        "角が擦れた布表紙",
        -0.057,
        0,
        0.273,
        0.345,
        0.071,
        rot=6,
        shadow=True,
        hero=True,
    )
    prop(a, b, "rib", "色あせたしおり紐", 0.081, 0.005, 0.016, 0.333, 0.002, hero=True)
    prop(
        a,
        old,
        "spine",
        "隣に詰めた小さな箱",
        0.201,
        -0.022,
        0.146,
        0.292,
        0.055,
        rot=2,
        shadow=True,
        tint=[0.066, 0.061, 0.044],
    )
    a.cam(
        [0, 0, 0.267],
        [2.816, 1.524, 1.758, 4.026, 1.372][j],
        u=0.444 if a.finish else None,
        yaw=[38, -9, 18, -31, 16][j],
    )
    edge(a, dist=0.241, wide=0.08)


def library(a, j):
    a.item("rack", "壁いっぱいの図書棚", [0, 3.22], zone="back", shadow=True)
    room(a, 5.13, 3.54, x=-1.083)
    a.fill = 0.32
    t = a.item("desk", "閲覧席", [0, 0], [13, -14, 24, 37, -17][j], shadow=True)
    if j == 2:
        a.objs.pop()
        a.casters.pop()
        t = a.box("timber", "低い展示台", 0, 0, 1.43, 0.764, 0.131, yaw=24, shadow=True)
    q = prop(
        a,
        t,
        "tome",
        "返却された一冊",
        0.042,
        -0.074,
        0.204,
        0.306,
        0.047,
        rot=14,
        hero=True,
        shadow=True,
        tint=[0.068, 0.276, 0.321],
    )
    prop(a, q, "paper", "背に近い小さな票", -0.066, -0.1, 0.049, 0.036, 0.0006)
    prop(a, t, "paper", "貸出の用紙", -0.311, 0.085, 0.193, 0.138, 0.002, rot=22)
    a.item(
        "chair",
        "引いた椅子",
        turn(-0.149, 0.923, t["yaw_deg"]),
        t["yaw_deg"] - 8,
        zone="back",
    )
    if a.finish:
        base = prop(a, t, "chrome", "小さな読書灯", -0.593, 0.201, 0.029, 0.038, 0.34)
        hat = prop(a, base, "teal", "緑色のシェード", 0.062, 0, 0.243, 0.161, 0.072)
        hat["support"] = "wall"
        led(a, V(hat["at_m"]) + [0.123, -0.069, -0.039], 0.687, hat, [1, 0.78, 0.466])
        a.fill = 0.176
    a.cam(
        [0, 0, t["size_m"][2] + 0.058],
        [2.28, 2.644, 1.895, 2.372, 2.163][j],
        yaw=[17, -23, 33, 51, -1][j],
    )
    edge(a)


def train(a, j):
    # The passenger faces the side of the carriage. Reflection is computed
    # by tracing rays at the window, never by duplicating the rider.
    s = 1 if j in [0, 3] else -1
    sit(a, "rider", [0, 0], 180 + s * [22, 53, 24, 38, 31][j])
    b = a.box(
        "teal", "窓の下の腰板", 0, 1.084, 17, 0.161, 0.74, shadow=True, zone="back"
    )
    a.box(
        "glass",
        "乗客の顔を映す窓",
        0,
        1.025,
        16.87,
        0.009,
        1.471,
        z=0.74,
        base=b["id"],
        zone="back",
        hero=True,
    )
    for k in range(-3, 4):
        a.box(
            "ink",
            "窓の縦線",
            k * 2.294 + 0.38 * s,
            1.08,
            0.064,
            0.065,
            1.686,
            z=0.74,
            base=b["id"],
            zone="back",
            shadow=True,
        )
    a.box(
        "teal",
        "窓上の帯",
        0,
        1.08,
        16.856,
        0.069,
        0.334,
        z=2.426,
        base="wall",
        zone="back",
    )
    for k in [-1, 1]:
        a.item("bench", "隣の空席", [k * 1.938, 0.318], 180, zone="back", shadow=True)
    street(a, 8.52)
    a.box("stripe", "遠くの線路の縁", 0, 3.267, 36, 0.172, 0.436, zone="back")
    if a.finish:
        a.bg = 0.62
        a.fill = 0.437
        a.key *= 0.73
    a.cam(
        [0, 0.918, 1.201],
        [3.154, 3.496, 2.914, 3.101, 4.946][j],
        u=[0.381, 0.643, 0.503, 0.523, 0.577][j],
        v=[0.547, 0.559, 0.536, 0.556, 0.54][j],
        yaw=[24, -32, -31, 31, -14][j],
    )
    edge(a, dist=0.246, wide=0.106)


def threshold(a, j):
    # A recessed doorway, a cross above it and an empty strip of paving.
    a.objs[0]["tint"] = [0.247, 0.243, 0.212]
    wall = a.box(
        "brick", "奥の礼拝堂", 0, 5.671, 11, 0.874, 6.441, zone="back", shadow=True
    )
    for s in (-1, 1):
        a.box(
            "pillar",
            "庇を支える柱",
            s * 1.487,
            3.854,
            0.279,
            0.282,
            2.873,
            zone="back",
            shadow=True,
        )
        a.box(
            "panel", "厚い両開きの戸", s * 0.524, 5.177, 1.039, 0.114, 2.38, zone="back"
        )
        a.box(
            "foil",
            "戸の取手",
            s * 0.09,
            5.088,
            0.034,
            0.064,
            0.491,
            z=0.882,
            base="wall",
            zone="back",
        )
        a.box(
            "paint",
            "戸を囲む縁",
            s * 1.111,
            5.156,
            0.13,
            0.156,
            2.38,
            zone="back",
            shadow=True,
        )
        a.box(
            "slate",
            "控え壁",
            s * 3.58,
            5.021,
            0.52,
            0.426,
            5.21,
            zone="back",
            shadow=True,
        )
        a.item(
            "pine",
            "両側の針葉樹",
            [s * 4.925, 3.539],
            0,
            scale=0.385,
            zone="back",
            shadow=True,
        )
    a.box(
        "awning",
        "入口に落ちる深い影",
        0,
        4.438,
        3.547,
        1.591,
        0.167,
        z=2.873,
        base="wall",
        zone="back",
        shadow=True,
    )
    a.box(
        "cross",
        "十字の縦木",
        0,
        5.137,
        0.18,
        0.194,
        1.871,
        z=3.361,
        base="wall",
        zone="back",
    )
    for s in [-1, 1]:
        a.box(
            "cross",
            "十字の横木",
            s * 0.379,
            5.137,
            0.578,
            0.194,
            0.164,
            z=4.538,
            base="wall",
            zone="back",
        )
    band = a.box("lamp", "戸の下の光", 0, 5.095, 2.073, 0.045, 0.021, zone="back")
    led(a, [0, 4.981, 0.166], 0.326, band)
    x = [-1.214, 1.739, -0.644, 1.779, -1.16][j]
    y = [0.34, -0.825, 0.441, 0.885, 0.269][j]
    if a.finish:
        a.sun = unit(V([-0.195, -1.0, 0.381]))
        a.direction = "正面・南南西"
    a.item(
        "guest",
        "入り口で足を止める人",
        [x, y],
        180 + math.degrees(atan2(x, 5 - y)),
        hero=True,
        shadow=True,
    )
    a.cam(
        [x, y, 1.941 if j == 2 else 1.322],
        [5.309, 5.961, 8.272, 4.632, 5.084][j],
        v=[0.535, 0.519, 0.634, 0.578, 0.548][j],
        yaw=[11, -22, -19, -36, 16][j],
    )
    edge(a, dist=0.262, wide=0.154)


def question(a, j):
    room(a, 4.948, width=2.087, top=2.975)
    phi = [19, -14, 26, -28, 11][j]
    s = [-1, 1, -1, -1, 1][j]
    p = turn(0.662 * s, 0.024, phi)
    c = turn(-0.531 * s, -0.264, phi)
    a.fill = 0.318
    a.item("walker", "答えかけて止まる親", p, phi - s * 74, hero=True, shadow=True)
    a.item("pupil", "見上げる子", c, phi + s * 108, hero=True, shadow=True)
    t = a.item("desk", "二人の後ろの机", [1.362, 2.46], -7, zone="back", shadow=True)
    prop(a, t, "cup", "飲みかけのカップ", -0.457, -0.135, zone="back")
    prop(a, t, "flowers", "小さな花", 0.346, 0.116, zone="back")
    a.item("bag", "帰宅したばかりの鞄", [-1.416, 1.152], 27, zone="back", shadow=True)
    a.cam(
        [*c, 1.146],
        [4.926, 3.61, 3.917, 3.695, 4.006][j],
        u=[0.658, 0.342, 0.735, 0.652, 0.31][j],
        v=[0.495, 0.531, 0.518, 0.535, 0.497][j],
        yaw=[28, -38, -4, 13, 7][j],
    )
    edge(a)


def exhibit(a, j):
    a.wall(4.667)
    a.hue = [0.605, 0.715, 0.928]
    a.key = 0.182 if a.finish else 0.441
    a.fill = 0.113
    # Three neighbouring vitrines. Each lid is a thin solid glass slab.
    for k in [-1, 1]:
        a.box(
            "slate",
            "隣の展示ケース",
            k * 2.65,
            2.351,
            1.12,
            0.646,
            0.794,
            zone="back",
            shadow=True,
        )
        a.box(
            "paper",
            "壁の展示札",
            k * 2.491,
            4.649,
            0.925,
            0.036,
            0.413,
            z=1.438,
            zone="back",
            base="wall",
        )
    s = [1, -1, 1, -1, -1][j]
    stand = a.box(
        "slate",
        "展示台",
        0,
        0,
        1.31,
        0.883,
        0.761 if a.height > 0.98 else 0.516,
        shadow=True,
    )
    prop(
        a,
        stand,
        "book",
        "展示された古い写本",
        0,
        0,
        rot=7,
        scale=1.392,
        hero=True,
        shadow=True,
    )
    prop(a, stand, "paper", "傍らの説明札", 0.435, 0.074, 0.191, 0.129, 0.012, rot=-6)
    for u in [-1, 1]:
        for v in [-1, 1]:
            prop(
                a,
                stand,
                "chrome",
                "ケースの角",
                u * 0.621,
                v * 0.41,
                0.024,
                0.024,
                0.244,
                shadow=True,
            )
    glass = prop(
        a, stand, "glass", "展示台を覆うガラス", 0, 0, 1.302, 0.88, 0.008, offset=0.244
    )
    led(a, [0.247, -0.244, 1.688], 1.418, stand, [1, 0.724, 0.341])
    a.item(
        "guest" if j % 2 else "walker",
        "ガラスから距離を取る人",
        [1.028 * s, 0.418],
        -s * 68,
        hero=True,
        shadow=True,
    )
    a.cam(
        [0, 0, 0.978 if a.height > 0.98 else 0.67],
        [3.586, 3.768, 3.316, 3.628, 3.426][j],
        u=[0.35, 0.664, 0.364, 0.605, 0.678][j],
        v=[0.536, 0.614, 0.551, 0.562, 0.552][j],
        yaw=[-17, 38, 13, 21, -17][j],
    )
    edge(a, dist=0.218)


def rain(a, j):
    a.objs[0]["tint"] = [0.068, 0.101, 0.097]
    a.hue = [0.821, 0.925, 1]
    a.key = 1.36
    a.fill = 0.34
    a.haze = 0.014
    a.bg = 0.563
    for k in range(3):
        for m in range(-3, 4):
            x = 1.662 * m + 0.44 * (k % 2)
            y = 2.161 * k + 0.052 * sin(m)
            main = m == 0 and k == 0
            a.item(
                "marker",
                "花を手向けた墓" if main else "奥へ続く墓石",
                [x, y],
                2 * m + 3 * k,
                scale=0.779 + 0.159 * sin(4 * m + 1.8 * k),
                hero=main,
                shadow=main or m == 1,
                zone="middle" if main else "back",
            )
    for n in range(6):
        a.item(
            "pine",
            "雨に暗くなる針葉樹",
            [(n - 2.5) * 2.75, 6.628 + 0.974 * cos(n)],
            n * 45,
            scale=0.391 + 0.225 * (n % 2),
            zone="back",
            shadow=n == 2,
        )
    a.item(
        "bouquet",
        "白い供花",
        [-0.243 if a.finish else -0.283, -0.527],
        8,
        scale=0.823,
        hero=True,
        shadow=True,
    )
    if j in [0, 2, 4]:
        a.item(
            "raincoat",
            "離れてたたずむ人",
            [0.952, -0.881],
            139,
            scale=1.243,
            shadow=True,
        )
    led(
        a,
        [-1.484, -1.108, 1.751],
        1.437 if a.finish else 0.816,
        a.objs[1],
        [1, 0.851, 0.644],
    )
    a.cam(
        [0, -0.28, 0.564],
        [4.734, 4.939, 4.449, 2.477, 3.98][j],
        u=[0.347, 0.689, 0.414, 0.668, 0.331][j],
        v=[0.433, 0.536, 0.529, 0.51, 0.536][j],
        yaw=[11, -18, 27, -26, 8][j],
    )
    edge(a, wide=0.082)


def station(a, x, y, angle, lit=False):
    zone = "middle" if lit else "back"
    t = a.item(
        "desk",
        "残された作業机" if lit else "空席の列",
        [x, y],
        angle,
        zone=zone,
        hero=lit,
        shadow=True,
    )
    m = prop(
        a,
        t,
        "screen",
        "消灯したモニター",
        -0.031,
        0.171,
        zone=zone,
        hero=lit,
        shadow=True,
    )
    prop(a, t, "keyboard", "キーの列", -0.05, -0.174, zone=zone, hero=lit, shadow=True)
    prop(a, t, "cup", "陶器のカップ", -0.565, -0.16, zone=zone, shadow=True)
    if lit:
        prop(
            a,
            t,
            "paper",
            "一枚だけ残る紙",
            0.384,
            -0.192,
            0.194,
            0.22,
            0.001,
            rot=-8,
            hero=True,
        )
        led1 = prop(a, t, "chrome", "読書灯の台", 0.581, 0.096, 0.034, 0.036, 0.527)
        bulb = prop(a, led1, "lamp", "机に残る小さな灯", -0.063, 0, 0.194, 0.145, 0.085)
        bulb["support"] = "wall"
        led(
            a,
            V(bulb["at_m"]) + spin(angle * D) @ V([-0.115, -0.092, -0.031]),
            0.739,
            bulb,
            [1, 0.563, 0.232],
        )
    a.item(
        "chair",
        "少し引いた椅子",
        V([x, y]) + turn(-0.253, -0.886, angle),
        angle + 167,
        zone=zone,
        shadow=True,
    )


def overtime(a, j):
    room(a, 4.64, 4.13, x=0.164, top=3.44)
    street(a, 11.417)
    station(a, 0, 0, [21, -12, -38, 23, -32][j], True)
    for n in [-1, 0, 1]:
        station(a, n * 2.074, 2.547, 7)
    if a.finish:
        led(
            a,
            [-0.945, -1.976, 1.735],
            1.137,
            next(m for m in a.objs if m["kind"] == "wall"),
            [0.199, 0.491, 1],
        )
    a.cam(
        [0, 0, 1.073],
        [3.547, 2.851, 3.056, 3.327, 3.908][j],
        v=[0.547, 0.513, 0.571, 0.521, 0.487][j],
        yaw=[39, 17, -23, 28, -34][j],
    )
    edge(a, dist=0.203, wide=0.112)


def path(a, j):
    # The field edges converge in perspective. Keep the two feet on level ground.
    a.objs[0]["tint"] = [0.279, 0.217, 0.136]
    a.key = 3.224
    a.hue = [1, 0.71, 0.367]
    a.fill = 0.238
    a.haze = 0.01
    for s in [-1, 1]:
        field = a.box(
            "earth",
            "道の両脇の畑",
            s * 14.166,
            6.452,
            25.66,
            35.74,
            0.051,
            zone="back",
            shadow=True,
        )
        for n in range(16):
            a.item(
                "grass",
                "畦の草",
                [(1.674 + 0.175 * sin(n * 11)) * s, n * 1.143 - 3.146],
                n * 23,
                scale=0.96 + 0.226 * cos(n * 5),
                z=0.051,
                base=field["id"],
                zone="back",
                shadow=n == 0,
            )
        for n in range(3):
            a.item(
                "pine",
                "遠い防風林",
                [s * (2.56 + n * 2.447), 8.925 + 2.498 * n],
                n * 36,
                scale=0.408 + 0.107 * n,
                z=0.051,
                base=field["id"],
                zone="back",
                shadow=True,
            )
    a.check = [0.0, -5.146, 0]
    face = [1, 174, 8, 181, -12][j]
    s = [1, -1, -1, 1, -1][j]
    a.item(
        "elder",
        "歩幅を合わせる年長の人",
        [s * 0.471, 0.347],
        face,
        scale=0.962,
        hero=True,
        shadow=True,
    )
    a.item(
        "young",
        "少し前の若い人",
        [-s * 0.493, -0.228],
        face + s * 7,
        hero=True,
        shadow=True,
    )
    a.cam(
        [0, 0, 0.967],
        [4.671, 4.47, 5.07, 5.149, 4.883][j],
        u=[0.596, 0.407, 0.646, 0.37, 0.636][j],
        v=[0.511, 0.498, 0.514, 0.554, 0.481][j],
        yaw=[6, 11, -8, -12, 3][j],
    )
    post = edge(a, wide=0.077, dist=0.286)
    x = post["at_m"][0]
    if abs(x) > 1.336:
        post["at_m"][2] = 0.051
        post["support"] = next(
            m["id"] for m in a.objs if m["kind"] == "earth" and x * m["at_m"][0] > 0
        )


picks = "dedbeccedddb"
choices = """器を手前に、開いたページを明暗の縁に置くと、夜の食卓に静かな時間が見える。
低い位置から椅子の横線を長く取り、誰も来ない廊下の先まで目を通した。
運転席の枠で伏せた頭と重ねた手を囲み、座ったまま動けない一瞬を見せる。
段ボールの四辺に対して表紙を傾け、しおりの残る本が最初に目に入るようにした。
棚の背表紙が続く奥と、目の前の一冊の間に何もない天板がある。
頭の後ろを端に残すと、薄く光る顔が同じ人の窓の映り込みだと分かる。
高い所から入口までの空白を見せる。長い影だけが先に扉へ届く。
二人の視線が行き交う高さを外し、答えが出るまでの空白を足元の光で切り取った。
濃い服とガラス越しの明るい紙を見下ろすと、人と本の小さな隔たりが見える。
雨筋を背に、石の直線と花の曲線を近づけ、濡れた床にも色をわずかに残した。
机だけに灯りを集めると、明るいキーの列の前に人がいないことが際立つ。
二人の背と道の先を同時に見せると、近い足と遠い足の間隔に歩幅の差が出る。""".splitlines()
changes = """卓上灯を手元寄りにし、しおりと湯飲みの影を離した。
ベンチの外に鞄が来るように振り、戸口の灯りを奥へ導いた。
車窓を通して伏せた顔と助手席の白い花を見せ、組んだ手に光を当てた。
箱を少し回し、隣の本の色を落として古い表紙の縁を見せた。
棚を暗くし、ラベルのある一冊に小さな読書灯を向けた。
柱を画面外へ逃がし、実像の肩を残して、窓越しの空の明るさを落とした。
入口の暗さを保ちつつ、上から人と戸を結ぶ線を長く取った。
子の上着の色を変え、視線が交わる二人の足元まで画面に収めた。
展示台の光を絞り、ケースの角に薄い線を残してガラスを見せた。
雨の線の強さを下げ、手前の花に暖かい色を残した。
手前の椅子にわずかに青い光を戻し、机の斜めの線と分けた。
歩く向きに道の先を残し、畑の縁を木の影が横切るようにした。""".splitlines()


def build(i, j, finish=True):
    a = Design(i, j, finish and ord(picks[i]) - 97 == j)
    a.ground()
    [
        kitchen,
        corridor,
        sedan,
        packing,
        library,
        train,
        threshold,
        question,
        exhibit,
        rain,
        overtime,
        path,
    ][i](a, j)
    q = a.export()
    q.update(
        chosen=a.finish,
        why=choices[i] if a.finish else None,
        revision=changes[i] if a.finish else None,
    )
    return q
