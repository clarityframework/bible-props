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
names = """止まった羽根ペン
書き取る列と読み手
旅支度の手紙
床下から戻る本
焦げ残った一枚
自分の言葉で読む
灯の下の二冊
父の声を聞く子
石を刻む手
刷り紙を干す部屋
砂地で開く壺
机だけが残る部屋""".splitlines()
wants = """一字の違いに気づく一瞬を手の止まり方で示す
声が手から手へ伝わって紙に残るリズム
一通の手紙に長い道のりを感じさせる
しまっていたものが光に戻る緊張
消えた部分より残った言葉の重み
身近な言葉が読めた人の静かな驚き
異なる二つの頁を行き来する集中
まだ読めない子に声で言葉が届く親密さ
一度刻めば消せない重みと間
一枚が何枚にも増える仕事場の広がり
乾いた場所に隠されていた器の中を想像させる
家具の痕跡が消えても机は同じ場所に残る時間の長さ""".splitlines()
motions = """羽根の軸が一字の上で止まり、手が一度だけ僅かに戻る。
読み手が短く区切り、手前から順にペンが一呼吸遅れて動く。
手を下ろし、口を開いた荷の中へ封をした手紙を滑り込ませる。
引き帯が張って本が床の高さを越え、暗い角から留め具が見える。
乾いた紙の端が少し浮き、焦げた縁の影が伸びる。燃え移る火はない。
目が行の端で止まり、肩と手が静かに緩む。
片方の行の終わりからもう一冊の冒頭へ目を移し、炎が少し傾く。
読む口が一度休み、子の顔だけが少し上を向く。
小さく一度だけ打って工具の先をわずかに送り、石粉が落ちる。
奥から手前へ、紙の下の辺が順に僅かに反る。
蓋を両手で横へ動かすと、口の暗い丸が次第に大きくなる。
机を動かさずに細長い日差しが横切り、古い壁の色が少し薄くなる。""".splitlines()
phase = "quill chorus parcel cache ember reader compare listen carve press vessel years".split()
eras = ["medieval"] * 8 + ["bible", "medieval", "bible", "medieval"]
hours = [
    "day",
    "day",
    "dusk",
    "day",
    "day",
    "day",
    "night",
    "dusk",
    "day",
    "day",
    "day",
    "day",
]
terms = {
    "figure": "立つ旅人",
    "bearer": "片手を上げる人",
    "warmer": "手を前へ伸ばす人",
    "walker": "立位の通行人",
    "seated": "腰掛けた人",
    "block": "石塊",
    "stool": "木の台",
    "dish": "皿",
    "seat": "長椅子",
    "urn": "水がめ",
    "jar": "土器",
    "coal": "火鉢",
    "fire": "薪と火皿",
    "torch": "松明",
    "candle": "ろうそく",
    "stand": "台付きの油灯",
    "oil": "土の油灯",
    "pine": "糸杉",
    "olive": "オリーブの木",
    "grass": "枯草",
    "wall": "漆喰壁",
    "pillar": "角柱",
    "timber": "木板",
    "step": "石段",
    "window": "窓",
    "gold": "灯りの面",
    "floor": "地面",
    "ridge": "遠い山",
    "sill": "縁石",
    "road": "丘の斜路",
}
sunstyles = ["横・西", "後ろ・北西", "頭上", "後ろ・北東", "横・東"]
dirs = [
    [-0.912, -0.58, 0.367],
    [-0.55, 1, 0.326],
    [0.23, 0.33, 1.0],
    [0.67, 1.0, 0.623],
    [1, -0.51, 0.479],
]
colors = {
    "floor": [0.178, 0.135, 0.111],
    "wall": [0.391, 0.366, 0.275],
    "pillar": [0.346, 0.306, 0.226],
    "timber": [0.155, 0.073, 0.033],
    "step": [0.364, 0.303, 0.225],
    "window": [0.021, 0.012, 0.007],
    "gold": [1, 0.518, 0.173],
    "sill": [0.31, 0.269, 0.19],
    "road": [0.196, 0.145, 0.097],
}
words = ["膝", "腰", "目", "上階", "俯瞰"]
indoor = (0, 1, 2, 3, 4, 5, 6, 7, 9, 11)
terms.update(
    parent="朗読する人",
    copyist="羽根ペンを持つ写字生",
    monk="黒衣の読み手",
    desk="木の書写机",
    folio="見開きの写本",
    stack="重ねた革表紙の本",
    shelf="書棚",
    case="見開きの冊子",
    inkpot="墨入れ",
    calamus="葦のペン",
    book="小型の冊子",
    letter="畳んだ手紙",
    pot="乾いた土の壺",
    lid="壺の蓋",
    stamp="封蝋",
    child="子ども",
    kneel="膝をついた人",
    page="刷り紙",
    burnt="焦げた紙",
    iron="鉄の工具",
    hide="革の荷袋",
    ribbon="麻の帯",
    stone="石碑",
    chipped="石くず",
    sheet="閉じた本",
    gap="外光の開口",
    patch="古い家具の跡",
    mark="しるし",
    clay="土壁",
    rail="掛け木",
    strap="吊り帯",
    rule="訂正した一字",
    stampbox="印刷台",
)
colors.update(
    page=[0.94, 0.795, 0.51],
    burnt=[0.846, 0.67, 0.413],
    iron=[0.24, 0.255, 0.246],
    hide=[0.31, 0.113, 0.031],
    ribbon=[0.566, 0.105, 0.038],
    stone=[0.655, 0.537, 0.391],
    chipped=[0.653, 0.561, 0.413],
    sheet=[0.158, 0.051, 0.024],
    gap=[0.874, 0.763, 0.604],
    patch=[0.613, 0.436, 0.243],
    mark=[0.763, 0.417, 0.112],
    clay=[0.523, 0.294, 0.144],
    rail=[0.211, 0.093, 0.033],
    strap=[0.743, 0.414, 0.118],
    rule=[0.655, 0.016, 0.008],
    stampbox=[0.137, 0.072, 0.029],
)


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
            self.key = 0.144
            self.fill = 0.058
            self.hue = [0.378, 0.545, 1.0]
        self.exposure = 1.0
        self.sign = -1 if ((j + i) % 2 == 0) else 1
        self.yaw = [-24, 9, 26, -7, 18][j]
        self.bg = [1.31, 1.05, 0.88, 1.2, 0.972][j]
        self.plan = phase[i]
        self.adjust = {}
        self.check = [-2.42, -2.84, 0]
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
        if k in (
            "figure",
            "walker",
            "warmer",
            "bearer",
            "copyist",
            "monk",
            "child",
            "kneel",
            "parent",
        ):
            m["stature_m"] = round(float(scale * (1.19 if k == "child" else 1.7)), 4)
            m["pose"] = {
                "bearer": "one arm forward",
                "warmer": "arms forward",
                "walker": "standing",
                "figure": "standing",
                "parent": "holding book",
                "copyist": "writing",
                "monk": "standing",
                "child": "standing",
                "kneel": "kneeling",
            }[k]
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

    def kindle(self, a, watts, h, mode=None):
        k = a["kind"]
        origin = (
            V(a["at_m"]) + spin(a["yaw_deg"] * D) @ V(forms[k]["wick"]) * a["scale"]
        )
        self.light(origin, watts, a, mode or k, h, wind=(self.j - 2) * 0.042)
        return origin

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
        if self.i == 3:
            for x, y, w, d in [
                (-8.335, 0, 15.67, 28),
                (8.335, 0, 15.67, 28),
                (0, -7.177, 1, 13.646),
                (0, 7.177, 1, 13.646),
            ]:
                self.box(
                    "floor",
                    "床下の開口を囲む板",
                    x,
                    y,
                    w,
                    d,
                    0.19,
                    z=-0.19,
                    base="datum",
                )
            self.box(
                "timber", "隠し場所の底", 0, 0, 1.9, 1.3, 0.128, z=-0.318, base="datum"
            )
            self.hill = []
            return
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
            direction=sunstyles[self.sunidx],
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

    def bank(self, y=8, spacing=5):
        for l, x in enumerate([-1.48, -0.22, 0.61, 1.85]):
            self.item(
                "pine" if l % 2 else "olive",
                "遠景の木立",
                [x * spacing, y + (l % 2) * 1.9],
                l * 51,
                scale=[0.65, 0.48, 0.8, 0.76][l],
                zone="back",
                shadow=l == 0,
            )

    def post(self, s=0.14, dist=0.44):
        return self.near(
            ["timber", "pillar", "wall", "timber", "pillar"][self.j], s, dist=dist
        )


