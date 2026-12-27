"""Produce inspection frames from the glTF files."""

from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

from land import KINDS
from parts import load
from view import LIGHT, World, views


def glide(k):
    near = k == "chalk"
    key = "near" if near else "far"
    camera, look, lens = views(k)[key]
    world = World(load(k) if near else load(k, "range"))
    path = Path("out") / k
    path.mkdir(exist_ok=True, parents=True)
    changes = []
    last = None
    start = perf_counter()
    for frame in range(72):
        eye = np.array(camera, float)
        eye[0] += (frame / 71 - 0.5) * (0.32 if near else 96.0)

        def take(eye=eye):
            return world.draw(
                (eye, look, lens), "morning" if near else "day", 768, 4, 2
            )

        im = take()
        if frame in (0, 71):
            assert np.array_equal(im, take())
        im.save(path / f"{frame:03d}.png", compress_level=2)
        cur = np.array(im.convert("L"), float)
        if last is not None:
            changes.append(np.abs(cur - last).mean())
        last = cur
        if frame % 12 == 0:
            print(k, frame, perf_counter() - start, flush=True)
    print(
        k,
        min(changes),
        max(changes),
        np.max(np.abs(np.diff(changes))),
        perf_counter() - start,
        flush=True,
    )


def stills():
    p = Path("out")
    p.mkdir(exist_ok=True)
    for k in KINDS:
        sc = World(load(k))
        for key, h in [
            ("near", "morning"),
            ("middle", "day"),
            (
                "far",
                {
                    "chalk": "morning",
                    "basalt": "day",
                    "granite": "dusk",
                    "alpine": "day",
                }[k],
            ),
            ("hand", "day"),
        ]:
            if key in ("far", "hand"):
                sc = World(load(k, "range" if key == "far" else "hand"))
            im = sc.draw(views(k)[key], h, 1920, 10)
            im.save(p / f"{k}-{key}.jpg", quality=92)
            if key == "near":
                im.crop((768, 404, 1152, 676)).resize(
                    (768, 544), Image.Resampling.NEAREST
                ).save(p / f"{k}-zoom.png")
            if key == "far":
                for hour in LIGHT:
                    sc.draw(views(k)[key], hour, 960, 4).save(
                        p / f"{k}-{hour}.jpg", quality=89
                    )
            print(k, key, flush=True)


if __name__ == "__main__":
    import sys

    for k in sys.argv[1:] or ["gallery", "chalk", "alpine"]:
        if k == "gallery":
            stills()
        else:
            glide(k)
