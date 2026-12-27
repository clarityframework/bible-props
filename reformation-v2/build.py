"""Generate models in scenes/."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from street import *
from press import press
from support import plain


def make():
    (ROOT / "scenes").mkdir(exist_ok=True)
    from parcel import parcel

    plain()
    parcel().save("parcel")
    for key in ITEMS:
        object_model(key).save(key)
    m = Model(53)
    press(m)
    m.save("press")
    for key in ROOMS:
        setup(key).save(key)
    for key, fn in zip(EXT, [portal, square, wharf]):
        m = Model(349)
        fn(m)
        m.save(key)


if __name__ == "__main__":
    make()