def horizon(a, y=4.4, opening=1.42, shelf=True):
    # Two piers and a sill form a real opening. A slim vertical bar casts a shadow.
    j = a.j
    x = (
        [1.58, -1.23, 0.0, -1.24, 1.26][j]
        if a.sunidx not in (1, 3)
        else y * a.sun[0] / a.sun[1]
    )
    if a.finish:
        if a.i == 0:
            opening = 2.868
        if a.i == 4:
            x += 0.38
        if a.i == 5:
            x += 0.188
        if a.i == 11:
            opening = 1.159
    half = opening * 0.5
    for s in (-1, 1):
        a.box(
            "wall",
            "窓の両脇の壁",
            x + s * (half + 13),
            y + 0.185,
            26,
            0.37,
            8.21,
            zone="back",
            shadow=True,
        )
    wall = a.box(
        "wall", "腰壁", x, y + 0.185, opening, 0.37, 0.816, zone="back", shadow=True
    )
    a.box(
        "wall",
        "上の壁",
        x,
        y + 0.185,
        opening,
        0.37,
        3.14,
        z=5.07,
        zone="back",
        shadow=True,
        base="wall",
    )
    for t in (-0.215, 0.215) if j % 2 == 1 or (a.finish and a.i in (0, 11)) else (0.0,):
        a.box(
            "timber",
            "縦桟の影",
            x + t * opening,
            y + 0.048,
            0.047,
            0.096,
            4.254,
            z=0.816,
            zone="back",
            shadow=True,
            base=wall["id"],
        )
    if a.sunidx in (0, 4):
        # Two off-frame openings cast a bright stripe. Avoid the eye and stage.
        direction = unit(a.sun[:2])
        normal = V([-direction[1], direction[0]])
        yaw = math.degrees(math.atan2(normal[1], normal[0]))
        width = 2.25 if a.i == 1 else [0.59, 0.459, 0.709, 0.537, 0.438][j]
        shift = 0
        if a.finish:
            if a.i == 1:
                width = 2.04
                shift = 1.32
            if a.i == 3:
                width = 0.368
            if a.i == 7:
                width = 1.061
                shift = 0.826
        for s in [-1, 1]:
            a.item(
                "timber",
                "側面の開口が落とす影",
                direction * (13 if a.i == 1 else 7.7)
                + normal * (shift + s * (width + 1.837)),
                yaw,
                size=[3.674, 0.19, 9.84],
                shadow=True,
                zone="back",
            )
    if shelf:
        a.item(
            "shelf",
            "室内の奥行きを刻む本棚",
            [x - a.sign * (half + 1.299), y - 0.338],
            zone="back",
            shadow=True,
        )
    for q in (-1, 1):
        a.box(
            "pillar",
            "奥の壁の控え柱",
            x + q * (half + 2.88),
            y - 0.275,
            0.372,
            0.55,
            6.321,
            zone="back",
            shadow=True,
        )


