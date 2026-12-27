"""Export tabletop prop cards from the assembled GLB and production camera."""

import json
from parts import NAMES, CAP, ROOT, load

words = {
    "book": ["本", "羊皮紙", "ギリシャ語", "めくる", "parchment", "codex", "turn page"],
    "tablet": ["蝋板", "ろう板", "へら", "尖筆", "ラテン語", "wax tablet", "stylus"],
    "seal": ["封蝋", "印の指輪", "銀貨", "seal", "signet", "silver coin"],
}


def card(k):
    s = load(k)
    scene = s.meta
    cam = scene["camera"]
    view = {key: cam[key] for key in ["eye", "look", "lens", "hour"]}
    view["says"] = CAP[k]
    return dict(
        name=k,
        kind="prop",
        ja=NAMES[k],
        words=words[k],
        module="parts.py",
        call=f"load('{k}', seconds=0.0)",
        hours=[cam["hour"]],
        size_m=s.size(),
        views=[view],
        light=dict(sun=scene["sun"], lamps=[o["xyz"] for o in scene["lamps"]]),
        never=[
            "全身を置く床や通路",
            "特定の遺物・発掘地の測量や銘文の復元",
            "腕の全体を見せる引きの画角",
        ],
        **{
            "from": "使った部品.csv・資料.md。組立コードはMIT、元の造形は所有者の使用許可を含む。関節仕様はApache 2.0。"
        },
    )


if __name__ == "__main__":
    for k in NAMES:
        (ROOT / (k + ".part.json")).write_text(
            json.dumps(card(k), ensure_ascii=False, indent=2) + "\n"
        )
