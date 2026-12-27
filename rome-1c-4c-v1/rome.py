"""Load one aligned film set at a time. All CPU queries use metres, Z up."""

import sys, time, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import view
from view import unit, V, ptr, lib, ROOT

YEARS = [64, 312]
SETS = {
    "forum": ("広場と演壇", "広場 演壇 神殿 政庁 forum rostra"),
    "insula": ("集合住宅の路地", "集合住宅 路地 街路 洗濯物 insula street"),
    "river": ("川と二連橋", "川 橋 テヴェレ川 舟 Tiber bridge"),
    "road": ("街道と墓", "街道 墓 城門 水道 aqueduct tomb road"),
    "attic": ("上階の貸し間", "上階 小部屋 寝台 attic flat"),
    "shop": ("一階の店", "店 店先 壺 食べ物 taberna shop"),
    "hall": ("邸宅の広間", "広間 邸宅 集会 雨水池 domus atrium"),
    "rental": ("借家の部屋", "借家 監視 書き物 lodging custody"),
    "cell": ("地下の石室", "地下 石牢 監房 格子 prison cell"),
    "arena": ("競技場の外壁と入口", "競技場 暗い通路 入口 arcade approach"),
}
ACTIVE = None


def cast(origins, dirs):
    p = np.ascontiguousarray(origins, "f").reshape(-1, 3)
    d = np.ascontiguousarray(np.broadcast_to(unit(V(dirs)), p.shape), "f")
    t = np.empty(len(p), "f")
    ids = np.empty(len(p), "i")
    lib.identify(len(p), ptr(p), ptr(d), ptr(t), ptr(ids))
    return t.astype(float), ids


def ground(x, y):
    if ACTIVE is None:
        raise RuntimeError("Call make first")
    h = ACTIVE["level"] + 0.217
    t, k = cast([x, y, h], [0, 0, -1])
    if k[0] < 0 or t[0] > 1.0:
        raise ValueError("No nearby floor at the active level")
    return float(h - t[0])


def make(place="forum", year=64):
    global ACTIVE
    if place not in SETS or year not in YEARS:
        raise ValueError((place, year))
    key = place + str(year)
    d = json.loads((ROOT / "scenes" / (key + ".json")).read_text())
    assert d["set"] == place and d["year"] == year
    view.setshot((key,))
    ACTIVE = d
    return dict(
        **d,
        ground=ground,
        files=[ROOT / "models" / (key + ".glb")],
        size_m=view.extents[key],
        lamps=json.loads((ROOT / "lamps" / (key + ".json")).read_text()),
    )


def card(place, year):
    entry = make(place, year)
    title, terms = SETS[place]
    words = ["ローマ", "Rome", str(year), *terms.split()]
    if place == "arena":
        tag = ["円形闘技場", "Colosseum"] if year == 312 else ["大競技場", "Circus Maximus"]
        words.extend(tag)
        title = tag[0] + "の外と通路"
    if place == "forum" and year == 312:
        words += ["凱旋門"]
    views = []
    for text, eye, look, angle, h, room in entry["shots"].values():
        ray = V(look) - eye
        dist, index = cast(eye, ray)
        aim = V(eye) + unit(ray) * min(dist[0], np.linalg.norm(ray))
        views.append(
            dict(
                eye=eye,
                look=aim.round(6).tolist(),
                lens=round(float(18 / np.tan(np.radians(angle / 2))), 6),
                hour=["day", "day", "dusk", "night", "day"][h],
                says=text,
            )
        )
    return dict(
        name=f"rome-{place}-{year}",
        kind="place",
        ja="ローマ " + title + f"（{year}年）",
        words=words,
        module="rome.py",
        call=f"make('{place}', {year})",
        world="bible",
        hours=["day", "dusk", "night"],
        size_m=entry["size_m"],
        ground="ground(x,y) -> z",
        stand=entry["stand"],
        views=views,
        clear_m=0.3,
        light=dict(sun=unit(V(view.L[1][0])).tolist(), lamps=entry["lamps"]),
        never=["測量図", "他の年代との合成", "競技場内部"],
        **{
            "from": "Original code and procedural surfaces in rome-1c-4c-v1, using geometry and rendering utilities from jerusalem-1c-v2. No external assets. See 資料.md."
        },
    )
