from shoot import snap, init, root
from recipes import configs, names, views, jp
from parts import wall
import sys, json

out = root / "work/gallery"
out.mkdir(parents=True, exist_ok=True)


def render(name):
    i = names.index(name)
    c = configs[name]
    part = wall(name)
    card = dict(
        name=name,
        kind="place",
        ja=jp[i],
        words=[
            jp[i],
            *name.split("_"),
            "壁",
            "壁面",
            "wall",
            "門" if c.door else "窓",
            "arch" if c.arch else "lintel",
        ],
        module="parts.py",
        call=f"wall('{name}')",
        world="medieval" if i == 5 else "bible",
        hours=["day"],
        size_m=part["size_m"],
        ground="ground(x,y) -> z",
        stand=part["stand"],
        clear_m=part["clear_m"],
        light=dict(sun=part["sun"]),
        never=["耐力設計、実測値の引用、独立した石の取り外し"],
        **{"from": "Procedural geometry and materials, MIT. See LICENSE and 資料.md."},
    )
    card["views"] = []
    init(part["file"])
    for j, (eye, look, lens) in enumerate(views(i)):
        if j == 2:
            init(wall(name, "far")["file"])
        snap(eye, look, lens, out / f"{i}-{j}.jpg", 1440, 3, 10)
        card["views"].append(
            dict(
                eye=eye,
                look=look,
                lens=lens,
                hour="day",
                says=jp[i] + ["の表面と目地", "の開口と左の出隅", "の遠景"][j],
            )
        )
    (root / (name + ".part.json")).write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n")
    print(name, flush=True)


if __name__ == "__main__":
    for key in sys.argv[1:] or names:
        render(key)
