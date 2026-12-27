"""High resolution inspection images. The six details are inspections only."""

from pathlib import Path
from time import perf_counter

from PIL import Image

import curtain
import noon
import split
import tremor
from gateway import KNOBS, TRY
from scene import expose, render


def save(path, array):
    image = Image.fromarray(array)
    path.parent.mkdir(exist_ok=True)
    for quality in range(94, 71, -3):
        image.save(path, quality=quality, subsampling=0)
        if path.stat().st_size < 1_000_000:
            break
    assert path.stat().st_size < 1_000_000
    print(path, path.stat().st_size, flush=True)


def detail(i):
    if i == 1:
        g, l = curtain.geometry(5.82, fine=True)
        args = (g, curtain.DETAIL, 6, l, [])
    if i == 2:
        g, l = curtain.geometry(2.274, fine=True)
        args = (g, ([-0.11, -4.42, 7.721], [0.0, 0, 7.23], 45.0), 6, l, [])
    if i == 3:
        return expose(noon.layers(1920, 2, 6, 87, True), noon.light(120))
    if i == 4:
        g, _, h, l, c = split.geometry(2.575)
        args = (g, split.CLOSE, h, l, c)
    if i in (5, 6):
        g, _, h, l, c = tremor.geometry(0.742 if i == 5 else 1.24)
        args = (g, tremor.LAMP if i == 5 else tremor.WATER, h, l, c)
    return render(*args, width=1920, aa=2, ns=6)


def stills():
    for i in range(1, 7):
        a = detail(i)
        save(Path("out") / f"detail{i}.jpg", a)
        # Exactly 2x without interpolation.
        im = Image.open(f"out/detail{i}.jpg")
        im.crop((668, 384, 1252, 696)).resize(
            (1168, 624), Image.Resampling.NEAREST
        ).save(f"out/zoom{i}.png")


def bench():
    for name, h, opts in [
        ("day", 1, {}),
        ("evening", 2, {}),
        ("night", 3, {}),
        ("close", 0, {}),
    ] + [(f"try{i + 1}", 1, d) for i, d in enumerate(TRY)]:
        dims = KNOBS | opts
        g, lights = curtain.porch(**dims)
        shot = ([4.41, -36, 6.1], [0, 0, dims["clear"] * 0.5], 29.0)
        if name == "close":
            shot = ([3.04, -4.56, 17.39], [5.17, -0.4, 18.36], 37.0)
        save(
            Path("pictures") / f"gateway_{name}.jpg",
            render(g, shot, h, lights, width=1920, aa=2, ns=4),
        )


if __name__ == "__main__":
    t = perf_counter()
    stills()
    bench()
    print(perf_counter() - t)
