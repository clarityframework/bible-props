import json
import sys

import places
from places import INFO, ROOT
from views import ANGLES, HOURS, SHOTS, TEXT


def card(loc, p):
    ja, words, era = INFO[loc]
    views = []
    for job, (name, eye, look, lens, light) in SHOTS.items():
        if loc != name or job in ANGLES:
            continue
        hour = dict(lamp="night", dusk="dusk").get(light, "day")
        views.append(dict(eye=eye, look=look, lens=lens, hour=hour, says=TEXT[job], preset=job))
    sun = next(HOURS[l][0] for q, e, t, f, l in SHOTS.values() if q == loc and l != "lamp")
    return dict(
        name=loc,
        kind="place",
        ja=ja,
        words=words.split(),
        module="places.py",
        call=f"{loc}(door={p.angle})",
        world=era,
        hours=list(dict.fromkeys(v["hour"] for v in views)),
        size_m=p.size,
        ground="ground(x,y) -> z",
        stand=p.stand,
        seat=p.seat,
        views=views,
        light=dict(sun=sun, lamps=[l["xyz"] for l in p.lamps]),
        never=["実測復元としての利用", "指定年代外の資料としての利用"],
        **{"from": "Procedural geometry and textures. Repository terms apply. See SOURCES.md."},
    )


def write(loc):
    p = getattr(places, loc)()
    (ROOT / "models").mkdir(exist_ok=True)
    p.write(ROOT / "models" / (loc + ".glb"))

    def dump(folder, fn, obj):
        (ROOT / folder / fn).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

    dump("models", loc + ".json", dict(lamps=p.lamps, hinges=p.pins))
    dump("src", loc + ".part.json", card(loc, p))


if __name__ == "__main__":
    for loc in sys.argv[1:] or INFO:
        write(loc)
