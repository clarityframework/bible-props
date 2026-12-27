"""Four independent late-antique sets, metres, east / north / up."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from atelier import *

SETS = {
    "aula": ["湖畔の長堂", "会議 広間 長椅子 金の小椅子 hall basilica benches"],
    "shore": ["湖岸と街門", "湖 宮殿 庭 門 道 荷物 garden lake road gate baggage"],
    "lodging": ["司教の一室", "司教 寝台 宿 chamber lodging bishop"],
    "scribe": ["書記の部屋", "文書 ろう板 羊皮紙 訂正 Greek wax scribe parchment"],
}


def ground(x, y):
    import view

    if view.active is None:
        raise RuntimeError("load a set first")
    t, i = cast([x, y, 0.105], -Z)
    if i[0] < 0 or t[0] > 0.28:
        raise ValueError("outside the walkable level")
    return float(0.105 - t[0])


def cast(points, directions):
    import view

    p = np.ascontiguousarray(points, "f").reshape(-1, 3)
    d = np.ascontiguousarray(np.broadcast_to(unit(V(directions)), p.shape), "f")
    t = np.empty(len(p), "f")
    i = np.empty(len(p), "i")
    view.lib.identify(len(p), view.ptr(p), view.ptr(d), view.ptr(t), view.ptr(i))
    return t.astype(float), i


def make(name="aula"):
    import view

    if name not in SETS:
        raise ValueError(name)
    a = json.loads((ROOT / f"scenes/{name}.json").read_text())
    view.setshot((name,))
    return dict(
        **a,
        files=[ROOT / f"models/{name}.glb"],
        ground=ground,
        size_m=view.extents[name],
        lamps=json.loads((ROOT / f"lamps/{name}.json").read_text()),
    )


def card(name):
    import view

    title, terms = SETS[name]
    k = make(name)
    views = []
    for title2, eye, look, f, h, indoor in k["shots"].values():
        views.append(
            dict(
                eye=eye,
                look=look,
                lens=round(float(18 / np.tan(np.radians(f / 2))), 7),
                hour=["day", "day", "dusk"][h],
                says=title2,
            )
        )
    a = dict(
        name="nicaea-" + name,
        kind="place",
        ja=title,
        words=["ニケア", "Nicaea", "325", *terms.split()],
        module="lake.py",
        call=f"make('{name}')",
        world="bible",
        hours=["day", "dusk"],
        size_m=k["size_m"],
        ground="ground(x,y) -> z",
        stand=k["stand"],
        views=views,
        clear_m=0.3,
        light=dict(sun=unit(V(view.L[1][0])).tolist(), lamps=k["lamps"]),
        never=["実測による遺構図", "別の時代の堂内", "水面上での立ち位置"],
    )
    if k["seat"]:
        a["seat"] = k["seat"]
    a["from"] = "Lakeside 325. Original procedural GLB, MIT. See 資料.md."
    return a


def geometry(name="aula"):
    from hall import hall
    from rooms import rooms
    from shore import shore

    s = Site(325, 325 + list(SETS).index(name))
    s.seat = []
    if name == "aula":
        hall(s)
    elif name == "shore":
        shore(s)
    else:
        rooms(s, name == "scribe")

    return s


def dump(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def build(name):
    s = geometry(name)
    s.save(name)
    dump(f"lamps/{name}.json", s.lights)
    dump(f"lamps/{name}-haze.json", [])
    dump(f"scenes/{name}.json", dict(shots=s.shots, stand=s.spots, seat=s.seat))


if __name__ == "__main__":
    (ROOT / "scenes").mkdir(exist_ok=True)
    for k in sys.argv[1:] or SETS:
        build(k)
        dump(f"nicaea-{k}.part.json", card(k))