def close_edge(a, side=None, dist=None, width=None):
    # Hard occluders are placed outside the main action.
    k = ["pillar", "timber", "wall", "timber", "pillar"][a.j]
    a.near(
        k,
        width or [0.142, 0.086, 0.12, 0.144, 0.09][a.j],
        side=side,
        dist=dist or [0.344, 0.37, 0.438, 0.307, 0.406][a.j],
        height=1.352,
    )


def desk(a, xy=(0.0, 0.0), yaw=0, zone="middle", hero=False):
    return a.item(
        "desk", "作業を支える天板と脚", xy, yaw, zone=zone, hero=hero, shadow=True
    )


def low(a, phi, h):
    return a.box(
        "timber", "低い木の作業台", 0, 0, 1.425, 0.672, h, yaw=phi, shadow=True
    )


def on(a, t, k, role, x, y, angle=0, zone="middle", z0=0, **kw):
    yaw = t["yaw_deg"]
    xy = V(t["at_m"][:2]) + turn(x, y, yaw)
    z = t["at_m"][2] + t["size_m"][2] + 0.000042
    return a.item(
        k,
        role,
        xy,
        yaw + angle,
        z=z + z0,
        base=t["id"] if not z0 else "wall",
        zone=zone,
        **kw,
    )


def scribe(a, xy, yaw, main=False, zone="middle", wrong=False):
    p = V(xy)
    t = desk(a, p, yaw, zone)
    m = a.item(
        "copyist",
        "筆先を止めた写字生" if wrong else "書き取る人",
        p + turn(0.012, 0.671, yaw),
        yaw,
        hero=main,
        shadow=True,
        zone=zone,
    )
    b = on(a, t, "folio", "左右に並ぶ罫と文字", -0.013, 0.097, zone=zone, hero=main)
    if wrong:
        # One correction directly below the suspended nib.
        inkxy = p + turn(-0.049, 0.097, yaw)
        e = a.item(
            "rule",
            "書き誤りを示す朱の一字",
            inkxy,
            yaw,
            size=[0.019, 0.014, 0.0008],
            z=0.93133,
            base="wall",
            hero=True,
        )
    on(a, t, "inkpot", "墨入れ", -0.426, -0.045, zone=zone, scale=1.243, shadow=True)
    return b


