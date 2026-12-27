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
names = """ひとつの油灯と大きな影
焚き火の向こう側
眠る町の一窓
丘を下る松明
明け方を待つ道
月明かりの四角
消した火の名残
赤い炭にかざす手
物陰に近づく灯
祭りのろうそく
稲光の消えた野
戸の向こうの明かり""".splitlines()
wants = """小さな灯よりも影に人の存在を感じさせる
顔を読ませず火の向こうの誰かに気づかせる
眠らない一室を広い町の中から見つける
ひと筋の火が近づく距離を感じさせる
夜がほどける前の静けさと空の薄い予兆
月を見せずに光の形で窓を意識させる
もう去った人の時間を残す
寒さの中で指先に戻る暖かさ
暗い隙間から見る人の息づかい
大きな広場よりも続く小さな祝福
音が遠ざかる時の雲の重さ
外の暗さから戸の中の気配をうかがう""".splitlines()
motions = """灯心が片側へ寄り、壁の肩の影だけがゆっくり太る。
炎の先が二つに分かれ、向こうの肩が僅かに下がる。
薄い布が窓の端を一度だけ横切る。灯の総量は一定。
先頭が一歩下り、奥の列も順に半歩ずつ追う。
地平の細い明るさが少し広がり、草が風に沿う。
窓の向こうの葉の影だけが床を指二本分移る。
青い煙が上に伸び、細くちぎれて右へほどける。
手のひらを少し返し、親指に炭の色が移る。
奥から灯が半歩近づき、手前の陰の縁が狭まる。
風が左から通り、芯の先が順に少しずつ傾く。
冒頭の雲内に一度だけ弱い残光。1.8秒かけて通常の暗さへ戻り、草が揺れる。
戸が数ミリ動き、床の明るい線がわずかに細る。""".splitlines()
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
sunstyles = ["横・西", "後ろ・北西", "高い月", "後ろ・北東", "横・東"]
dirs = [
    [-0.93, -0.23, 0.32],
    [-0.55, 1, 0.326],
    [0.23, 0.33, 1.0],
    [0.67, 1.0, 0.623],
    [1, 0.135, 0.421],
]
colors = {
    "floor": [0.222, 0.172, 0.12],
    "wall": [0.52, 0.432, 0.322],
    "pillar": [0.346, 0.306, 0.226],
    "timber": [0.155, 0.073, 0.033],
    "step": [0.364, 0.303, 0.225],
    "window": [0.021, 0.012, 0.007],
    "gold": [1, 0.518, 0.173],
    "sill": [0.31, 0.269, 0.19],
    "road": [0.196, 0.145, 0.097],
}
words = ["膝", "腰", "目", "上階", "俯瞰"]
indoor = (0, 5, 6, 7, 11)
phase = [
    "room",
    "fire",
    "village",
    "trail",
    "dawn",
    "moon",
    "smoke",
    "coals",
    "hidden",
    "festival",
    "storm",
    "slit",
]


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
        self.key = [0.165, 0.148, 0.181, 0.18, 0.122][j]
        self.fill = 0.048
        self.haze = 0.043
        self.hue = [0.39, 0.574, 1.0]
        self.exposure = 1.0
        self.sign = -1 if ((j + i) % 2 == 0) else 1
        self.yaw = [-24, 9, 26, -7, 18][j]
        self.bg = [0.305, 0.42, 0.25, 0.211, 0.318][j]
        self.plan = phase[i]
        self.adjust = {}
        self.check = (
            [1.57 if self.xid in ("01b", "07a") else -1.74, -1.95, 0]
            if i != 9
            else [-2.61, -4.57, 0]
        )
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
        if k in ("figure", "walker", "warmer", "bearer", "seated"):
            m["stature_m"] = round(float(scale * 1.7), 4)
            m["pose"] = {
                "bearer": "one arm forward",
                "warmer": "arms forward",
                "walker": "standing",
                "figure": "standing",
                "seated": "seated",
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
            return
        self.box(
            "floor",
            "床面" if self.i in indoor else "地面",
            0,
            18,
            210,
            162,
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


def room(a, j):
    # Lamp, profile and wall form a projector. Alternate lamp placement changes the shadow scale.
    s = a.sign
    y = [1.31, 1.79, 1.06, 1.71, 1.91][j]
    l = [0.95, 1.41, 0.805, 1.02, 0.78][j]
    x = s * [0.50, 0.62, 0.81, 1.16, 0.64][j]
    a.wall(y, 8)
    q = a.item(
        "figure" if j in (0, 2) else "walker",
        "影を投げる人",
        [0, 0],
        s * [73, -132 if a.finish else 103, 60, 132, 85][j],
        hero=True,
        shadow=True,
    )
    if j in (1, 3, 4):
        leg = a.box(
            "timber",
            "灯の台",
            x,
            -l,
            0.42,
            0.49,
            0.81 if j == 3 else (1.066 if j == 4 else (0.635 if a.finish else 0.512)),
        )
        lamp = a.item(
            "oil",
            "部屋に一つの明かり",
            [x, -l],
            s * -27,
            z=leg["size_m"][2],
            base=leg["id"],
        )
    else:
        lamp = a.item("stand", "低い灯", [x, -l], s * 135)
    p = a.kindle(lamp, [3.7, 4.85, 3.26, 5.2, 3.98][j], 0.098)
    tip = p + (V([0, 0, 1.702]) - p) * (1 + y / l)
    a.cam(
        tip * [0.51, 1, 0.531],
        [7.15, 6.75, 6.26, 7.56, 9.42][j],
        u=0.5 - s * 0.105,
        v=0.408 if j == 4 else (0.461 if a.finish else 0.485),
        yaw=[-19, 7, -37, 10, -8][j],
    )
    a.post([0.09, 0.137, 0.083, 0.087, 0.082][j], 0.352)
    a.item(
        "jar",
        "地面で受ける反射",
        [-s * 2.761 if a.finish else -s * 1.18, y - 0.27],
        17,
        scale=1.34,
    )
    a.fill = 0.014
    a.key = 0.014
    a.haze = 0.002


def fire(a, j):
    s = a.sign
    f = a.item("fire", "焚き火", [0, 0], 49 * j, hero=True)
    a.kindle(
        f, [1.053, 1.176, 1.534, 1.41, 1.206][j], [0.68, 0.895, 0.782, 0.617, 0.83][j]
    )
    x = s * [0.513, 0.485, 0.641, 0.319, 0.472][j]
    y = [1.443, 1.095, 1.61, 1.47, 0.976][j]
    if a.finish:
        x -= 0.217
        y -= 0.122
    a.item(
        "walker" if j in (0, 3) else "figure",
        "炎の向こうの背",
        [x, y],
        [-164, 156, 101, -143, 161][j],
        hero=True,
        shadow=True,
    )
    a.cam(
        [x * 0.46, y * 0.48, 0.899],
        [4.435, 5.246, 5.25, 4.412, 4.178][j],
        v=[0.489, 0.513, 0.523, 0.523, 0.459][j],
        yaw=[-13, 12, 8, 4, 31][j],
    )
    if j in (1, 2):
        a.item(
            "olive",
            "背後を隠す枝",
            [2.695 if j == 1 else -2.71, 3.505],
            54 * j,
            scale=0.604,
            zone="back",
            shadow=True,
        )
        a.item("block", "火を囲む石", [0.16, 2.474], 53, scale=1.42, zone="back")
    else:
        a.bank(y + 5, 5)
    if a.finish:
        a.objs[4]["at_m"][0] = -2.522
    if j == 2:
        a.item("block", "休んだ石", [-1.28, 0.64], 12)
    if j in (0, 3):
        a.near("grass", 0.632, side=s, dist=0.64 if j == 3 else 0.826)
    else:
        a.near(
            "pillar" if j == 1 else "timber",
            [0.09, 0.139, 0.11, 0.12, 0.174][j],
            side=1 if j == 1 else -1,
            dist=0.359,
        )
    a.haze = 0.028
    a.fill = 0.026
    a.key = 0.163
    if a.finish:
        a.hue = [0.359, 0.535, 1.091]
        a.bg = 0.285


def village(a, j):
    a.haze = 0.016
    # Broken roofline. Single ochre recess and a dark frame.
    s = a.sign
    peak = [4.8, 2.27, 3.23, 5.12, 3.36][j]
    for m in range(-5, 6):
        x = 4.8 * m
        y = math.sin(m * 3.51 + j) * 0.68 if m else 0
        h = peak + 1.236 if not m else [2.7, 4.96, 6.53, 3.814][(m + 2 * j) % 4]
        a.box(
            "wall",
            "街路に面する家",
            x,
            y + 2,
            4.79,
            4,
            h,
            zone="back" if m else "middle",
            tint=[0.298 + 0.039 * ((m * 7) % 5), 0.281, 0.212],
            shadow=m in (-1, 1),
        )
        a.box(
            "timber",
            "軒の縁",
            x,
            y - 0.08,
            4.73,
            0.16,
            0.184,
            z=h - 0.382,
            zone="back",
            base="wall",
        )
        for r in range(int((h - 0.79) // 2.11) + 1):
            z = h - 1.236 - 2.11 * r
            if z < 0.56:
                continue
            for dx in [-1.424, 0, 1.424]:
                lit = not (m or r or dx)
                w = 0.973 if lit else 0.701
                q = a.box(
                    "gold" if lit else "window",
                    "一室の灯" if lit else "暗い窓",
                    x + dx,
                    y - 0.016,
                    w,
                    0.032,
                    0.939,
                    z=z - 0.47,
                    base="wall",
                    hero=lit,
                    zone="back" if m else "middle",
                )
                if lit:
                    a.light([0, -0.46, z], 1.048, q, fx=False)
                    for t in [-0.29, 0.16]:
                        a.box(
                            "timber",
                            "窓の桟",
                            t,
                            y - 0.052,
                            0.05,
                            0.04,
                            0.937,
                            z=z - 0.469,
                            base=q["id"],
                            shadow=True,
                        )
                    a.box(
                        "sill",
                        "窓枠",
                        0,
                        y - 0.112,
                        1.233,
                        0.224,
                        0.116,
                        z=z - 0.586,
                        base="wall",
                    )
    for i in range(9):
        a.box(
            "wall",
            "奥の屋根",
            i * 6.11 - 24.0,
            9.0,
            5.79,
            4.0,
            4.171 + ((i + 2 * j) * 7 % 6) * 0.81,
            zone="back",
        )
    a.cam(
        [0, -0.035, peak],
        [15.22, 11.213, 12.839, 9.685, 20.966][j],
        v=[0.528, 0.607, 0.478 if a.finish else 0.402, 0.344, 0.559][j],
        yaw=[24, -8, 43, -35, 15][j],
    )
    if j in (1, 3):
        a.near("pine", 0.192, dist=0.531)
    else:
        a.post([0.19, 0.155, 0.12, 0.142, 0.092][j])
    if a.finish:
        a.bg = 0.178
        a.haze = 0.013
    a.hue = [0.305, 0.554, 0.979]
    a.key = 0.221
    a.fill = 0.047


def carrier(a, xy, yaw, z, bright, h, zone="middle", hero=True, base="ground"):
    q = a.item(
        "bearer",
        "灯を持つ人",
        xy,
        yaw,
        z=z,
        hero=hero,
        shadow=True,
        zone=zone,
        base=base,
    )
    # Fingers meet the tangent of the shaft. Both have the same local basis.
    r = V(xy) + turn(0.22506, -0.70569, yaw)
    t = a.item(
        "torch", "手に持つ松明", r, yaw, z=z + 0.944, hero=hero, base=q["id"], zone=zone
    )
    a.kindle(t, bright, h)
    return r


def trail(a, j):
    slope = [0.682, 0.603, 0.728, 0.486, 0.607][j]
    n = [7, 9, 6, 10, 8][j]
    delta = [2.47, 2.19, 3.51, 2.28, 2.871][j]
    a.hill = [[-63, 0]]
    for k in range(n):
        z = slope * k
        y = k * delta
        a.hill.extend(
            [[round(y - 0.899, 5), round(z, 5)], [round(y + 0.422, 5), round(z, 5)]]
        )
    a.hill.append([113, round(z, 5)])
    road = a.box(
        "road", "下り坂の踏み場", 0, 25, 210, 176, z + 0.248, z=-0.248, base="datum"
    )
    a.item(
        "pine",
        "斜面の木",
        [6.25, y + 4],
        27,
        scale=0.736,
        z=z,
        zone="back",
        base=road["id"],
    )
    a.item(
        "olive",
        "稜線の木",
        [-6.884, y + 5.5],
        59,
        scale=0.816,
        z=z,
        zone="back",
        base=road["id"],
    )
    for k in range(n):
        x = [
            2.5 * sin(k * 0.69),
            (-1.477 if a.finish else -1.392) * k,
            1.379 * k,
            3.42 * sin(k * 0.86),
            -2.38 * sin(k * 0.67),
        ][j]
        y = k * delta
        angle = [-29, -9, 12, 31, -17][j] + 10 * sin(k * 1.8)
        carrier(
            a,
            [x, y],
            angle,
            slope * k,
            0.613 + 0.18 * sin(k * 2.1),
            0.438 + 0.084 * cos(k * 1.7),
            "middle" if k < 3 else "back",
            k < 3,
            road["id"],
        )
    a.cam(
        [0.0, -0.25, 1.973],
        [7.314, 10.469 if a.finish else 10.055, 9.913, 10.671, 6.85][j],
        u=[0.285, 0.72, 0.29, 0.355, 0.698][j],
        v=[0.543, 0.515 if a.finish else 0.546, 0.545, 0.651, 0.561][j],
        yaw=[-10, -9, 6, -5, 9][j],
    )
    a.fill = 0.033
    a.key = 0.14
    a.haze = 0.022
    if j == 4:
        a.near("pine", 0.154, dist=0.285)["support"] = road["id"]
    else:
        a.post(0.108, 0.46)["support"] = road["id"]


def field(a, j, storm):
    k = (
        ["pine", "olive", "pine", "olive", "olive"][j]
        if storm
        else ["olive", "pine", "olive", "pine", "pine"][j]
    )
    scale = (
        [0.58, 0.87, 0.42, 0.81, 0.94][j]
        if storm
        else [0.66, 0.57, 0.77, 0.41, 0.59][j]
    )
    if a.finish:
        scale *= 1.122 if not storm else 1.182
    h = forms[k]["size"][2] * scale
    a.item(k, "空の明るい境の木", [0, 0], j * 37, scale=scale, hero=True, shadow=True)
    a.cam(
        [0, 0, h * 0.4],
        [19.57, 22.39, 22.42, 20.246, 29.85][j],
        v=(
            [0.627, 0.674, 0.553 if a.finish else 0.623, 0.639, 0.769]
            if storm
            else [0.588, 0.662, 0.613, 0.659, 0.596 if a.finish else 0.616]
        )[j],
        yaw=[19, -28, 11, 6, -14][j],
    )
    a.bank(30 + j * 3, 17)
    if storm and j in (1, 3):
        a.item("pine", "風の向きを示す糸杉", [-5, 6.2], 51, scale=0.614, zone="back")
    a.haze = 0.0042 if storm else 0.0073
    a.key = 0.211 if storm else 0.047
    a.fill = 0.038 if storm else 0.025
    a.bg = 0.38 if storm else 0.565
    if a.finish:
        a.bg = 0.332 if storm else 0.503
    for i in range(7):
        u = 0.02 + (i * 0.041 if j % 2 == 0 else 0.94 - i * 0.041)
        r = a.ray(u, 0.926 + (i % 2) * 0.058)
        if r[2] < 0:
            p = a.eye - r * a.height / r[2]
            if (
                not (storm and j == 2 and a.finish)
                and all(
                    np.linalg.norm(p[:2] - V(o["at_m"][:2])) > 1.04
                    for o in a.objs
                    if o["kind"] == "grass"
                )
                and np.linalg.norm(p[:2]) > 2.6
                and (p - a.eye) @ a.fwd < (0.875 * (a.focus - a.eye) @ a.fwd)
            ):
                a.item(
                    "grass",
                    "草の影",
                    p[:2],
                    17 + 37 * i,
                    scale=0.74 + 0.13 * (i % 4),
                    zone="front",
                    shadow=True,
                )
    if j in (0, 1, 2, 3, 4):
        a.near("pine" if j != 2 else "olive", 0.123 if j != 2 else 0.267, dist=0.385)


def moon(a, j):
    # Finite wall entirely across the light, actual hole and a mullion.
    a.fill = 0.044
    a.hue = [0.297, 0.765, 1.68]
    a.haze = 0.012
    a.key = 3.68
    theta = [-64, -29, 8, 44, 72][j]
    u = axis(theta)
    w = axis(theta + 90)
    d = [2.17, 2.974, 1.718, 2.618, 3.497][j]
    a.sun = unit(u * d + Z * 1.813)
    width = [1.59, 1.93, 1.347, 1.804, 2.196][j]
    wh = width * 1.813 / d + 0.145
    h = 1.813 - wh / 2

    def piece(x, z, dx, dz, role="壁", k="wall"):
        pos = u * d + w * x
        return a.box(
            k,
            role,
            *pos[:2],
            dx - 0.00005,
            0.16,
            dz - 0.00003,
            z=z,
            zone="back",
            yaw=-theta,
            shadow=True,
            base="ground" if z == 0 else "wall",
        )

    for s in [-1, 1]:
        piece(s * (width / 2 + 20), 0, 40, 9)
    q = piece(0, 0, width, h, "月光の下枠")
    piece(0, h + wh, width, 9 - h - wh, "月光の上枠")
    piece(0.07 * (j - 2), h, 0.045, wh, "桟の縦影", "timber")
    if j in (0, 2, 3):
        for s in [-1, 1]:
            c = 0.07 * (j - 2) + s * 0.0225
            piece(
                (c + s * width / 2) / 2,
                h + 0.55 * wh,
                width / 2 - s * c,
                0.049,
                "桟の横影",
                "timber",
            )
    a.main.append(q["id"])
    if a.finish:
        a.fill = 0.061
        a.key = 4.16
    a.cam(
        [0.0, 0.0, 0.006],
        [2.745, 5.925, 4.108, 6.008 if a.finish else 5.716, 6.925][j],
        v=[0.507, 0.593, 0.519, 0.523 if a.finish else 0.432, 0.449][j],
        yaw=[-13, -11, 32, 2, 31][j],
    )
    a.post(0.095, 0.326)
    a.item(
        "jar",
        "明暗の端の器",
        (w * (width * 0.616) + u * 0.331)[:2],
        45,
        scale=1.473,
        shadow=True,
    )


def smoke(a, j):
    a.wall([2.35, 4.5, 1.935, 3.19, 2.018][j])
    k = "coal" if j in (0, 1, 4) else "fire"
    z = [0.41, 0.829, 0.0, 0.0, 0.205][j]
    base = "ground"
    if z:
        base = a.box("step", "最後の火の台", 0, 0, 0.691, 0.658, z)["id"]
    q = a.item(k, "火を落とした灰", [0, 0], z=z, hero=True, base=base, shadow=True)
    a.fx.append(
        dict(
            type="smoke",
            root=[0, 0, z + 0.156],
            from_id=q["id"],
            height=[1.43, 1.452 if a.finish else 1.576, 2.368, 1.665, 1.256][j],
            lean=[0.27, -0.387 if a.finish else -0.32, 0.47, -0.18, 0.217][j],
        )
    )
    a.cam(
        [0.08, 0, z + 0.651],
        [3.474, 3.964, 4.64, 4.43, 2.862][j],
        v=[0.52, 0.526, 0.593, 0.496, 0.535][j],
        yaw=[33, -42, 6, 12, -17][j],
    )
    a.key = 0.243
    a.fill = 0.076
    if a.finish:
        a.key = 0.336
        a.fill = 0.092
        a.exposure = 1.111
        a.haze = 0.01
    a.post(0.104, 0.412)
    a.item("urn" if j in (2, 3) else "jar", "冷えた器", [1.16 * a.sign, 0.947], 12)


def coals(a, j):
    s = a.sign
    a.wall(3.77)
    z = [0.962, 0.827, 0.855, 0.88, 0.882][j]
    yaw = [21, 25, -54, -35, -9][j]
    base = a.box("step", "炭台", 0, 0, 0.537, 0.562, z, yaw=yaw, shadow=True)
    q = a.item("coal", "赤い炭火", [0, 0], z=z, base=base["id"], hero=True)
    a.light(
        [0, 0, z + 0.213],
        0.395 if a.finish else 0.277,
        q,
        "coal",
        0.114,
        [1, 0.179, 0.032],
        False,
    )
    a.item("warmer", "手を寄せる人", turn(0, 0.616, yaw), yaw, hero=True, shadow=True)
    a.cam(
        [0, 0, 1.148],
        [2.12, 2.535, 1.882, 1.934, 2.633][j],
        v=[0.466, 0.556, 0.517, 0.573 if a.finish else 0.522, 0.599][j],
        yaw=[-22, -11, -10, -39 if a.finish else -53, 32][j],
    )
    a.post(0.104, 0.369)
    a.key = 0.135
    a.fill = 0.026
    a.haze = 0.013


def hidden(a, j):
    yaw = [25, 38, 17, 24, 8][j]
    x, y = carrier(a, [0, 0], yaw, 0, 0.914, 0.354)
    a.cam(
        [x, y, 1.741],
        [4.993, 4.017, 5.783, 5.938, 5.173][j],
        v=[0.439, 0.435 if a.finish else 0.46, 0.393, 0.42, 0.35][j],
        yaw=[-24, 3, 12, -4, 14][j],
    )
    a.wall(5.452, 9.14)
    for s in [-1, 1]:
        a.near(
            ["timber", "wall", "pillar", "wall", "pillar"][(j + (s == 1)) % 5],
            0.121 if s == -1 else (0.168 if a.finish else 0.118),
            side=s,
            dist=(0.297 if s == 1 else 0.532),
            height=1.443,
        )
    for m in range(4):
        a.box(
            "pillar",
            "廊下の列柱",
            (-1) ** j * 1.841,
            1.574 + m * 1.094,
            0.534,
            0.51,
            7.875,
            zone="back",
            shadow=True,
        )
    a.fill = 0.022
    a.key = 0.106
    a.haze = 0.024


def festival(a, j):
    n = [19, 15, 16, 18, 22][j]
    angles = [56 if a.finish else 61, -25, -31, 9, 39]
    phi = angles[j]
    for m in range(n):
        v = m - (n - 1) * 0.5
        xy = turn(0.417 * v, (1.35 * sin(0.273 * v) if j != 2 else 0.042 * v * v), phi)
        z = 0.63 + 0.164 * cos(v * 0.3) + (0.084 * (m % 2) if j in (1, 3) else 0)
        post = a.box(
            "sill", "祭りの石台", *xy, 0.367, 0.396, z, yaw=phi, shadow=m % 5 == 0
        )
        q = a.item(
            "candle",
            "連なる灯",
            xy,
            23 * m,
            z=z,
            hero=abs(v) < 2,
            base=post["id"],
            scale=1.394 + 0.186 * cos(m * 2.31) + (0.309 if a.finish and m == 0 else 0),
        )
        a.kindle(q, 0.062, 0.121 + 0.016 * cos(m * 1.3))
    for m in range(6):
        p = [(m - 2.1) * 1.191, 5.596 + 0.264 * (m % 2)]
        a.item(
            "figure" if m % 2 else "walker",
            "広場で集う人",
            p,
            m * 89 + 21,
            zone="back",
            scale=0.907 + 0.114 * (m % 3 == 0),
            shadow=m == 2,
        )
    a.wall(7.388, 6.24)
    a.cam(
        [0, 0, 0.95],
        [6.419, 8.156, 6.539, 5.791, 5.441][j],
        u=[0.621, 0.385, 0.548, 0.433, 0.577][j],
        v=[0.499, 0.532, 0.578, 0.613, 0.584][j],
        yaw=[-8, 27, 14, 13, 5][j],
    )
    a.near("pillar", 0.102, dist=0.352, side=1 if j == 1 else (-1 if j != 4 else 1))
    a.key = 0.18
    a.fill = 0.05
    a.haze = 0.017


def slit(a, j):
    # A luminous room beyond a thick door and jamb, separated by a vertical crack.
    w = [0.061, 0.09, 0.095, 0.07, 0.047][j]
    h = 2.14
    a.box("wall", "左の壁", -10.547, 0.134, 20, 0.268, 8, zone="back", shadow=True)
    a.box("wall", "右の壁", 10.547, 0.134, 20, 0.268, 8, zone="back", shadow=True)
    a.box(
        "wall", "まぐさ", 0, 0.134, 1.094, 0.268, 8 - h, z=h, zone="back", base="wall"
    )
    s = 1 if j in (0, 2, 4) else -1
    x = s * (0.547 - w * 0.5)
    q = a.box(
        "timber",
        "閉じかけた戸",
        -s * w / 2,
        0.037,
        1.094 - w,
        0.074,
        h - 0.004,
        shadow=True,
        hero=True,
    )
    r = a.box("gold", "奥の部屋の照り返し", 0, 1.911, 10, 0.147, 5, zone="back")
    a.light(
        [
            x + [-0.19, 0.054 if a.finish else 0.046, -0.165, 0.186, -0.054][j],
            0.637 if a.finish else 0.528,
            1.547,
        ],
        9.621,
        r,
        fx=False,
    )
    a.cam(
        [x, 0, [0.336, 0.451, 0.33, 0.738, 0.182][j]],
        [5.575, 5.943, 4.984, 4.635, 4.073][j],
        yaw=[-16, 11, -12, 7, -4][j],
    )
    a.post(0.142, 0.393)
    a.fill = 0.046
    a.key = 0.079
    a.haze = 0.002
    if j % 2 == 0:
        a.item("jar", "戸口の器", [-s * 0.925, -0.235], 28)


picks = "bdcbedbdbacb"
rationale = """灯、背中、壁の影がそれぞれ離れ、眼が小さい光から大きい輪郭まで移る。
炎の頭と肩の高さをずらし、暗い木立の間にもう一人の背が残る。
家並みが先細りになる手前で、唯一の窓に暖色が集まる。
坂の折れ目で列が曲がり、手前の一本から丘の上までたどれる。
道が暗い木の根元で消え、その先に細い夜明けの色が続く。
斜めの四角と十字の影を、暗い床が四方から囲む。
長い影と逆向きに煙がほどけ、火のない器へ目が戻る。
掌と炭を斜めにずらし、その間の暗いすき間で距離が分かる。
左右の柱の間に、顔から離れた灯とまだ歩ける距離がある。
一番近い一本を起点に、曲がる灯の列が広場の人影へ続く。
雲の割れ目に細い木が立ち、暗い地面が大きく残る。
戸の縦線が敷居で折れ、室内の光が手前までこぼれる。""".splitlines()
edits = """灯を床の端から離し、影の手前の瓶を画面の端へ移す。
顔を暗いまま保ち、火の縁と背の間を広げる。
窓を少し下げ、街路の先の青を深くする。
先頭の足を入れ、斜面を横切る長い斜線を強める。
木の先が地平を越える高さに変え、空の星を抑える。
月光の周りに床を増やし、器の明るい縁を出す。
先端を短く曲げて背景の台と離し、器の足に反射を戻す。
肩と手首を離し、両方の手の下面に炭の照り返しを出す。
右側の柱を太くして左の暗い回廊と対にし、松明をその内側へ置く。
最初の一本を大きくし、最後の数本は影の列へ向ける。
樹幹を雲の切れ目に寄せ、雲の重なる位置を下げる。
床の光が手前に長く伸びる位置に室内の灯を寄せる。""".splitlines()


def build(i, j, finish=True):
    a = Design(i, j, finish and j == ord(picks[i]) - 97)
    a.ground()
    [
        room,
        fire,
        village,
        trail,
        lambda a, j: field(a, j, False),
        moon,
        smoke,
        coals,
        hidden,
        festival,
        lambda a, j: field(a, j, True),
        slit,
    ][i](a, j)
    l = a.export()
    l.update(
        chosen=a.finish,
        revision=edits[i] if a.finish else None,
        why=rationale[i] if a.finish else None,
    )
    return l


if __name__ == "__main__":
    for i in range(12):
        for j in range(5):
            l = build(i, j)
            print(l["id"], len(l["objects"]), l["camera"]["eye"])
