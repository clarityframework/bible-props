"""Metric visitor positions in the Python (+Z up) coordinate system."""

import numpy as np
from mesh import V, rz, Z, X, Y
from math import pi
from joints import surface

TITLES = {
    "cloister": (
        "修道院と薬草園",
        "回廊 中庭 セージ monastery cloister garden",
        "walk herbs gate garth abbey chapel",
    ),
    "scriptorium": (
        "写字室",
        "修道院 写本 羊皮紙 scriptorium manuscript quill",
        "inside folio garth outside",
    ),
    "refectory": ("修道院の食堂", "修道士 食卓 refectory meal", "inside walk"),
    "dormitory": ("修道院の共同寝室", "寝台 修道院 dormitory bed", "inside gate"),
    "parish": ("村の教会", "野石 礼拝堂 parish village church", "outside inside"),
    "romanesque": ("丸いアーチの教会", "ロマネスク 円形アーチ nave Romanesque", "inside outside capitals"),
    "gothic": (
        "尖頭アーチの大聖堂",
        "ゴシック 色ガラス cathedral Gothic glass",
        "inside outside glass floor",
    ),
    "construction": (
        "建設中の聖堂",
        "足場 踏み車 石工 hoist building scaffold",
        "outside crane lodge scaffold",
    ),
    "lane": ("木組みの路地", "街並み 樽 street alley barrel", "street alley"),
    "market": ("市の広場", "露店 青果 天幕 stalls market fruit", "square stalls produce"),
    "bridge": ("石橋と城門", "川 防壁 城門 bridge castle gate", "river passage gate"),
    "farm": ("草葺きの農家", "炉 村 野石 farm hearth thatch", "inside outside"),
    "merchant": ("商家", "織物 天秤 商人 merchant cloth scales", "inside outside"),
    "ward": ("施療院", "病室 寝台 祭壇 hospital ward", "inside outside"),
    "school": ("学校", "教室 蝋板 school class", "inside outside"),
}
VIEW_WORDS = dict(
    inside="室内と奥行き",
    outside="建物の外側",
    capitals="柱頭と迫元",
    glass="色ガラスの窓",
    floor="床に届く光",
    walk="屋根付き回廊",
    herbs="薬草とねぎ",
    gate="門の正面",
    garth="井戸越しの中庭",
    abbey="つながった四つの棟",
    chapel="教会の祭壇",
    folio="開いた写本",
    crane="吊り具と荷",
    lodge="石工小屋",
    scaffold="足場",
    street="通りと両側の家",
    alley="軒の重なる路地",
    square="市の全景",
    stalls="露店と日よけ",
    produce="果物とたまねぎ",
    river="水面から城まで",
    passage="橋の上から見た門",
)


def direction(lamp):
    v = (
        [-0.594, -0.408, 1.58]
        if lamp >= 0
        else ([-0.954, -0.272, -lamp] if lamp <= -0.4 else [0.233, -0.988, 0.622])
    )
    return (V(v) / np.linalg.norm(v)).tolist()


def toward(tri, eye, unit):
    # Vector Moller-Trumbore for an arbitrary ray. No material exclusions.
    a, b, c = tri.transpose(1, 0, 2)
    sub = V(eye, float) - a
    e = b - a
    f = c - a
    p = np.cross(unit, f)
    q = np.cross(sub, e)
    det = np.einsum("ij,ij->i", e, p)
    live = abs(det) > 1.0e-11
    inv = np.zeros(len(p))
    inv[live] = 1.0 / det[live]
    u = np.einsum("ij,ij->i", sub, p) * inv
    v = (q @ unit) * inv
    w = np.einsum("ij,ij->i", f, q) * inv
    hits = live & (u >= -1.0e-6) & (v >= -1.0e-6) & (u + v <= 1.000001) & (w >= 0)
    return float(w[hits].min(initial=1e5))


