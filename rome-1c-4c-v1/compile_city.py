import json, time, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from atelier import Site, ROOT
from forum import forum

from quarter import district
from river import bridge
from road import road
from houses import chamber, hall, shop, attic, rental
from arena import arena

BUILD = {
    "arena": arena,
    "cell": chamber,
    "hall": hall,
    "shop": shop,
    "attic": attic,
    "rental": rental,
    "road": road,
    "river": bridge,
    "insula": district,
    "forum": forum,
}
YEARS = [64, 312]


def build(k, y):
    key = k + str(y)
    s = Site(y, 1248 + sum(map(ord, k)))
    BUILD[k](s)
    s.save(key)
    for tag, data in [("", s.lights), ("-haze", s.haze)]:
        (ROOT / "lamps" / (key + tag + ".json")).write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n"
        )
    meta = dict(
        set=k,
        year=y,
        structures=sorted(s.tags),
        shots=s.shots,
        stand=s.spots,
        level=s.floor,
        inscriptions=s.lines,
    )
    (ROOT / "scenes" / (key + ".json")).write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    for d in ("scenes", "work", "models", "lamps", "preview"):
        (ROOT / d).mkdir(exist_ok=True)
    for k in sys.argv[1:] or BUILD:
        for y in YEARS:
            build(k, y)
