"""Placement in a camera-aligned working plane, converted to world metres."""

import numpy as np

from frame import base, project, spin, unit

stone = [0.54, 0.448, 0.314]
earth = [0.337, 0.216, 0.129]
white = [0.827, 0.747, 0.56]
timber = [0.167, 0.072, 0.028]
ink = [0.059, 0.084, 0.102]
palette = [
    [0.308, 0.127, 0.062],
    [0.171, 0.242, 0.248],
    [0.504, 0.377, 0.226],
    [0.127, 0.072, 0.058],
    [0.226, 0.282, 0.222],
    [0.447, 0.226, 0.139],
    [0.499, 0.456, 0.344],
    [0.181, 0.136, 0.183],
    [0.132, 0.159, 0.189],
    [0.287, 0.24, 0.158],
]
words = {
    "block": "直方体",
    "post": "石柱",
    "tube": "丸柱",
    "olive": "オリーブ",
    "skiff": "小舟",
    "sheet": "開いた巻物",
    "scroll": "巻物",
    "brazier": "炭かご",
    "seat": "腰掛け",
    "table": "低い机",
    "log": "薪",
    "urn": "水がめ",
    "lamp": "土の灯",
    "blaze": "炎",
}
words.update(
    cup="杯",
    codex="開いた冊子",
    volume="閉じた冊子",
    balance="天秤",
    scales="天秤",
    weight="分銅",
    bowl="鉢",
    stone="小石",
    token="人形",
    string="糸",
    map="砂の地図",
    roll="巻物",
    piece0="石片",
    piece1="石片",
    piece2="石片",
)
poses = {
    "stand": "立つ",
    "sit": "座る",
    "call": "手を差し出す",
    "anger": "腕を上げる",
    "walk": "歩く",
    "read": "読み下す",
}
bands = ["near", "middle", "far"]


def vector(a):
    return np.round(a, 6).tolist()


def face(x, y):
    return float(np.degrees(np.arctan2(-x, y)))


def camera(x, y, z, target, high, lens, depth, fraction):
    depth = max(depth, abs(high - target - z) + 2.25)
    alpha = np.arcsin((target + z - high) / depth)
    eye = np.array(
        [x - (fraction - 0.5) * depth * 36 / lens, y - np.cos(alpha) * depth, high]
    )
    return dict(
        eye=vector(eye), look=vector([eye[0], y, z + target]), lens=lens, eye_m=high
    ), depth


def daylight(index, k, az, elev, dim=False, inside=False):
    h = np.radians(elev)
    point = np.array(
        [
            np.sin(np.radians(az)) * np.cos(h),
            np.cos(np.radians(az)) * np.cos(h),
            np.sin(h),
        ]
    )
    colour = (
        [1, 0.647, 0.331]
        if elev < 21
        else [1, 0.821, 0.586]
        if elev < 41
        else [0.941, 0.937, 1]
    )
    if dim:
        colour = [0.326, 0.59, 1.0]
    return dict(
        to_source=vector(point),
        elevation_deg=elev,
        rgb=colour,
        key=0.79 if dim else 2.84 if inside else 2.63,
        ambient=[0.269, 0.368, 0.521],
        night=int(dim),
        origin=[0, 0, 0],
        power=0.0,
        cloud=float(index),
        haze=0.017 if inside else 0.011,
        exposure=0.651 if inside else 0.614,
        mode="moon" if dim else "sun",
    )


