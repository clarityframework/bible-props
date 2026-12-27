"""Callable sets and address cards. Actor coordinates are replacement slots."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from sets import *


def door():
    return make(1)


def supper():
    return make(2)


def passage():
    return make(3)


def pool():
    return make(4)


def court():
    return make(5)


def nave():
    return make(6)


def grade(x, y):
    return 0.0


def font_grade(x, y):
    if abs(x) < 0.69 and abs(y) < 0.81:
        return -0.46
    if abs(x) <= 0.91 and abs(y) <= 1.03:
        return 0.50
    return 0.0


def hall_grade(x, y):
    if abs(x) < 3.345 and 4.28 <= y <= 7.702:
        return 0.604
    for j in range(3):
        if abs(x) < 3.326 and abs(y - 3.22 - j * 0.424) < 0.212:
            return (j + 1) * 0.155
    return 0.0


def nave_grade(x, y):
    if abs(x) < 4.06:
        if 13.28 < y < 16.79:
            return 0.462
        for j in range(3):
            if abs(y - 12.39 - j * 0.356) < 0.178:
                return 0.154 * (j + 1)
    return 0.0


def card(i, s):
    name = ids[i - 1]
    ja = titles[i - 1]
    time = ["night", "night", "night", "day", "day", "day"][i - 1]
    tag = [
        "戸をたたく knock",
        "パンを分ける table meal",
        "灯皿を持つ catacomb",
        "洗礼 baptism",
        "裁判 tribunal",
        "朝の光 basilica dawn",
    ][i - 1]
    eye, q, f = s.view
    points = np.vstack([w[:, :3] for _, _, w, _ in s.at(s.group(), 0)]).astype(float)
    sun = s.sun(0)
    a = dict(
        name=name,
        kind="place",
        ja=ja,
        words=[ja, name, *tag.split()],
        module="atrium.py",
        call=name + "()",
        world="bible",
        hours=[time],
        size_m=np.ptp(points, axis=0),
        ground=["grade", "grade", "grade", "font_grade", "hall_grade", "nave_grade"][i - 1] + "(x,y) -> z",
        views=[dict(eye=eye, look=q, lens=f, hour=time, says=ja)],
        light=dict(lamps=[l[0] for l in s.lamps]),
        never=[
            "人物を重ねて追加しない。足位置は同じ人を差し替える時のもの",
            "特定遺構の現況測量として使わない",
        ],
    )
    if s.power:
        a["light"]["sun"] = sun
    for key in ("stand", "seat"):
        if getattr(s, key):
            a[key] = getattr(s, key)
    a["from"] = "Generated geometry, MIT. Measurements and comparisons in SOURCES.md"
    return a


if __name__ == "__main__":
    for i, name in enumerate(ids, 1):
        write(name + ".part.json", card(i, make(i)))