def annotate(a, j):
    horizon(a, 3.89, 2.113)
    phi = [24, -34, 174, -9, 174][j]
    if a.finish:
        phi = 14
    b = scribe(a, [0, 0], phi, True, wrong=True)
    t = a.objs[int(b["support"][1:])]
    if j % 2 == 0:
        on(a, t, "stack", "参照用の本", 0.452, -0.102, -12, zone="back", scale=0.88)
    else:
        on(a, t, "calamus", "予備の葦筆", 0.452, -0.007, -33, scale=1.12)
    a.cam(
        [*turn(-0.049, 0.097, phi), 1.142],
        [3.253, 2.885, 3.312, 3.089, 4.863][j],
        u=[0.331, 0.602, 0.376, 0.571, 0.406][j],
        v=[0.508, 0.57, 0.548, 0.55, 0.516][j],
        yaw=[-12, 9, 41, -27, 27][j],
    )
    close_edge(a)


def reading(a, pos, phi, hero=True, zone="middle"):
    q = a.item(
        "parent", "開いた本を持つ読み手", pos, phi, hero=hero, zone=zone, shadow=True
    )
    # The top of each palm sits just under the binding.
    xy = V(pos) + turn(0, -0.641, phi)
    return a.item(
        "book",
        "両手で支える本",
        xy,
        phi,
        scale=1.181,
        z=1.26802,
        base=q["id"],
        zone=zone,
        hero=True,
    )


def chorus(a, j):
    sides = [1, -1, 1, -1, 1]
    s = sides[j]
    horizon(a, 11.563, 3.804)
    if j == 0:
        people = [(1.496 * k, 2.083 * k + 1.49, -11) for k in range(5)]
        pos = [-1.384, 0.291]
        phi = 92
    elif j == 1:
        people = [
            (x, y, 8 if x < 0 else -9)
            for y in [1.309, 3.82, 6.326]
            for x in [-1.834, 1.834]
        ]
        pos = [0, 2.413]
        phi = -3
    elif j == 2:
        people = [
            (-2.633 + k * 1.829, 1.831 + (0.5 if k % 2 else 0), 0) for k in range(4)
        ]
        pos = [0, -0.857]
        phi = 151
    elif j == 3:
        people = [(-2.715, 1.682 * k + 1.385, -63) for k in range(5)]
        pos = [-0.458, 1.681]
        phi = -51
    else:
        people = [
            (2.49 * math.sin(t * D), 3.221 - 2.49 * math.cos(t * D), t + 180)
            for t in [-80, -38, 5, 49, 91]
        ]
        pos = [0.33, 3.255]
        phi = -39
    if a.finish:
        people = [(x * 1.067, y, t) for x, y, t in people]
    for k, (x, y, t) in enumerate(people):
        scribe(a, [x, y], t, False, "back" if k >= 2 else "middle")
    reading(a, pos, phi)
    a.cam(
        [*pos, 1.286],
        [7.979, 9.894, 9.527, 7.939, 8.564][j],
        u=[0.232, 0.561, 0.477, 0.671, 0.524][j],
        v=[0.453, 0.544, 0.646, 0.358, 0.431][j],
        yaw=[-4, -22, -11, 21, 16][j],
    )
    close_edge(a, dist=0.261, width=0.102)


