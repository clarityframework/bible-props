"""Rebuild handbook views of the hand stone and three exposed variants."""

from pathlib import Path

import numpy as np

from build import GLB, read
from fieldstone import KNOBS, RATIOS, TRY
from land import Part, broken
from view import World, views


def show(**params):
    cfg = {**KNOBS, **params}
    stem = cfg["kind"]
    side = cfg["width"]
    seed = cfg["seed"]
    geo = Part(
        "hand",
        broken(stem, seed, 32, side * np.array(RATIOS[stem]), [0, 0, 0], 256),
        0,
        (768, 512),
    )
    asset = GLB(stem, seed)
    asset.insert(geo)
    temp = Path("out") / "demo.glb"
    asset.save(temp)
    world = World(read(temp))
    eye, look, lens = views(stem)["hand"]
    keys = (
        {"day": "day", "evening": "dusk", "night": "night", "close": "morning"}
        if not params
        else {stem: "day"}
    )
    for key, hour in keys.items():
        s = side / 0.152
        camera = (np.array(eye) * s, np.array(look) * s, 73 if key == "close" else lens)
        path = Path("pictures") / f"fieldstone_{key}.jpg"
        path.parent.mkdir(exist_ok=True)
        im = world.draw(camera, hour, 1920, 9)
        for quality in range(93, 73, -3):
            im.save(path, quality=quality)
            if path.stat().st_size < 1000000:
                break
        assert path.stat().st_size < 1000000


if __name__ == "__main__":
    for params in [{}, *TRY]:
        show(**params)