class Floor:
    def __init__(self, site):
        self.tri, self.owner = surface(site)
        self.bottom = self.tri.min(1)
        self.top = self.tri.max(1)

    def height(self, x, y, ceiling=0.039):
        m = (
            (self.bottom[:, 0] <= x)
            & (self.top[:, 0] >= x)
            & (self.bottom[:, 1] <= y)
            & (self.top[:, 1] >= y)
            & (self.bottom[:, 2] <= ceiling)
        )
        z = ceiling - toward(self.tri[m], [x, y, ceiling], -Z)
        if z < -200:
            raise ValueError("No surface")
        return z

    def ray(self, eye, aim, distance=5.0):
        d = np.subtract(aim, eye)
        d = d / np.linalg.norm(d)
        a, b = np.minimum(eye, eye + d * distance), np.maximum(eye, eye + d * distance)
        candidates = np.all((self.bottom <= b) & (self.top >= a), axis=1)
        return min(distance, toward(self.tri[candidates], eye, d))

    def clear(self, c):
        return not np.any(
            np.all(
                (self.bottom < c + [0.264, 0.218, 1.70]) & (self.top > c + [-0.264, -0.218, 0.017]), axis=1
            )
        )

    def shoes(self, c, yaw=0, advance=0):
        r = rz(yaw * pi / 180)
        return [
            self.height(*(c + r @ [side * 0.096 + dx, advance + 0.059 + dy, 0])[:2])
            for side in [-1, 1]
            for dx in [-0.046, 0, 0.046]
            for dy in [-0.105, 0, 0.105]
        ]


def entrances(s):
    k = s.root
    if k == "cloister":
        return [[-7.768, -3.46, 0], [7.382, 2.486, 0], [0, -3.853, 0], [0, 8.577, 0]]
    if k in ("romanesque", "gothic", "construction"):
        return [[0, 0.814, 0], [0, 4.027, 0], [1.017, 7.876, 0]]
    if k == "bridge":
        return [[0, y, 0] for y in (2.0, 13.0, 26.41)]
    if k in ("lane", "market"):
        return [[0.581, y, 0] for y in (1.3, 7.0, 12.4)]
    return [[0, y, 0] for y in (0.495, 1.34, 2.52)]


def positions(s):
    floor = s.walkable()
    anchors = []
    for x, y, a in entrances(s):
        for step in [0, 0.029, -0.029, 0.081, -0.081, 0.142, -0.142, 0.228, -0.228, 0.347]:
            v = y + step
            if not floor.clear(V([x, v, 0.0])):
                continue
            if max(map(abs, floor.shoes(V([x, v, 0.0])))) <= 0.009:
                anchors.append([x, round(v, 6), a])
                break
        else:
            raise ValueError((s.root, x, y))
    return anchors


def seats(s):
    # Fixed working places on the actual bench boards. Centre, top, facing.
    if s.root == "scriptorium":
        points = [[-2.268, 0.5 * 8.296 / 3 + 0.439 - 0.721 + 0.03, 0]]
    elif s.root == "refectory":
        points = [[2.064 - 0.752 + 0.03, 3.296, -90]]
    elif s.root == "school":
        points = [[-1.418, 1.912, 0], [1.418, 1.912, 0]]
    elif s.root == "farm":
        points = [[-1.533, 2.198, 0]]
    else:
        return []
    floor = s.walkable()
    result = []
    for x, y, a in points:
        for u in [0, 0.021, -0.021, 0.058, -0.058, 0.094, -0.094]:
            x0, y0, _ = V([x, y, 0]) + rz(a * pi / 180) @ [u, 0, 0]
            z = floor.height(x0, y0, 0.512)
            if abs(z - 0.44) > 0.007:
                continue
            if max(map(abs, floor.shoes(V([x0, y0, 0]), a, 0.326))) <= 0.009:
                result.append([float(x0), float(y0), z, a])
                break
        else:
            raise ValueError(("seat", s.root, x, y))
    return result


def card(s):
    k = s.root
    name, keys, visible = TITLES[k]
    words = [k, *keys.split()]
    points = np.concatenate([p.p for p in s.parts])
    views = []
    for tag in visible.split():
        c, target, angle, lamp = s.shots[tag]
        lens = 18 / np.tan(np.deg2rad(angle) / 2)
        views.append(dict(eye=c, look=target, lens=float(lens), hour="day", says=VIEW_WORDS[tag]))
    result = dict(
        name=k,
        kind="place",
        ja=name,
        words=words,
        module="build.py",
        call=f"make('{k}', where='europe', when={s.when}, rich={s.rich}, age={s.age}, seed={s.seed}, lod={s.lod})",
        world="medieval",
        hours=["day", "night"],
        size_m=np.ptp(points.astype(float), axis=0).tolist(),
        ground="ground(x,y) -> z",
        stand=positions(s),
        views=views,
        light={"sun": direction(s.shots[visible.split()[0]][3]), "lamps": s.lights},
        never=["実測復元としての利用", "地面の端より外側での撮影"],
        **{
            "from": "medieval-v1 in the same repository and original procedural geometry. Reference works viewed under CC0, no external assets embedded. See SOURCES.md."
        },
    )
    sits = seats(s)
    if sits:
        result["seat"] = sits
    return result