def travel(a, j):
    horizon(a, 5.96, 2.814, False)
    phi = [23, -42, 8, 39, -27][j]
    t = low(a, phi, [0, 0.06, 0.278][j]) if j in (1, 2) else desk(a, (0, 0), phi)
    h = t["size_m"][2] + 0.000042
    # Open leather satchel with a letter spanning the mouth.
    b = on(a, t, "hide", "革袋の底", 0, 0, size=[0.526, 0.328, 0.032], shadow=True)
    for s in [-1, 1]:
        on(a, b, "hide", "袋の長辺", 0, s * 0.15, size=[0.526, 0.028, 0.181])
        on(a, b, "hide", "袋の短辺", s * 0.251, 0, size=[0.024, 0.2719, 0.181])
    l = a.item(
        "letter",
        "旅の手紙",
        [0, 0],
        phi + 79,
        z=h + 0.2131,
        scale=1.481,
        base="wall",
        hero=True,
        shadow=True,
    )
    on(a, l, "stamp", "小さな封", 0, 0, scale=1.51 if a.finish else 1.31, hero=True)
    if a.finish:
        for m in a.objs:
            if m["kind"] == "hide":
                m["tint"] = [0.116, 0.032, 0.013]
        for s in [-1, 1]:
            buckle = on(
                a,
                t,
                "ribbon",
                "袋に沿う帯",
                s * 0.201,
                -0.16684,
                size=[0.039, 0.0056, 0.192],
                z0=0.014,
            )
            on(
                a,
                t,
                "mark",
                "真鍮の留め具",
                s * 0.201,
                -0.17268,
                size=[0.055, 0.006, 0.026],
                z0=0.135,
            )
    for s in [-1, 1]:
        on(
            a,
            t,
            "ribbon",
            "荷を止める帯",
            s * 0.201,
            -0.228,
            size=[0.042, 0.126, 0.014],
        )
    on(a, t, "calamus", "筆記具", -0.455, -0.074, -42, scale=1.1)
    on(a, t, "jar", "水の容器", 0.467, 0.062, scale=0.569, shadow=True, zone="back")
    a.item(
        "figure",
        "出発を待つ人",
        [a.sign * 1.152, 1.551],
        -a.sign * 53,
        shadow=True,
        zone="back",
    )
    a.cam(
        [0, 0, h + 0.209],
        [2.869, 1.431, 1.846, 1.943, 2.072][j],
        yaw=[-31, 14, 38, -6, 21][j],
    )
    close_edge(a, dist=0.211 if j == 2 else 0.34)


def cache(a, j):
    horizon(a, 3.253, 1.638, False)
    for s in [-1, 1]:
        a.box("timber", "ずらした床板", s * 0.812, 0, 0.611, 0.814, 0.043, shadow=True)
    # In the instant pictured the book is just lifting above the joists.
    person = a.item("kneel", "帯を引く人", [0, 0.581], 0, shadow=True)
    b = a.box(
        "sheet",
        "床下の革表紙",
        0,
        0.138,
        0.577,
        0.341,
        0.101,
        z=-0.026,
        base="sling",
        hero=True,
    )
    a.box(
        "mark",
        "金具",
        0.19,
        0.088,
        0.089,
        0.053,
        0.005,
        z=0.075,
        base=b["id"],
        hero=True,
    )
    a.box("mark", "背の金具", -0.205, 0.088, 0.034, 0.317, 0.003, z=0.075, base=b["id"])
    a.box("ribbon", "底を受ける帯", 0, 0.075, 0.072, 0.22, 0.004, z=-0.03, base="sling")
    a.box(
        "ribbon",
        "両手で持つ帯",
        0,
        0.18499,
        0.076,
        0.002,
        0.766,
        z=0.075,
        base="sling",
        hero=True,
    )
    a.box(
        "ribbon", "表に沿う帯", 0, 0.07445, 0.072, 0.2188, 0.003, z=0.075, base=b["id"]
    )
    a.box(
        "ribbon", "手前の帯", 0, -0.03659, 0.072, 0.003, 0.10692, z=-0.026, base="sling"
    )
    a.cam(
        [0, 0.111, 0.212],
        [3.756, 3.472 if a.finish else 3.18, 3.538, 3.36, 2.841][j],
        v=[0.581, 0.658, 0.551, 0.483, 0.653][j],
        yaw=[18, -27, 44, 12, -48][j],
    )
    close_edge(a, dist=0.271, width=0.093)


