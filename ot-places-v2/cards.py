"""Export program-readable locations and test the geometry behind each card."""

from pathlib import Path
import json, sys
from math import radians, tan
import numpy as np
from mesh import V, Z, unit, rz
from sitekit import Court
from build import build
from view import pack, probes
from shots import PAIRS
from audit import check, compare

SITES = {
    "tent": (
        "幕屋",
        ["天幕", "幕屋", "箱", "織り模様", "tabernacle", "veil", "ark"],
        (2.41, -10.75),
    ),
    "temple": (
        "神殿",
        ["本殿", "青銅の水盤", "金の床", "temple", "sea", "oxen"],
        (1.32, -7.04),
    ),
    "babylon": (
        "青い門",
        ["バビロン", "門", "獅子", "れんが", "竜", "Babylon", "gate", "lion", "dragon"],
        (-0.84, -8.46),
    ),
    "susa": (
        "スサの柱廊",
        ["柱頭", "宮殿", "牛", "Susa", "capital", "bulls"],
        (1.22, -31.48),
    ),
    "egypt1450": (
        "エジプトの多柱室 前1450年頃",
        ["エジプト", "刻字", "石柱", "Egypt", "hieroglyphs", "1450 BCE"],
        (0.91, -3.01),
    ),
    "egypt1250": (
        "エジプトの多柱室 前1250年頃",
        ["エジプト", "刻字", "石柱", "Egypt", "hieroglyphs", "1250 BCE"],
        (-0.91, -3.21),
    ),
}
SAYS = {
    "pair": "梁の下の双牛",
    "head": "角と首の毛",
    "kneel": "向かい合う金の像",
    "weave": "天幕の翼の織り",
    "curtain": "ひだの上の翼",
    "aurochs": "煉瓦の牛",
    "lion": "煉瓦の獅子",
    "dragon": "脇壁の竜",
    "glance": "斜めからの釉薬と目地",
    "outside": "正面の全景",
    "support": "水盤の牛と脚",
    "sea": "水盤と支え",
    "inside": "本殿の床と奥",
    "words": "命と力の縦書き",
    "columns": "右の壁の三列",
    "left": "左の壁の三列",
    "rear": "奥壁の一列",
}


def card(s):
    name = s.root
    ja, words, stand = SITES[name]
    extent = np.ptp(
        np.vstack([np.stack([p.p.min(0), p.p.max(0)]) for p in s.parts]).astype(float),
        0,
    )
    views = []
    for tag in PAIRS[name]:
        eye, aim, angle, _ = s.shots[tag]
        views.append(
            dict(
                eye=eye.tolist(),
                look=aim.tolist(),
                lens=18 / tan(radians(angle) / 2),
                hour="day",
                says=SAYS[tag],
            )
        )
    return dict(
        name=name,
        kind="place",
        ja=ja,
        words=words,
        module="build.py",
        call=f'build("{name}")',
        world="bible",
        hours=["day", "dusk", "night"],
        size_m=extent.tolist(),
        ground="surface(x,y) -> z",
        stand=[[*stand, 0]],
        views=views,
        light=dict(
            sun=unit(V([-0.734, -0.688, 0.672])).tolist(),
            lamps=[q.tolist() for q in s.lights],
        ),
        never=["発掘測量図としての使用", "地表全域の歩行判定"],
        **{
            "from": "https://github.com/clarityframework/bible-props/tree/a1d90eda900e4702d1d009fecf4448c7f1898f6a/ot-places-v1 ・同一プロジェクト内再利用と自作形状。第三者向けの追加許諾なし。SOURCES.md"
        },
    )


# The centre of the arch and the gap between the two figures are open.
# In those two views test the left/right foreground subjects as well.
LIMITS = {
    "tent": [1.0, 0.90, 0.97],
    "temple": [0.75, 0.68, 0.75, 1.0],
    "susa": [0.85, 0.85],
    "babylon": [0.92, 0.92, 0.92, 0.92, 1.0],
    "egypt1250": [0.97],
    "egypt1450": [0.97] * 4,
}
VISIBLE = {
    "tent": ["bars", "screen-veil", "canopy-1"],
    "temple": ["twelve-oxen", "sea", "shaft", "house"],
    "susa": ["porches-36"] * 2,
    "babylon": ["gateway"] * 4 + ["hall"],
    "egypt1250": ["hypostyle"],
    "egypt1450": ["hypostyle"] * 4,
}


