"""Time only drawing, including acceleration build; report mesh preparation separately."""

from time import perf_counter
import csv
from statistics import median
from tableau import make
from frame import batch, shot


def benchmark():
    scenes = {}
    prep = {}
    for n in (0, 500):
        start = perf_counter()
        s = make("march", count=n)
        geo = batch(s)
        prep[n] = perf_counter() - start
        assert len(s.actors) == n
        scenes[n] = s, geo
        shot(s, geo=geo, width=320, rays=4)
    for angle in (0, 1):
        times = {0: [], 500: []}
        rows = []
        for rep in range(5):
            for n in ((0, 500) if rep % 2 == 0 else (500, 0)):
                s, geo = scenes[n]
                image, elapsed = shot(s, angle, geo=geo, width=1920, aa=1, rays=5)
                assert image.size == (1920, 1080)
                times[n].append(elapsed)
                rows.append((angle, rep, n, len(geo[0]), len(geo[1]), prep[n], elapsed))
        ratio = median(times[500]) / median(times[0])
        print(angle, ratio, times, flush=True)
        with open(f"time-{angle}.csv", "w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(
                "camera round people vertices triangles build_pack_s draw_s ratio_of_medians".split()
            )
            for row in rows:
                w.writerow([*row, ratio])
        assert ratio <= 1.5


if __name__ == "__main__":
    benchmark()