def ember(a, j):
    horizon(a, 3.387, 2.51, False)
    phi = [17, -34, -12, 29, 53][j]
    t = low(a, phi, 0.107 if j == 2 else 0.216) if j in (2, 3) else desk(a, (0, 0), phi)
    q = on(
        a,
        t,
        "burnt",
        "縁に炭化の残る紙",
        0,
        -0.07,
        angle=5 * j - 13,
        size=[0.438, 0.315, 0.006],
        hero=True,
        shadow=True,
    )
    on(a, t, "inkpot", "空の墨入れ", -0.413, 0.138, scale=1.36, shadow=True)
    on(a, t, "calamus", "残った筆", 0.35, 0.138, -64)
    if j in (0, 1, 2, 3, 4):
        on(a, t, "stack", "奥の書類", 0.479, -0.065, 3, scale=0.747, zone="back")
    a.cam(
        [0, -0.067, t["size_m"][2]],
        [2.32, 2.84, 1.616, 1.493, 1.281 if a.finish else 1.354][j],
        u=0.401 if a.finish else None,
        v=[0.584, 0.567, 0.67, 0.58, 0.494][j],
        yaw=[27, 8, 17, -32, -10][j],
    )
    close_edge(a, width=0.06 if a.finish else 0.081, dist=0.221 if j == 4 else 0.32)


def first(a, j):
    horizon(a, 4.6, 2.273)
    phi = [-34, 52, 26, -62 if a.finish else -31, 39][j]
    reading(a, [0, 0], phi)
    if j in (1, 2, 3):
        a.item("seat", "退いた腰掛け", [-1.584, 1.422], 34, zone="back")
    a.cam(
        [*turn(0, -0.37, phi), 1.347],
        [2.926, 2.943, 2.671, 3.143, 3.957][j],
        yaw=[-24, 1, 5, -28, 27][j],
    )
    close_edge(a)


def compare(a, j):
    horizon(a, 4.391)
    phi = [6, 21, -13, -27, 41][j]
    t = low(a, phi, 0.121 if j == 3 else 0.391) if j in (3, 4) else desk(a, (0, 0), phi)
    on(
        a,
        t,
        "folio",
        "古い書体の写本",
        -0.312,
        -0.041,
        -4,
        scale=0.934,
        hero=True,
        shadow=True,
    )
    on(
        a,
        t,
        "book",
        "異なる写本",
        0.278,
        -0.094,
        17,
        scale=1.274,
        hero=True,
        shadow=True,
    )
    q = on(a, t, "oil", "一つの夜の灯", 0.097, 0.181, 21, scale=1.318)
    a.kindle(q, 0.894 if a.finish else 0.728, 0.132 if a.finish else 0.103)
    a.item("monk", "比較する人", turn(0.152, 0.731, phi), phi - 7, shadow=True)
    a.cam(
        [0, 0, t["size_m"][2] + 0.169],
        [2.424, 2.213, 3.672, 2.274, 2.657][j],
        u=[0.346, 0.594, 0.411, 0.537, 0.44][j],
        v=[0.568, 0.531, 0.467, 0.537, 0.642][j],
        yaw=[-24, 35, 21, 3, -31][j],
    )
    a.bg = 0.169
    close_edge(a)


def listen(a, j):
    horizon(a, 3.967)
    phi = [-28, 36, 9, -37, 22][j]
    s = [1, -1, 1, 1, -1][j]
    reading(a, [0, 0], phi)
    xy = turn(0.755 * s, -[0.34, 0.62, 0.895, 0.967, 0.257][j], phi)
    facing = phi - s * [105, 111, 135, 116, 99][j]
    a.item("child", "声を聞く子", xy, facing, hero=True, shadow=True)
    if j % 2 == 0:
        a.item("seat", "二人の奥の長椅子", [0.078, 1.776], 0, zone="back")
    a.cam(
        [*xy, 0.944],
        [3.785, 3.271, 3.526, 3.228, 3.754][j],
        u=[0.641, 0.286, 0.553, 0.647, 0.362][j],
        v=[0.504, 0.54, 0.598, 0.577, 0.51][j],
        yaw=[-9, -56, -34, 54, -21][j],
    )
    close_edge(a)


