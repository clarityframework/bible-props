"""Access the GLB as model-space Z-up triangles. No native renderer needed for lookup."""

import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from check import open_scene
from plates import L
from plates import shots as camera_set

shots = dict(camera_set)


ROOT = Path(__file__).resolve().parent
LABELS = {
    "cell": ("小部屋", "cell 書斎 机 開いた本 desk", "room"),
    "tower": ("城の書斎", "tower 城 棚 手紙 study", "study"),
    "market": ("市の広場", "town square 木組み 市場 噴水", "05a-town"),
    "wharf": ("川岸の荷揚げ場", "wharf river 木組み 舟 梱包 荷", "05b-bank"),
    "lecture": ("講義室", "lecture 書物 ラテン語 講壇", "teaching"),
    "gaol": ("石の牢", "gaol prison 牢 屋内", "gaol-0"),
    "supper": ("商家の食卓", "supper room 食卓 パン", "supper-0"),
    "steps": ("石段と掲示した戸", "steps door 掲示 階段", "steps-0"),
    "shop": ("印刷工房", "print shop 作業台 活字 紙", "shop-0"),
    "press": ("木製印刷機", "press impression 印刷 版台 ねじ", "press-0"),
    "quill": ("羽根ペンとインク", "quill pen 書く ペン インク", "quill-0"),
    "glass": ("砂時計", "hourglass 時間 計る glass", "glass-0"),
    "spectacles": ("鋲留めの眼鏡", "spectacles 眼鏡 めがね 読む", "spectacles-0"),
    "candle": ("ろうそくと燭台", "candle 火 灯 あかり", "candle-0"),
    "seal": ("封印具", "seal 印 ろう 封 銅", "03b-seal"),
    "letter": ("折り畳んだ手紙", "letter folded 封蝋 赤い印 紙", "03a-letter"),
    "pocket": ("携帯本", "pocket bible 小さい本 革 紙", "04a-book"),
    "chain": ("鎖付きの大判本", "chain book bible 読書 鎖 本", "chain-1"),
    "parcel": ("麻ひもの荷", "bale parcel 麻布 荷ひも 結び目", "cargo-3"),
    "desk": ("机の天板", "desk table 机 近景 板", "desk-study"),
    "pages": ("二つの校正紙", "proof pages 英語 ドイツ語 組版", "en"),
}
shots["desk-study"] = (["desk"], [0.01, -0.437, 0.456], [0, 0.017, 0], 57, 3)
# Centre the first view of each room on a usable surface or object.
for tag, destination in {
    "room": [-1.063, 0.601, 0.854],
    "study": [-0.654, 0.363, 0.851],
    "gaol-0": [1.04, 0.51, 0.504],
    "shop-0": [1.84, 0.309, 0.957],
    "spectacles-0": [0.031, 0, 0.004],
    "05b-bank": [0.271, 1.35, 0.964],
    "supper-0": [0, 0.43, 0.858],
    "05a-town": [1.299, -0.176, 2.391],
}.items():
    files, eye, _, fov, mode = shots[tag]
    shots[tag] = (files, eye, destination, fov, mode)
MARKS = {
    "cell": [[0, -0.81, 90]],
    "tower": [[0.58, -0.84, 90]],
    "supper": [[1.87, -1.87, 90]],
    "shop": [[1.57, -0.982, 90]],
    "gaol": [[0.016, -0.488, 90]],
    "lecture": [[0, -1.444, 90]],
    "market": [[-0.66, -2.14, 86], [3.47, -2.31, 94]],
    "wharf": [[-0.68, 0.512, 90]],
    "steps": [[0, -4.163, 90]],
}
SEATS = {
    "cell": [-1.174, 0.038, 0.456, 90],
    "tower": [-0.633, -0.346, 0.456, 90],
    "supper": [0, -0.986, 0.456, 90],
}
FLOORS = {"flag", "flags", "planks", "tread", "landing"}


def parse(name, source=None):
    import check

    old = check.root
    try:
        if source:
            check.root = Path(source)
        doc, read = open_scene(name)
    finally:
        check.root = old
    return doc, read