class Plate:
    def __init__(self, key, index, k, camera, light):
        self.index = index
        self.k = k
        self.id = key
        self.c = camera
        self.l = light
        self.rng = np.random.default_rng(index * 2000 + 79 * k + 4)
        self.all = []
        self.people = []
        self.hero = None
        self.shadows = []
        self.ground = []
        self.next = 0

    def object(
        self,
        model,
        role,
        pos,
        dims=None,
        yaw=0,
        colour=(1, 1, 1),
        material=None,
        cast=False,
        label=None,
        **kw,
    ):
        v = base(model)[0]
        raw = np.ptp(v[:, :3], axis=0)
        d = raw if dims is None else np.asarray(dims)
        self.next += 1
        obj = dict(
            id=f"o{self.next:03d}",
            model=model,
            kind=label or words.get(model, "人"),
            role=role,
            at=vector(pos),
            yaw_deg=round(float(yaw), 4),
            size_m=vector(d),
            scale=vector(d / raw),
            colour=vector(colour),
            **kw,
        )
        if material is not None:
            obj["material"] = material
        if cast:
            self.shadows.append(obj["id"])
        self.all.append(obj)
        return obj

    def box(self, role, x, y, z, w, d, h, c=stone, m=1, cast=False, yaw=0):
        return self.object(
            "block", role, [x, y, z], [w, d, h], yaw, c, m, cast, label=role
        )

    def post(self, x, y, h=4, r=0.24, z=0, c=stone):
        return self.object("post", "柱", [x, y, z], [2 * r, 2 * r, h], 0, c, 1, True)

    def base(self, z=0, c=earth, material=0, y=0, d=80, role="地面"):
        self.ground.append(
            self.box(role, 0, y, z - 0.32, 100, d, 0.32, c, material)["id"]
        )

    def actor(
        self,
        x,
        y,
        yaw,
        pose="stand",
        role="聞き手",
        z=0,
        lead=False,
        colour=None,
        height=None,
        cast=False,
        choice=None,
    ):
        count = 12 if pose in ("sit", "stand") else 3
        u = choice if choice is not None else int(self.rng.integers(count))
        k = pose + str(u)
        mesh = base(k)[0]
        natural = np.ptp(mesh[:, :3], 0)
        tall = np.ptp(base("stand" + str(u))[0][:, 2])
        h = height or (1.756 if lead else self.rng.uniform(1.526, 1.809))
        size = natural * h / (tall if pose == "sit" else natural[2])
        if colour is None:
            colour = (
                white
                if lead
                else np.array(palette[(u + len(self.people) + self.k) % len(palette)])
                * 0.62
            )
        item = self.object(
            k,
            role,
            [x, y, z],
            size,
            yaw,
            colour,
            cast=cast,
            pose=pose,
            standing_m=round(h, 4),
            label="人・" + poses[pose],
        )
        self.people.append(item)
        if lead:
            self.hero = item
        return item

    def add(
        self,
        x,
        y,
        want=(0, 0),
        pose="stand",
        role="聞き手",
        z=0,
        yaw=None,
        clear=0.99,
        **opts,
    ):
        for a in self.people:
            px, py, pz = a["at"]
            if abs(pz - z) < 1.8 and np.hypot(px - x, py - y) < clear:
                return None
        if yaw is None:
            yaw = face(want[0] - x, want[1] - y) + self.rng.uniform(-7, 7)
        return self.actor(x, y, yaw, pose, role, z, **opts)

    def visible(self, x, y, width=0.68):
        c = self.c
        depth = (y - c["eye"][1]) / (-c["eye"][1])
        return y >= -0.4 or abs(x - c["eye"][0] * (1 - depth)) > width

    def ring(
        self, r, n, start, end, pose="stand", role="聞き手", center=(0, 0), z=0, **kw
    ):
        for t in np.linspace(start, end, n):
            a = np.radians(t)
            x, y = np.array(center) + [r * np.sin(a), r * np.cos(a)]
            if self.visible(x, y):
                self.add(x, y, center, pose, role, z, **kw)

    def fire(self, x, y, z=0, power=4.8):
        a = self.object("brazier", "火床", [x, y, z])
        top = z + a["size_m"][2]
        q = self.object("blaze", "炎", [x, y, top], [0.34, 0.34, 0.46])
        self.l.update(
            origin=vector([x, y, top + 0.195]), power=power, mode="fire + moon"
        )
        return q

    def finish(self, rot=0):
        r = spin(rot)
        c = self.c
        for a in ["eye", "look"]:
            c[a] = vector(r @ c[a])
        c["eye_m"] = c["eye"][2]
        c["forward"] = vector(unit(np.subtract(c["look"], c["eye"])))
        for a in ["to_source", "origin"]:
            self.l[a] = vector(r @ self.l[a])
        if self.l.get("wick_points"):
            self.l["wick_points"] = [vector(r @ p) for p in self.l["wick_points"]]
        for o in self.all:
            o["at"] = vector(r @ o["at"])
            o["yaw_deg"] = round(o["yaw_deg"] + rot, 4)
        h = self.hero
        if h is None:
            raise ValueError("Missing subject")
        focus = np.array(h["at"]) + [0, 0, h["size_m"][2] * 0.58]
        dep = project(c, focus)[2]
        # Separate the rear lip of the tablet tray at macro scale.
        far_offset = 0.174 if self.index == 12 else 1.62
        for o in self.all:
            p = np.array(o["at"]) + [0, 0, o["size_m"][2] * 0.5]
            t = project(c, p)[2]
            o["depth_m"] = round(float(t), 5)
            o["plane"] = (
                "near" if t < dep * 0.8 else "far" if t > dep + far_offset else "middle"
            )
            if o["id"] in self.ground:
                o["plane"] = "middle"
        return dict(
            id=self.id,
            camera=c,
            light=self.l,
            subject=h["id"],
            objects=self.all,
            ground=self.ground,
            plane_depth_m=vector([dep * 0.8, dep + far_offset]),
            shadow_casters=self.shadows,
            focus=vector(focus),
            camera_move="locked",
        )
