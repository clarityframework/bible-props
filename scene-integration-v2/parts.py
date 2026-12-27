import sys

sys.path.insert(0, "src")
from stage import *
from cards import arrange


def room(i):
    return Stage(arrange(ROOT / "cards", i))


def ground(s, x, y):
    xy = V([x, y])
    if s.d["id"] == 12 and np.linalg.norm(xy - [0.71, 1.096]) < 0.60:
        z, k = Rays(s.place).ground(xy, 0.12)
        if k[0] >= 0:
            return float(z[0])
    at = min(s.d["actors"], key=lambda a: np.linalg.norm(xy - a["position_m"][:2]))
    if np.linalg.norm(xy - at["position_m"][:2]) > 0.34:
        raise ValueError("outside contact patch")
    z, k = Rays(s.place).ground(xy, at["position_m"][2] + 0.11)
    if k[0] < 0:
        raise ValueError("no ground")
    return float(z[0])


def card(i):
    s = room(i)
    d = s.d
    k = f"pair{i:02}"
    obj = dict(
        name=k,
        kind="place",
        ja=d["ja"],
        words=[d["ja"], d["era"], d["place"], "pair"],
        module="parts.py",
        call=f"room({i})",
        size_m=np.diff(bounds(s.world(48)), axis=0)[0].round(5),
        ground="ground(s,x,y) -> z",
        stand=[[*p["position_m"][:2], p["yaw_deg"]] for p in d["actors"]],
        views=[dict(**d["view"], hour="day", says=d["ja"] + "に立つ二人")],
        light=dict(sun=d["light"]["sun"], lamps=[d["light"]["lamp"]] if d["light"]["power"] else []),
        never=["立ち位置は既存の二人の差替え専用", "別階の床探し", "年代確定や人物の同定"],
        **{"from": "使った部品.csv、cards/、SOURCES.md。組立コード MIT。"},
    )
    obj.update(hours=["day"])
    if i == 12:
        # Original bench yaw 180 from +Y; here 0 from -Y.
        obj["seat"] = [[0.71, 1.096, 0.439, 0]]
    if i <= 13:
        obj.update(world="bible")
    elif i <= 15:
        obj.update(world="medieval")
    elif i >= 18:
        obj.update(world="modern")
    save(ROOT / (k + ".part.json"), obj)


if __name__ == "__main__":
    for i in range(1, 21):
        card(i)
