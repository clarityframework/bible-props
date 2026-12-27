"""Doorway dimension studies for the wayhouse."""

from pathlib import Path
from doorway import KNOBS, TRY
from land import Land
from mesh import V
from view import draw, pack


def frame(options):
    s = Land("post", 19)
    p = {**KNOBS, **options}
    w = p["width"]
    h = p["height"]
    d = p["thick"]
    s.node = "portal"
    for sign in [-1, 1]:
        for j in range(4):
            s.B(
                [sign * (w / 2 + 0.106), 0, (j + 0.5) * h / 4],
                0.212,
                d,
                h / 4,
                "ashlar",
                0.009,
            )
    s.B([0, 0, h + 0.1035], w + 0.634, 0.458, 0.207, "cedar", 0.007)
    return s


if __name__ == "__main__":
    folder = Path("pictures")
    folder.mkdir()
    for i, name in enumerate(("day", "evening", "night", "close", "1", "2", "3")):
        s = frame(TRY[i - 4] if i >= 4 else {})
        aim = V([0.571, 0, 1.883]) if i == 3 else V([0, 0, 1.03])
        pos = aim + V([1.74, -3.48, 1.381]) * (0.294 if i == 3 else 1)
        im, t = draw(
            pack(s),
            (pos, aim, 64, 0.00158),
            {1: "evening", 2: "moon"}.get(i, "morning" if i == 3 else "noon"),
            1920,
            2,
            3,
        )
        out = folder / ("doorway_" + name + ".jpg")
        im.save(out, quality=86, optimize=True)
        print(name, out.stat().st_size, flush=True)
        assert out.stat().st_size < 1000000
