"""Write exactly two views for each of the six subjects."""

from pathlib import Path
from time import perf_counter
import argparse
import csv
from frame import shot, batch
from tableau import make

PAIRS = [
    ("siege", "siege"),
    ("march", "march"),
    ("street", "street"),
    ("ranks", "runners"),
    ("flight", "flight"),
    ("square", "ashes"),
]

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--samples", type=int, default=2)
    p.add_argument("--group", type=int, choices=range(1, 7))
    args = p.parse_args()
    out = Path("stills")
    out.mkdir(exist_ok=True)
    for i, keys in enumerate(PAIRS, 1):
        if args.group and args.group != i:
            continue
        for j, key in enumerate(keys):
            art = make(key)
            view = j if keys[0] == keys[1] else 0
            geo = batch(art)
            image, elapsed = shot(
                art, view, geo=geo, width=args.width, aa=args.samples, rays=4
            )
            filename = str(i) + "ab"[j] + ".jpg"
            image.save(out / filename, quality=92, subsampling=0)
            print(filename, key, len(geo[1]), round(elapsed, 3), flush=True)
