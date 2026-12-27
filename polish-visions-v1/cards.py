"""Machine-readable placement groups, attached to the actual decoded mesh."""

from stage import *


def card(w):
    d = w.info
    return dict(
        name="vision-" + w.key,
        kind="place",
        ja=d["title"],
        words=d["words"],
        module="stage.py",
        call=f"make('{w.key}')",
        world="bible",
        hours=[d["hour"]],
        size_m=w.size,
        ground="ground(x,y) -> z",
        stand=d["stand"],
        views=[{j: d[j] for j in ("eye", "look", "lens", "hour", "says")}],
        light=dict(sun=sun(w.key), lamps=[a[:3] for a in d["lamps"]]),
        never=["考古学的復元", "実在の景観", "座に人物を置く構図"],
        **{"from": f"models/{w.key}.glb, generated. New parts MIT. See 資料.md."},
    )


def placement(w):
    d = w.info
    a = {k: v for k, v in d.items() if k not in ("title", "words")}
    a.update(
        file=f"models/{w.key}.glb",
        objects=w.items,
        sun=sun(w.key),
        units="m",
        angle="degrees about Z",
        clock="GLB rest pose",
        animated=[w.doc["nodes"][i]["name"] for i in w.tracks],
    )
    return a


if __name__ == "__main__":
    (ROOT / "placements").mkdir(exist_ok=True)
    for k in KEYS:
        w = make(k)
        for path, data in ((f"vision-{k}.part.json", card(w)), (f"placements/{k}.json", placement(w))):
            (ROOT / path).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
