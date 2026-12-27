"""Slots replace the delivered walker. Height is local to the continuous footrest."""

from build import *


def galilee():
    return Room("galilee", 3)


def jordan():
    return Room("jordan", 3)


def desert():
    return Room("desert", 3)


def spot(i, x, y):
    a, b, h, _ = slots[i]
    if np.hypot(a - x, b - y) > 0.31:
        raise ValueError("Only within 31 cm of this stand")
    return h


def beach(x, y):
    return spot(0, x, y)


def bend(x, y):
    return spot(1, x, y)


def chalk(x, y):
    return spot(2, x, y)


def card(s):
    lo = []
    hi = []
    for _, _, v, *_ in s.world(0):
        lo.append(v[:, :3].min(0))
        hi.append(v[:, :3].max(0))
    d = dict(
        name=s.key,
        kind="place",
        ja=names[s.i],
        words=[
            ["湖", "夜明け", "玄武岩", "Galilee", "shore", "dawn"],
            ["河岸", "流れ", "葦", "Jordan", "reeds"],
            ["枯れ谷", "石灰岩", "荒れ野", "Judean", "desert"],
        ][s.i],
        module="banks.py",
        call=s.key + "()",
        world="bible",
        hours=["day"],
        size_m=np.max(hi, 0) - np.min(lo, 0),
        ground=["beach", "bend", "chalk"][s.i] + "(x,y) -> z",
        stand=s.stands,
        views=[dict(eye=s.eye, look=s.look, lens=s.lens, hour="day", says=names[s.i])],
        light=dict(sun=s.light(0)[0]),
        never=[
            "実在地点の測量資料",
            "背後からの眺め",
            "人物を抜かずに同じ所へ追加",
            "立ち位置から31cmを超える地面の問い合わせ",
        ],
    )
    d["from"] = (
        "terrain-v1, sky-v1, speaking-body-v1 and "
        + [
            "mountains-rocks-v1, air-and-light-v1, weather-events-v2",
            "olive-grove-v4, weather-events-v2",
            "mountains-rocks-v1",
        ][s.i]
        + " / MIT and owner-authorized adaptations. See SOURCES.md"
    )
    return d


if __name__ == "__main__":
    for key in keys:
        save(key + ".part.json", card(globals()[key]()))
