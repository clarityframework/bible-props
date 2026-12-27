"""Cards describe a shot with its own figure, not an empty set."""

from pathlib import Path
import json
from stage import keys

titles = dict(tomb="岩窟墓の内から朝日を見る", storm="波間の小さな商船", candle="一灯の小部屋")
labels = dict(
    tomb=["墓", "朝", "入口", "岩", "tomb", "rolling stone", "dawn"],
    storm=["波", "商船", "嵐", "岸", "sea", "storm", "ship"],
    candle=["ろうそく", "灯", "机", "本", "修道士", "flame", "cell", "book"],
)


def card(k):
    d = json.loads(Path(f"placements/{k}.json").read_text())
    hour = d["camera"]["hour"]
    return dict(
        name="upright-" + k,
        kind="act",
        ja=titles[k],
        words=labels[k],
        module="stage.py",
        call=f"make({k!r})",
        world="medieval" if k == "candle" else "bible",
        hours=[hour],
        size_m=d["size_m"],
        views=[dict(**d["camera"], says=titles[k])],
        light=d["light"],
        never=[
            "個別の遺構の同定",
            "無人の場所への人物追加",
            "16世紀より前の室内" if k == "candle" else "実際の気象の記録",
        ],
        **{"from": "使った部品.csv and 資料.md. New code MIT. Source terms apply to the models."},
    )


if __name__ == "__main__":
    for k in keys:
        Path(f"upright-{k}.part.json").write_text(
            json.dumps(card(k), ensure_ascii=False, indent=2) + "\n"
        )
