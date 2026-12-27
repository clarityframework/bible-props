"""Measure from disk through a complete CPU test image, including the first BVH."""

from time import perf_counter

from render import load, render, titles


def check():
    for name in titles:
        t = perf_counter()
        scene = load(name)
        a = perf_counter()
        next(render(scene, 320, 1))
        elapsed = perf_counter() - t
        print(name, "read", round(a - t, 3), "ready", round(elapsed, 3), flush=True)
        assert elapsed < 60


if __name__ == "__main__":
    check()
