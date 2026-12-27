"""Build or test the JSON entry points. Coordinates here are Z up, in metres."""

import ast
import csv
import importlib
import json
from math import tan, radians
from pathlib import Path
import sys
import numpy as np
from mesh import V, Z, rz, unit
from tableau import PARTS, COUNTS, make
from frame import batch, shot
from view import trace, direction
from ground import Set

WORDS = {
    "siege": "包囲 城壁 土塁 攻城塔 煙 野営 siege ramp tower fire",
    "march": "行進 兵 旗 砂煙 槍 軍列 march standard column",
    "ranks": "壁 影 槍 兵士 wall army shadows",
    "runners": "逃げる 子ども 影 避難 wall fleeing shadows",
    "flight": "避難 荷物 杖 子ども 赤い空 flight bundles dusk",
    "square": "朝 処刑場 前 広場 殉教 before square stake",
    "ashes": "殉教 朝 広場 炉 花 灰 after empty ashes",
    "street": "残された通り 履物 旗 開いた扉 sandals street remains",
}
HOUR = {
    "noon": "day",
    "early": "day",
    "amber": "day",
    "dust": "day",
    "flight": "dusk",
    "moon": "night",
    "shadows": "dusk",
    "alba": "day",
}


def card(s, g):
    key = s.key
    size = np.ptp(g[0][:, :3], axis=0)
    views = [
        dict(
            eye=eye, look=look, lens=18 / tan(radians(fov * 0.5)), hour=HOUR[k], says=ja
        )
        for eye, look, fov, _, k, ja in s.shots
    ]
    light = dict(lamps=s.lights)
    if len({a[4] for a in s.shots}) == 1:
        light["sun"] = direction(s.shots[0][4]).tolist()
    return dict(
        name=key,
        kind="place",
        ja=PARTS[key],
        words=WORDS[key].split(),
        module="tableau.py",
        call=f"make(kind='{key}', clock=0, seed=70, count=None)",
        world="bible",
        hours=list(dict.fromkeys(v["hour"] for v in views)),
        size_m=size.tolist(),
        ground=f"ground('{key}', x, y) -> z",
        stand=s.stand,
        views=views,
        light=light,
        never=["戦闘の接写", "正確な測量図や時刻の再現", "負傷や死亡を見せる演出"],
        **{"from": "手続き生成、資料と利用条件は SOURCES.md"},
    )


def test(path):
    d = json.loads(path.read_text())
    assert d["module"] == "tableau.py"
    mod = importlib.import_module(Path(d["module"]).stem)
    c = ast.parse(d["call"], mode="eval").body
    assert isinstance(c, ast.Call) and c.func.id == "make"
    s = getattr(mod, c.func.id)(
        **{k.arg: ast.literal_eval(k.value) for k in c.keywords}
    )
    geo = batch(s)
    assert d == json.loads(json.dumps(card(s, geo), ensure_ascii=False))
    assert d["name"] == path.name.split(".")[0]
    assert not d.get("seat")
    rays = []
    for x, y, yaw in d["stand"]:
        z = mod.ground(s.key, x, y)
        person = Set("probe")
        p = V([x, y, z])
        R = rz(radians(yaw))
        for k in (-1, 1):
            foot = p + R @ V([k * 0.104, 0.038, 0.041])
            person.box(foot, [0.102, 0.222, 0.082], "hide", R)
            person.rod(foot, p + Z * 0.945, 0.053, "skin", 7)
        person.rod(p + Z * 0.86, p + Z * 1.478, 0.168, "linen")
        person.oval(p + Z * 1.576, [0.103, 0.105, 0.124], "skin")
        points = np.concatenate([v.p for v in person.parts])
        assert abs(np.ptp(points[:, 2]) - 1.70) < 0.00001
        for u in points[points[:, 2] < z + 1e-5]:
            rays.append([u + Z * 0.25, u - Z * 0.25])
    result = trace(geo, rays)
    error = np.max(abs(result[:, 0] - 0.25))
    views = []
    for j, cam in enumerate(d["views"]):
        eye, look = map(V, (cam["eye"], cam["look"]))
        axis = unit(look - eye)
        side = unit(np.cross(axis, Z))
        up = np.cross(side, axis)
        seg = [
            [
                eye,
                eye
                + 60
                * unit(
                    axis + side * (a * 9 / cam["lens"]) + up * (b * 4.5 / cam["lens"])
                ),
            ]
            for a in (-1, 0, 1)
            for b in (-1, 0, 1)
        ]
        hit = trace(geo, seg)
        image, _ = shot(s, j, geo=geo, width=320, rays=2)
        views.append(
            [
                s.key,
                j,
                len(s.stand),
                round(1000 * float(error), 4),
                float(hit[4, 0]),
                float(hit[:, 0].min()),
                round(float(np.std(image)), 3),
            ]
        )
        print(views[-1], flush=True)
        assert hit[:, 0].min() > 1 and hit[4, 0] > 1.5 and np.std(image) > 9
    assert np.all(result[:, 1] >= 0) and error <= 0.01
    if s.key in COUNTS:
        assert len(s.actors) == COUNTS[s.key]
        for j, p in enumerate(s.actors):
            if j:
                assert p[1] != s.actors[j - 1][1]
            if s.key == "march" and j >= 5:
                assert p[1] != s.actors[j - 5][1]
    return views


if __name__ == "__main__":
    rows = []
    for key in PARTS:
        path = Path(key + ".part.json")
        if "--write" in sys.argv:
            s = make(key)
            path.write_text(
                json.dumps(card(s, batch(s)), indent=2, ensure_ascii=False) + "\n"
            )
        rows.extend(test(path))
    with open("views.csv", "w") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(
            "key view stands foot_max_mm centre_m nearest_m intensity_sd".split()
        )
        wr.writerows(rows)
