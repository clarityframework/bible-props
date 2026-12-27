"""Stream tightly packed RGB frames to standard output. No sound or external commands."""

import sys
import time

from depth import abyss, descend
from preview import draw
from works import aim


def main():
    s = aim(abyss(), 0)
    t = time.monotonic()
    for i in range(120):
        im, _ = draw(descend(s, i / 24), 1280, 3, 3)
        sys.stdout.buffer.write(im.tobytes())
        if i % 12 == 11:
            print(i + 1, round(time.monotonic() - t, 2), file=sys.stderr)


if __name__ == "__main__":
    main()
