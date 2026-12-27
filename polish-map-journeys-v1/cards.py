"""Semantic cards for finished shots, with the original figure already in position."""

from pathlib import Path
import json
from stage import keys
from src.itinerary import title

labels = dict(
    sea=["船旅", "寄港", "ローマ", "ship", "Rome", "voyage"],
    ascent=["上り", "湖", "エルサレム", "elevation", "ascent"],
    exile=["バビロン", "帰還", "捕囚", "exile", "return"],
)


def card(k):
    d = json.loads(Path(f"placements/{k}.json").read_text())
    hour = d["camera"]["hour"]
    return dict(
        name="travel-" + k,
        kind="act",
        ja=title[k],
        words=labels[k],
        module="stage.py",
        call="make(" + repr(k) + ")",
        world="bible",
        hours=[hour],
        size_m=d["size_m"],
        views=[dict(**d["camera"], says=title[k] + "の地図と行程中の風景")],
        light=d["light"],
        never=["測量、航行、旅程の日付の根拠", "追加人物の足場"],
        **{
            "from": "使った部品.csv and 資料.md. Original code MIT. Base assets under source permissions."
        },
    )


if __name__ == "__main__":
    for k in keys:
        Path(f"travel-{k}.part.json").write_text(
            json.dumps(card(k), indent=2, ensure_ascii=False) + "\n"
        )
