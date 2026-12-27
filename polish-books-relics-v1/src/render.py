"""CPU preview from the portable mesh with local oil lights."""

import argparse
import ctypes as ct
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image

from mesh import ROOT, V, unit
from readback import decode
import views
from views import ANGLES


def ptr(a):
    return ct.c_void_p(a.ctypes.data)


class Stage:
    def __init__(self, loc, angle=None, root=ROOT):
        self.meta = json.loads((root / "layouts" / (loc + ".json")).read_text())
        self.now = angle if angle is not None else 0.0
        self.shots = views.SHOTS
        lights = self.meta["lamps"]

        self.lib = ct.CDLL(str(ROOT / "src/light.so"))
        self.nodes, self.mats, self.textures = decode(
            root / "models" / (loc + ".glb"), angle
        )
        self.lib.reset()
        for a in self.textures:
            self.lib.texture(a.shape[1], len(a), ptr(a))
        self.materials = np.array(list(self.mats.values()), dtype="i,i,i,f,f")
        self.lights = np.float32([[*l["xyz"], l["power"]] for l in lights])
        self.nominal = self.lights.copy()
        v, f = [], []
        offset = 0
        for part, m in self.nodes.items():
            for mat, (verts, faces) in m.items():
                v.append(verts)
                f.append(
                    np.c_[
                        faces + offset,
                        np.full(len(faces), list(self.mats).index(mat), "i"),
                    ]
                )
                offset += len(verts)
        self.v, self.f = (
            np.ascontiguousarray(np.vstack(v), "f"),
            np.ascontiguousarray(np.vstack(f), "i"),
        )
        self.lib.setup(
            len(self.v),
            ptr(self.v),
            len(self.f),
            ptr(self.f),
            ptr(self.materials),
            len(self.lights),
            ptr(self.lights),
        )

    def linear(self, job, width, samples, ao, mode=0):
        place, eye, target, lens, hour = self.shots[job]
        d = unit(V(target) - eye)
        right = unit(np.cross(d, [0, 0, 1]))
        up = np.cross(right, d)
        l = views.lights(hour, self.meta["version"], self.now, job)
        if len(self.lights):
            self.lights[:, :3] = views.lamp(job, self.meta["version"], self.now)
        params = np.float32(
            np.concatenate([eye, d * (lens / 36), right, up, *l[:4], l[4:]])
        )
        pixels = np.empty((round(width * 9 / 16), width, 3), "f")
        self.lib.render(width, len(pixels), ptr(params), samples, ao, ptr(pixels), mode)
        assert np.isfinite(pixels).all()
        return pixels


def grade(rgb):
    # Film-like shoulder, preserving texture in parchment.
    x = np.maximum(rgb, 0)
    c = x * (2.51 * x + 0.036) / (x * (2.43 * x + 0.59) + 0.14)
    c = np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return Image.fromarray(np.uint8(np.clip(c * 255 + 0.5, 0, 255)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=4)
    parser.add_argument("--ao", type=int, default=6)
    parser.add_argument("--out", type=Path, default=ROOT / "out")
    parser.add_argument("jobs", nargs="*")
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    stage = None
    last = None
    for job in a.jobs or views.SHOTS:
        loc = views.SHOTS[job][0]
        if last != (loc, ANGLES.get(job)):
            stage = Stage(loc, ANGLES.get(job, 0.0), a.root)
            last = (loc, ANGLES.get(job))
        t = time.perf_counter()
        im = grade(stage.linear(job, a.width, a.samples, a.ao))
        im.save(a.out / (job + ".jpg"), quality=92, subsampling=0)
        y = np.asarray(im.convert("L"))
        print(
            job,
            round(time.perf_counter() - t, 2),
            "s p10/50/90",
            np.percentile(y, [10, 50, 90]),
            "under16",
            round(np.mean(y < 16), 4),
            flush=True,
        )
