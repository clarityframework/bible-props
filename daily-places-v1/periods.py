"""Join actual per-scene counts to the Met object dates, carrying no imagery."""

from pathlib import Path
import json, csv
from collections import Counter
from objects import PERIODS, ALLOWED


def table():
    items = json.loads(Path("household/met.json").read_text())
    freq = []
    for era in PERIODS:
        freq.append(
            Counter(
                o[1]
                for p in Path("assets", era).glob("*.json")
                for o in json.loads(p.read_text())["objects"]
            )
        )
    with open("reports/period.csv", "w", encoding="utf-8-sig") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["品", "年代", "所蔵番号", "基準mm", "使用できる設定", *PERIODS, "範囲外", "出典"])
        assert set().union(*freq) == set(ALLOWED)
        for row in items:
            i = row["no"]
            if i not in ALLOWED:
                continue
            dates = [e for e in PERIODS if e[0] in ALLOWED[i]]
            times = [c[i] for c in freq]
            bad = sum(n for e, n in zip(PERIODS, times) if e not in dates)
            assert bad == 0
            w.writerow(
                [
                    row["label"],
                    row["date"],
                    row["accession"],
                    "×".join(map(str, row["mm"])),
                    "/".join(dates),
                    *times,
                    bad,
                    "https://www.metmuseum.org/art/collection/search/" + str(row["met"]),
                ]
            )


if __name__ == "__main__":
    table()
