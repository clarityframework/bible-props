"""Recompute machine-readable placards from glTF and shot parameters."""

from parts import *

NAMES = {
    "camp": "野営地と空の水ため 野営 天幕 穴 camp tent cistern",
    "road": "隊商の道 荷物 足跡 蹄 caravan road tracks",
    "house": "柱廊と織機のある家 日干し煉瓦 中庭 家 地機 estate courtyard loom",
    "cell": "木戸の牢 高窓 格子 足かせ prison cell",
    "hall": "宮殿の広間 柱 王座 palace audience hall",
    "plenty": "豊作の穀倉 倉 麦 升 書記 granary harvest",
    "famine": "空の穀倉 飢饉 升 麦 empty granary famine",
    "grain_lid": "木ぶた 穀倉 取っ手 silo lid",
    "wood_door": "片開きの木戸 戸 扉 wood door",
    "prison_door": "格子窓付き木戸 牢 扉 prison door",
    "silver_cup": "銀の杯 杯 銀器 silver cup",
    "seal_ring": "金の指輪 印章 指輪 ring signet",
    "weighed_silver": "銀の包み 銀片 布包み weighed silver",
    "grain_sack": "麦の入った開き袋 麻袋 grain sack wheat emmer",
    "sleeved_coat": "色柄の長袖上着 長袖 衣 coat garment",
    "spice": "香料袋 隊商 香料 spice bundle",
    "incense": "乳香袋 乳香 樹脂 frankincense resin",
    "myrrh": "没薬袋 没薬 香料 myrrh resin",
    "travel_sack": "口を縛った袋 麦 荷物 tied sack",
    "gauge": "身長1.70mの木型 寸法 身長 人形 mannequin scale",
    "fittings": "寸法合わせの見本室 木型 手 ふた 袋 杯 inspection scale",
}
STANDS = {
    "camp": [[1.42, -1.11, 0], [-0.32, 0, 0]],
    "road": [[1.4, -1.9, 0], [-1, 3.8, 0]],
    "house": [[-1.781, 0.19, 0], [-2.04, 4.895, 0], [3.119, -3.453, 0]],
    "cell": [[0.73, -0.61, 0], [1.12, 1.445, 0]],
    "hall": [[1.856, -0.346, 0], [-1.91, 0.31, 0]],
    "plenty": [[0.157, -3.77, 0], [1.469, -3.167, 0]],
    "famine": [[0.157, -3.77, 0], [1.469, -3.167, 0]],
    "fittings": [[0.0, -1.302, 0]],
}


def card(k):
    s = load(k)
    label, *w = NAMES[k].split()
    obj = dict(
        name=k,
        kind="person" if k == "gauge" else "prop" if k in ITEMS else "place",
        ja=label,
        words=[label] + w,
        module="parts.py",
        call=f"load('{k}', angle=None)",
        world="bible",
        size_m=s.size(),
        never=["年代や出土地を特定する資料には使えない"]
        if k not in ("fittings", "gauge")
        else ["人体の最終表示に使わない"],
    )
    obj["from"] = "Local procedural mesh, MIT • 資料.md"
    if k in STANDS:
        obj.update(ground="ground(x,y) -> z", stand=STANDS[k])
    views = []
    keys = []
    for tag, (loc, e, q, f, h) in SHOTS.items():
        if loc != k:
            continue
        views.append(dict(eye=e, look=q, lens=f, hour="day", says=CAP[tag]))
        keys.append(h)
    if views:
        obj.update(
            views=views,
            hours=["day"],
            light=dict(
                sun=HOURS[keys[0]][0],
                lamps=s.lights[:, :3].tolist() if len(s.lights) else [],
            ),
        )
    return obj


if __name__ == "__main__":
    assert set(NAMES) == set(SITES) | set(ITEMS)
    for k in NAMES:
        (ROOT / (k + ".part.json")).write_text(
            json.dumps(card(k), ensure_ascii=False, indent=2) + "\n"
        )
