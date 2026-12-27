"""Travel vignettes. One active Embree scene per process."""

import ctypes as ct
import json
import sys
import time
from pathlib import Path
import numpy as np
from PIL import Image
from src.geometry import decode

keys = ["sea", "ascent", "exile"]
root = Path(__file__).resolve().parent


def ptr(x):
    return ct.c_void_p(x.ctypes.data)


class Stage:
    def __init__(self, key):
        before = time.monotonic()
        self.key = key
        self.data = json.loads((root / "placements" / f"{key}.json").read_text())
        self.cam = self.data["camera"]
        self.mesh = list(decode(root / "models" / f"{key}.glb"))
        lib = self.lib = ct.CDLL(str(root / "src/light.so"))
        lib.begin(keys.index(key))
        for name, m, v, f in self.mesh:
            k = (
                1
                if m == "waves"
                else 2
                if m == "Land"
                else 3
                if name.startswith("robe")
                else 4
                if name.startswith(("wharf", "talus", "gravel"))
                else 0
            )
            assert (
                v.dtype == np.float32
                and v.flags.c_contiguous
                and f.dtype == np.int32
                and f.flags.c_contiguous
            )
            lib.add(k, len(v), ptr(v), len(f), ptr(f))
        lib.ready()
        self.seconds = time.monotonic() - before

    def frame(self, frame=119, samples=16):
        from src.chart import compose

        if not 0 <= frame < 120:
            raise ValueError("frame outside 0..119")
        if self.key == "exile":
            frame = 119
        return compose(self.key, self.draw(3, samples, frame), 3, frame)

    def draw(self, version=3, samples=16, frame=119):
        from src.sun import direction

        c = self.cam
        cam = np.array(
            [
                c["eye"],
                c["look"],
                direction(self.data["light"]["sun"], frame)
                if self.key != "exile"
                else self.data["light"]["sun"],
                [c["lens"], 0, 0],
            ],
            "f",
        )
        a = np.empty((280, 1280, 3), "u1")
        self.lib.paint(1280, 280, samples, ptr(cam), version, ptr(a))
        return a


def make(name="sea"):
    return Stage(name)


if __name__ == "__main__":
    for key in sys.argv[3:] or keys:
        s = make(key)
        print(key, s.seconds, flush=True)
        Image.fromarray(s.draw(int(sys.argv[1]), int(sys.argv[2]))).save("work/" + key + ".png")
