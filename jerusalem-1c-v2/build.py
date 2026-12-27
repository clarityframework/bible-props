from pathlib import Path
import sys, time, json

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from homes import *
from approach import entrance, festival
from district import build
from street import make_street
from outer import precinct
from sanctum import courts


def one(key):
    t = time.perf_counter()
    s = BUILD[key]()
    s.save(key)
    if key == "camp":
        (ROOT / "lamps" / "smoke.json").write_text(json.dumps(s.fires) + "\n")
    (ROOT / "lamps" / (key + ".json")).write_text(json.dumps(getattr(s, "lamps", []), indent=2) + "\n")
    print(
        key, "generation and export", round(time.perf_counter() - t, 4), getattr(s, "stats", {}), flush=True
    )


BUILD = dict(
    hills=build,
    courts=courts,
    precinct=precinct,
    ascent=make_street,
    lane=small,
    court=wealthy,
    gate=entrance,
    camp=festival,
)


def export(keys):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=min(4, len(keys))) as pool:
        list(pool.map(one, keys))


if __name__ == "__main__":
    for d in ["lamps", "models", "work", "preview", "textures"]:
        (ROOT / d).mkdir(exist_ok=True)
    export(sys.argv[1:] or BUILD)
