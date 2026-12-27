"""Generate the scene and record its placement table from one set of measurements."""

import argparse
from pathlib import Path
from valley import *
from interior import room
import views
import time

SITES = dict(
    court=court,
    street=street,
    noon=crest,
    veil=room,
    carry=carry,
    dusk=lambda v: crest(v, True),
)


def build(k, v=3, root=ROOT):
    init(342 if k in ("noon", "dusk") else 27)
    start = time.perf_counter()
    SITES[k](v)
    folder = root / "models"
    folder.mkdir(exist_ok=True, parents=True)
    meta = root / "layouts"
    meta.mkdir(exist_ok=True)
    save(folder / (k + ".glb"), LAMPS)
    size = (folder / (k + ".glb")).stat().st_size
    assert size <= 30_000_000, (k, size)
    _, eye, look, lens, _ = views.setup(v)[k]
    keys = "sun key sky_fill horizon oil ember glow exposure haze cloud glare seconds edition".split()
    data = dict(
        name=k,
        metres_per_unit=1,
        up="Z",
        version=v,
        placement=PLACED,
        people=PEOPLE,
        camera=dict(eye=eye, look=look, lens=lens, sensor_width=36),
        lamps=LAMPS,
        lighting=[
            dict(zip(keys, views.lights(k, v, j / 24)))
            for j in (range(121) if pivots else [84])
        ],
    )
    (meta / (k + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    print(k, "build seconds", round(time.perf_counter() - start, 3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--version", default=3, type=int, choices=(1, 2, 3))
    p.add_argument("--root", default=ROOT, type=Path)
    p.add_argument("names", nargs="*")
    a = p.parse_args()
    for k in a.names or SITES:
        build(k, a.version, a.root)