def stone(a, j):
    phi = [-36, 39, -17, 17, -4][j]
    a.item(
        "bearer",
        "石に工具を当てる人",
        turn(-0.225, 0.68065, phi),
        phi,
        shadow=True,
        hero=True,
    )
    a.box(
        "iron",
        "石を刻む鉄の鏨",
        *turn(0, -0.111, phi),
        0.027,
        0.222,
        0.023,
        z=1.256,
        base="wall",
        yaw=phi,
        hero=True,
    )
    a.box(
        "stone",
        "刻みかけの碑",
        *turn(0, -0.4241, phi),
        0.914,
        0.404,
        1.421,
        yaw=phi,
        hero=True,
        shadow=True,
    )
    for s in (-1, 1):
        a.item("block", "砕石", turn(s * 1.631, 0.367, phi), s * 16, zone="back")
    if j in (2, 3):
        a.item(
            "block",
            "刻む前の石",
            turn(0.707, 0.991, phi),
            -13,
            scale=0.853,
            zone="back",
            shadow=True,
        )
    a.item(
        "pine",
        "遠くの糸杉",
        [6.31 if a.finish else 3.938, 6.409],
        scale=0.56,
        zone="back",
        shadow=True,
    )
    a.box("clay", "石切り場の塀", 0, 9.641, 31, 0.533, 2.49, zone="back")
    a.cam(
        [0, -0.032, 1.226],
        [2.952, 2.67, 2.678, 4.188, 3.386][j],
        yaw=[-43, 53 if a.finish else 41, -47, 51, 58][j],
    )
    close_edge(a)


def press(a, j):
    horizon(a, 8.31, 2.581)
    phi = [-27, 23, 19, 37, -16][j]
    if a.finish:
        phi = 19
        for m in a.objs:
            if m["kind"] == "wall" and m["role"] != "腰壁":
                m["size_m"][2] += 4
    for k in range(3):
        # Racks with the paper edge fixed flush to the crossbar.
        a0 = phi + 5 * k
        root = V([(0.731 if a.finish else 0.514) * k, 2.286 * k])
        for s in [-1, 1]:
            a.item(
                "timber",
                "掛け台の足",
                root + turn(1.773 * s, 0, a0),
                a0,
                size=[0.077, 0.141, 2.377],
                shadow=True,
                zone="middle" if k == 0 else "back",
            )
        rail = a.item(
            "rail",
            "紙を掛ける横木",
            root,
            a0,
            size=[3.658, 0.087, 0.083],
            z=2.377,
            zone="middle" if k == 0 else "back",
            shadow=True,
            base="wall",
        )
        for r in range(7):
            if k == 0 and r == [2, 4, 1, 5, 2][j]:
                continue
            d = 0.591 + 0.082 * math.sin(r * 2 + k)
            a.item(
                "page",
                "乾かす刷り紙",
                root + turn((r - 3) * 0.462, -0.0461, a0),
                a0,
                size=[0.397, 0.005, d],
                z=2.422 - d,
                base="wall",
                zone="middle" if k == 0 else "back",
                shadow=True,
                hero=k == 0 and r in (1, 3, 4),
            )
    a.item("monk", "紙を見回る人", [-2.75, 2.178], -25, zone="back")
    a.cam(
        [0, 0, 2.026],
        [5.115, 6.186, 5.579, 4.81, 5.961][j],
        v=[0.482, 0.391, 0.429, 0.413, 0.436][j],
        yaw=[23, -33, 5 if a.finish else -9, 6, 39][j],
    )
    close_edge(a, width=0.093)


