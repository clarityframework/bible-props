"""Call one scene in metres. Seat and floor positions are replacement points."""

from build import *


def aula():
    return Room("aula", 3)


def scribe():
    return Room("scribe", 3)


def shore():
    return Room("shore", 3)


def floor(x, y):
    return 0.0


def bank(x, y):
    return -0.008


def card(s):
    lo = []
    hi = []
    for n, m, v, f in s.world(0):
        lo.append(v[:, :3].min(0))
        hi.append(v[:, :3].max(0))
    h = "night" if s.i == 1 else "day"
    d = dict(
        name=s.key,
        kind="place",
        ja=names[s.i],
        words=[
            ["広間", "司教", "長椅子", "council", "listeners"],
            ["書記室", "灯火", "紙", "writing", "lamp"],
            ["湖岸", "荷", "出航", "巻物", "lakeside", "skiff"],
        ][s.i],
        module="lake.py",
        call=s.key + "()",
        world="bible",
        hours=[h],
        size_m=np.max(hi, 0) - np.min(lo, 0),
        ground=("bank" if s.i == 2 else "floor") + "(x,y) -> z",
        views=[dict(eye=s.eye, look=s.look, lens=s.lens, hour=h, says=names[s.i])],
        light=dict(sun=s.light(0)[0], lamps=s.lamps),
        never=[
            "写実的な顔の接写",
            "建物の実測復元",
            "元の人物を残した同じ位置への重ね置き",
            "札の位置以外での地面の高さの推定",
        ],
    )
    if s.seats:
        d["seat"] = s.seats
    if s.stands:
        d["stand"] = s.stands
    d["from"] = (
        "nicaea-325-v1 + "
        + [
            "listening-crowd-v1, seated-cloth-v1 (GNM Apache-2.0)",
            "writing-v1, speaking-body-v1",
            "early-church-v1, speaking-body-v1",
        ][s.i]
        + " / MIT and authorized adaptations, see SOURCES.md"
    )
    return d


if __name__ == "__main__":
    for fn in (aula, scribe, shore):
        s = fn()
        save(s.key + ".part.json", card(s))
