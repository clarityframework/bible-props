"""Visual checks for the assembled table dimensions in the site renderer."""

from pathlib import Path
from lowtable import KNOBS, TRY
from wares import Place, tower
from mesh import V
from view import draw, pack


def test_shape(options):
    s = Place("sample", 16)
    c = {**KNOBS, **options}
    w = c["width"] - 0.003
    d = c["depth"]
    h = c["height"]
    s.B([0, 0, h - 0.021], w, d, 0.042, "acacia", 0.004)
    for i in [-1, 1]:
        for j in [-1, 1]:
            s.B(
                [i * (w / 2 - 0.073), j * (d / 2 - 0.071), (h - 0.042) / 2],
                0.076,
                0.076,
                h - 0.042,
                "cedar",
                0.004,
            )
    s.B([0, 0, -0.05], 8, 8, 0.1, "worn", 0.008)
    tower(s, [-0.889, -0.691, 0], 0.612)
    return s


if __name__ == "__main__":
    folder = Path("pictures")
    folder.mkdir()
    for i, tag in enumerate(["day", "evening", "night", "close", "1", "2", "3"]):
        s = test_shape(TRY[i - 4] if i >= 4 else {})
        h = V([0.35, -0.332, 0.265]) if i == 3 else V([0, 0, 0.153])
        eye = h + V([0.89, -1.437, 0.776]) * (0.31 if i == 3 else 1.0)
        phase = {1: "start", 2: "late"}.get(i, "day")
        im, sec = draw(pack(s), (eye, h, 46, 0.002), phase, 1920, 2, 3, s.lights)
        name = folder / ("lowtable_" + tag + ".jpg")
        im.save(name, quality=92, optimize=True)
        print(tag, name.stat().st_size, round(sec, 3), flush=True)
        assert name.stat().st_size < 1000000