def vessel(a, j):
    phi = [24, -42, 18, -8, 39][j]
    q = a.item("pot", "乾いた土地の容器", [0, 0], 23, hero=True, shadow=True)
    a.item("warmer", "蓋を開ける人", turn(0.128, 0.654, phi), phi, shadow=True)
    a.item(
        "lid",
        "口から浮いた蓋",
        turn(0.125, 0.02, phi),
        phi,
        z=1.16048,
        base="grasp",
        hero=True,
    )
    a.item(
        "jar",
        "小さな壺",
        turn(-0.708, 0.986 if a.finish else 0.816, phi),
        21,
        scale=1.34,
        zone="back",
    )
    for k in range(5):
        a.item(
            "block",
            "風を避ける岩",
            [(k - 2) * 1.284, 2.483 + 0.286 * (k % 2)],
            k * 48,
            scale=1.247,
            zone="back",
            shadow=k == 1,
        )
    for k in range(4):
        a.item(
            "grass",
            "乾いた草の株",
            [
                (-1 if k % 2 else 1) * (1.779 + 0.623 * (k // 2)),
                0.376 + 0.34 * math.sin(k),
            ],
            k * 71,
            zone="back",
            shadow=True,
        )
    a.box("clay", "遠くの土壁", 0, 8.12, 57, 1.5, 1.21, zone="back")
    a.cam(
        [0, 0, 1.086],
        [2.944, 2.617, 2.535, 2.943, 3.277 if a.finish else 3.712][j],
        v=[0.432, 0.531, 0.507, 0.591, 0.513][j],
        yaw=[28, -11, 42, -38, 19][j],
    )
    close_edge(a, width=0.105)


def years(a, j):
    horizon(a, 3.57, 1.871, False)
    t = desk(a, (0, 0), [18, -8, 3, 46, -28][j], hero=True)
    # A silhouette on the wall and empty sockets below it.
    offset = [2.311, -2.311, -2.311, -2.311, 2.311][j]
    a.box(
        "patch",
        "移された棚の色跡",
        offset,
        3.568,
        1.541,
        0.004,
        1.746,
        z=0.06,
        zone="back",
        base="wall",
    )
    for x in [-0.591, 0, 0.591]:
        a.box(
            "iron",
            "残る釘",
            offset + x,
            3.554,
            0.024,
            0.024,
            0.029,
            z=1.601,
            zone="back",
            base="wall",
        )
    a.cam(
        [0, 0, 0.746],
        [4.654, 4.185, 5.111, 4.721, 4.456][j],
        v=[0.606, 0.611, 0.526, 0.517, 0.497][j],
        yaw=[15, 23, -23, -37, 6][j],
    )
    close_edge(a)


picks = "dbebedbebcea"
choices = """暗い袖から白い軸と紙に視線が落ちる。机全体を残すと手が止まる瞬間を待てる。
二列を斜めから見下ろすと、卓の間に立つ一人から全員へ声が届く道筋が見える。
暗い袋の口に明るい手紙を渡し、赤い封と下に垂れる帯を一度に見せる。
帯と横向きの本が直角に交わり、暗い穴から日差しの中へ引く方向が伝わる。
欠けた紙が机の板目を斜めに切り、焦げた輪郭と残った行をいっぺんに拾える。
明るい頁と読み手の両手を近い高さで見せ、余白に長い桟の影だけを残す。
一つの灯を頂点に二つの見開きが三角を作り、比べていることが小さくても読める。
本から子までの隙間を影がつなぎ、手の届かない距離を声が渡る。
横から手首と鏨を空けて見せ、硬い石の面で長い線を止める。
下から紙の重なりを見ると、見上げる人を小さく残したまま繰り返しを数えられる。
高い所から見ると蓋が器の口とずれ、暗い穴と土の明るさが同時に見える。
二本の窓の影が机の下まで延び、周囲に何も置かない床の広さが伝わる。""".splitlines()
changes = """窓桟を外へ逃がし、書き手を回してペン先を照らした。
二列の間を広げ、声を出す人の上半身に横光を絞った。
袋を濃い革色にして縦に金具を置き、封を少し大きくした。
少し引いて頭と板を収め、引き帯を斜光の縁に置いた。
焼けた縁に近づき、窓の影を文字の横へ寄せた。
窓の位置を動かして手の上に明るい紙を浮かせた。
灯を高くし、奥の頁と手前の頁の明るさを近づけた。
子の背と読み手の肩を結ぶよう側面の開口を動かした。
木を手の輪郭から外し、石の側面が少し見える角度に回った。
列の角度を開いて、明るい紙を暗い壁に重ねた。
小壺をずらして蓋と区別し、手元に近づいた。
窓を細くして桟を二本にし、影の間隔で机の位置を示した。""".splitlines()


def build(i, j, finish=True):
    a = Design(i, j, finish and ord(picks[i]) - 97 == j)
    a.ground()
    [
        annotate,
        chorus,
        travel,
        cache,
        ember,
        first,
        compare,
        listen,
        stone,
        press,
        vessel,
        years,
    ][i](a, j)
    q = a.export()
    q.update(
        chosen=a.finish,
        why=choices[i] if a.finish else None,
        revision=changes[i] if a.finish else None,
    )
    return q
