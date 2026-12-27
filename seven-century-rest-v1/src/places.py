"""Construct one part in local metres. Heading 0 looks down -Y."""

import interiors
from kit import *

INFO = {
    "study": ("皇帝の仕事部屋", "執務室 宮殿 封書 皇帝 imperial study palace desk", "7c"),
    "prison": ("牢の部屋と廊下", "見張り 牢獄 牢屋 廊下 prison guard cell corridor", "7c"),
    "gate": ("都の門外", "城門 都 見送り 街道 city land gate departure", "7c"),
    "quay": ("海の門と船着き場", "岸壁 海門 港 船着場 harbour sea gate quay", "7c"),
    "citadel": ("山のとりで", "ラジカ 石塔 霧 山城 雪 Lazica mountain fortress valley", "7c"),
    "entry": ("夕べの戸口", "家 木戸 夕方 入口 home doorway threshold dusk", "7c"),
    "loft": ("二階の集会室", "上の部屋 二階 施錠 閉じた戸 upstairs upper room", "bible"),
}


class Place:
    def __init__(self, name, door, func, floors):
        self.name = name
        self.angle = door
        parts.clear()
        lights.clear()
        pivots.clear()
        rng.bit_generator.state = np.random.default_rng(
            73174 + list(INFO).index(name)
        ).bit_generator.state
        self.stand, self.seat = func(door)
        self.lamps = lights.copy()
        self.data = {}
        self.pins = pivots.copy()
        self.floor = []
        for n, m in parts.items():
            self.data[n] = {}
            for k, values in m.items():
                v = collect(values)
                self.data[n][k] = v
                if n in floors:
                    self.floor.append(v[0][v[-1]])
        self.floor = np.vstack(self.floor).astype("d")
        xyz = np.vstack([self.world(n, v[0]) for n, m in self.data.items() for v in m.values()])
        self.size = np.ptp(xyz, axis=0).round(5).tolist()

    def world(self, name, p):
        if name not in self.pins:
            return p
        c, a, _ = self.pins[name]
        return (p - c) @ spin(a).T + c

    def ground(self, x, y):
        a, b, c = self.floor.transpose(1, 0, 2)
        v, w = b - a, c - a
        p, q = x - a[:, 0], y - a[:, 1]
        det = v[:, 0] * w[:, 1] - v[:, 1] * w[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            r = (p * w[:, 1] - q * w[:, 0]) / det
            s = (q * v[:, 0] - p * v[:, 1]) / det
            ok = (r >= -1e-8) & (s >= -1e-8) & (r + s <= 1.00000001)
        if not ok.any():
            raise ValueError("off floor")
        return float((a[ok, 2] + r[ok] * v[ok, 2] + s[ok] * w[ok, 2]).max())

    def write(self, path):
        parts.clear()
        pivots.clear()
        pivots.update(self.pins)
        for n, m in self.data.items():
            for k, v in m.items():
                parts[n][k] = [v]
        save(path, self.lamps)
        if path.stat().st_size > 30_000_000:
            raise ValueError("GLB over 30 MB")


def study(door=0):
    return Place("study", door, interiors.study, ["Floor"])


def prison(door=0):
    return Place("prison", door, interiors.prison, ["Floor", "Passage"])


def entry(door=105):
    return Place("entry", door, interiors.entry, ["Floor"])


def loft(door=0):
    return Place("loft", door, interiors.loft, ["Floor", "Landing", "Stairs", "Street"])


def gate(door=102):
    import outside

    return Place("gate", door, outside.gate, ["Roadbed", "Path"])


def quay(door=96):
    import outside

    return Place("quay", door, outside.quay, ["Apron", "Planks"])


def citadel(door=0):
    import outside

    return Place("citadel", door, outside.citadel, ["Plateau", "Ridge"])