class Geometry:
    def __init__(self, name, source=None):
        self.name = name
        self.path = (Path(source) if source else ROOT) / "scenes" / (name + ".glb")
        doc, read = parse(name, source)
        self.meshes = []
        self.nodes = len(doc["nodes"])
        self.tris = 0
        low = np.full(3, np.inf)
        high = -low
        for node in doc["nodes"]:
            key = node["name"]
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                points = read(prim["attributes"]["POSITION"]) * node["scale"]
                q = (
                    Rotation.from_quat(node["rotation"]).apply(points)
                    + node["translation"]
                )
                xyz = q[:, [0, 2, 1]] * [1, -1, 1]
                faces = read(prim["indices"]).reshape(-1, 3)
                self.meshes.append(
                    (key, doc["materials"][prim["material"]]["name"], xyz, faces)
                )
                self.tris += len(faces)
                low = np.minimum(low, xyz.min(0))
                high = np.maximum(high, xyz.max(0))
        self.size = high - low
        self.low = low
        self.high = high

    def first(self, eye, look, names=None):
        origin = np.array(eye, float)
        direction = np.asarray(look) - origin
        direction /= np.linalg.norm(direction)
        key0 = None
        distance = math.inf
        for key, _, v, f in self.meshes:
            if names is not None and key not in names:
                continue
            a = v[f[:, 0]]
            b = v[f[:, 1]] - a
            c = v[f[:, 2]] - a
            p = np.cross(direction, c)
            den = (b * p).sum(1)
            valid = abs(den) > 1e-13
            d = np.where(valid, den, 1.0)
            s = origin - a
            u = (s * p).sum(1) / d
            q = np.cross(s, b)
            r = q @ direction / d
            t = (q * c).sum(1) / d
            ids = (
                valid
                & (u >= -1.0e-9)
                & (r >= -1.0e-9)
                & (u + r <= 1.000000001)
                & (t > 0.00001)
            )
            if ids.any() and t[ids].min() < distance:
                key0 = key
                distance = float(t[ids].min())
        return key0, distance

    def ground(self, x, y):
        _, t = self.first([x, y, 2.0], [x, y, -2.0], FLOORS)
        if not math.isfinite(t):
            raise ValueError(f"No ground at {x}, {y}")
        return 2.0 - t


def part(name="cell"):
    if name not in LABELS:
        raise KeyError(name)
    return Geometry(name)


def card(name, geometry):
    label, words, shot = LABELS[name]
    keys = [shot] + {
        "lecture": ["06-board"],
        "tower": ["books-close"],
        "wharf": ["cargo-1", "cargo-2"],
        "pages": ["de"],
    }.get(name, [])
    views = []
    for k in keys:
        _, eye, look, fov, _light = shots[k]
        views.append(
            {
                "eye": list(eye),
                "look": list(look),
                "lens": 18 / math.tan(math.radians(fov) * 0.5),
                "hour": "day",
                "says": label
                if k == shot
                else {
                    "cargo-1": "荷の正面",
                    "cargo-2": "荷を上から",
                    "06-board": "講義の板",
                    "books-close": "書棚",
                    "de": "ドイツ語の面",
                }[k],
            }
        )
    c = {
        "name": name,
        "kind": "place" if name in MARKS else "prop",
        "ja": label,
        "words": words.split(),
        "module": "parts.py",
        "call": f"part('{name}')",
        "hours": ["day"],
        "size_m": list(geometry.size),
        "views": views,
        "never": [
            "16世紀の西・中央ヨーロッパを想定した例。特定の建物や所蔵品の実測復元として使わない。"
        ],
    }
    if name in MARKS:
        c.update(stand=MARKS[name], ground="ground(x,y) -> z")
    if name in SEATS:
        c["seat"] = [SEATS[name]]
    if len({shots[k][-1] for k in keys}) == 1:
        c["light"] = {"sun": L[shots[shot][-1]][0]}
    c["from"] = (
        "Procedural shapes and maps. Reformation v1, revision 8ed6a99 and v2 code. See 資料.md."
    )
    return c


if __name__ == "__main__":
    dst = ROOT / "cards"
    dst.mkdir(exist_ok=True)
    for name in LABELS:
        (dst / f"{name}.part.json").write_text(
            json.dumps(card(name, part(name)), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
