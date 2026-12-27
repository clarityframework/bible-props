"""Fixed camera. Render 5 s without compositing imported imagery."""

from render import *
import sys


def movie(k):
    start = time.perf_counter()
    assert k in ("noon", "veil")
    for i in range(120):
        scene = Stage(k, i / 24)
        im = scene.render(k, 1280, 2, 4)
        sys.stdout.buffer.write(im.tobytes())
        if i % 12 == 11:
            print(k, i + 1, round(time.perf_counter() - start, 2), "s", file=sys.stderr)


if __name__ == "__main__":
    movie(sys.argv[1])
