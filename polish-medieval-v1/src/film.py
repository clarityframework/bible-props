"""Fixed camera. Render 5 s without compositing imported imagery."""

from render import *
import sys


def movie(k):
    start = time.perf_counter()
    assert k in ("cloister", "nave")
    for i in range(120):
        if not i or k == "cloister":
            scene = Stage(k, i / 24)
        scene.now = i / 24
        im = (
            scene.render(k, 1280, 3, 6, cache=True)
            if k == "nave"
            else scene.render(k, 1280, 2, 3)
        )
        sys.stdout.buffer.write(im.tobytes())
        if i % 12 == 11:
            print(k, i + 1, round(time.perf_counter() - start, 2), "s", file=sys.stderr)


if __name__ == "__main__":
    movie(sys.argv[1])
