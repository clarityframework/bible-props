"""Build any one place or the three complete sets and view coordinates."""

from pathlib import Path
import argparse, json
from time import perf_counter
import numpy as np
from stages import build, KEYS, PERIODS
from export import GLB

NIGHT = ["market", "inn", "meal", "house"]
CLOSE = [("market", 0), ("market", 1), ("inn", 0), ("meal", 0), ("villa", 0), ("joiner", 0)]


def meta(s):
    return dict(
        kind=s.root,
        era=s.era,
        seed=s.seed,
        metres=True,
        up="Z",
        views=s.camera,
        detail=s.detail,
        daylight=s.hour,
        lamps=s.lights,
        openings=s.openings,
        cushions=s.points,
        walk=s.access,
        group=s.crowd,
        objects=s.used,
        triangles=sum(len(i.f) for i in s.parts),
    )


def record(s, out):
    out.mkdir(parents=True, exist_ok=True)
    path = out / (s.root + ".glb")
    obj = GLB(s)
    obj.write(path)
    r = meta(s)
    r["bytes"] = path.stat().st_size
    path.with_suffix(".json").write_text(
        json.dumps(r, ensure_ascii=False, default=lambda x: np.asarray(x).tolist(), indent=1)
    )
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--era", choices=PERIODS)
    p.add_argument("--place", choices=KEYS)
    p.add_argument("--out", type=Path, default=Path("assets"))
    p.add_argument("--seed", type=int, default=57)
    a = p.parse_args()
    for era in [a.era] if a.era else PERIODS:
        for key in [a.place] if a.place else KEYS:
            start = perf_counter()
            r = record(build(key, era, a.seed), a.out / era)
            print(
                era,
                key,
                r["bytes"],
                r["triangles"],
                len(r["objects"]),
                round(perf_counter() - start, 3),
                flush=True,
            )


if __name__ == "__main__":
    main()