def test(s, d, debug=False):
    check(d == card(s), "card values")
    rays = []
    names = []
    foot = []
    for tag, v in zip(PAIRS[s.root], d["views"]):
        e = V(v["eye"])
        target = V(v["look"])
        direction = target - e
        rays.append([e, direction])
        names.append(tag)
    for x, y, heading in d["stand"]:
        z = s.surface(x, y)
        figure = Court("test", 1.0, 8)
        figure.figure(0, 0, 0)
        check(
            abs(np.ptp(np.concatenate([p.p for p in figure.parts]), axis=0)[2] - 1.7)
            < 0.00001,
            "height",
        )
        for p in figure.parts:
            p.p[:] = p.p @ rz(radians(heading)).T + [x, y, z]
            if p.mat != "char":
                continue
            point = p.p[p.p[:, 2].argmin()]
            foot.append((len(rays), point))
            rays.append([point + 0.21 * Z, -Z])
            names.append("foot")
        for z0 in (0.1, 0.25, 0.55, 0.8, 1.0, 1.3, 1.5, 1.69):
            for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
                rays.append([[x, y, z + z0], [np.cos(a), np.sin(a), 0.0]])
    check(len(foot) == 2 * len(d["stand"]), "feet")
    limit = len(rays)
    expected_side = None
    if s.root in ("tent", "babylon"):
        v = d["views"][0 if s.root == "tent" else -1]
        e = V(v["eye"])
        for sign in (-1, 1):
            aim = (
                V([sign * 0.79, 25, 2.147]) * s.cubit
                if s.root == "tent"
                else V([sign * 6.11, -0.098, 7.445])
            )
            rays.append([e, aim - e])
        expected_side = "ark-trim" if s.root == "tent" else "gateway"
    depth, idx = probes(pack(s), rays)
    ends = np.cumsum([len(p.f) for p in s.parts])
    rows = []
    for i, name in enumerate(names):
        check(idx[i] >= 0, "no hit " + name)
        hit = s.parts[np.searchsorted(ends, idx[i], side="right")]
        expected = 0.21 if name == "foot" else np.linalg.norm(rays[i][1])
        if debug:
            print(
                s.root,
                name,
                round(float(depth[i]), 3),
                round(float(expected), 3),
                hit.node,
                hit.mat,
                flush=True,
            )
        if name == "foot":
            check(abs(depth[i] - 0.21) <= 0.01, (s.root, "foot", depth[i]))
        elif not debug:
            check(
                depth[i] > 0.20 and depth[i] >= LIMITS[s.root][i] * expected,
                (s.root, name, "obstruction"),
            )
            check(
                hit.node in VISIBLE[s.root][i].split(),
                (s.root, name, "wrong subject", hit.node),
            )
        rows.append(
            [s.root, name, hit.node, hit.mat, f"{depth[i]:.6f}", f"{expected:.6f}"]
        )
    check(min(depth[len(names) : limit]) > 0.30, "standing room")
    if expected_side:
        for i in range(limit, len(rays)):
            hit = s.parts[np.searchsorted(ends, idx[i], side="right")]
            check(idx[i] >= 0 and hit.node == expected_side, ("side ray", i, hit.node))
            rows.append(
                [
                    s.root,
                    "side",
                    hit.node,
                    hit.mat,
                    f"{depth[i]:.6f}",
                    f"{np.linalg.norm(rays[i][1]):.6f}",
                ]
            )
    return rows


def main():
    rows = []
    for name in SITES:
        file = Path(name + ".part.json")
        if "--save" in sys.argv:
            with file.open("x", encoding="utf8") as f:
                json.dump(card(build(name)), f, ensure_ascii=False, indent=2)
                f.write("\n")
        d = json.loads(file.read_text())
        key = d["name"]
        check(
            d["call"] == f'build("{key}")'
            and d["module"] == "build.py"
            and key == name,
            "invalid call",
        )
        rows.extend(test(build(key), d, "--debug" in sys.argv))
    if "--debug" not in sys.argv:
        compare(
            "sightlines.csv",
            "model view hit material first_m aim_m",
            rows,
            "--record" in sys.argv,
        )
        print("Checked", len(rows), "central rays and feet")


if __name__ == "__main__":
    main()
