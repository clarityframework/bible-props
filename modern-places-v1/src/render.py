"""CPU preview from the portable mesh with local lights and one test figure."""

import argparse
import ctypes as ct
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image

from mesh import ROOT, V, unit
from readback import read_file
from views import HOURS, SHOTS, FIGURES


def ptr(a):
    return ct.c_void_p(a.ctypes.data)


class Stage:
    def __init__(self, loc, actor=None):
        lights = json.loads((ROOT / "models" / (loc + ".json")).read_text())["lamps"]

        self.lib = ct.CDLL(str(ROOT / "src/light.so"))
        self.nodes, self.mats, self.textures = {}, {}, []
        index = {}

        def load(path):
            read_file(path, self.nodes, self.mats, self.textures, index)

        load(ROOT / "models" / (loc + ".glb"))
        if actor is not None:
            from mesh import spin

            x, y, yaw = actor[:3]
            load(ROOT / "models" / "scale.glb")
            for key, (v, f) in self.nodes["Scale"].items():
                for j in (0, 3, 6):
                    v[:, j : j + 3] = v[:, j : j + 3] @ spin(yaw).T
                v[:, :3] += [x, y, 0]
        self.lib.reset()
        for a in self.textures:
            self.lib.texture(len(a), ptr(a))
        self.materials = np.array(list(self.mats.values()), dtype="i,i,i,f,f")
        self.lights = np.float32(lights)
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

    def render(self, job, width, samples, ao):
        place, eye, target, lens, hour = SHOTS[job]
        d = unit(V(target) - eye)
        right = unit(np.cross(d, [0, 0, 1]))
        up = np.cross(right, d)
        l = HOURS[hour]
        if place == "sedan" and hour == "night":
            l = (*l[:2], [0.064, 0.083, 0.131], *l[3:])
        if len(self.lights):
            self.lights[:, 3] = self.nominal[:, 3] * np.array(
                [
                    0 if x[4] == np.float32(0.477) and hour != "night" else 1
                    for x in self.lights
                ]
            )
        params = np.float32(
            np.concatenate(
                [
                    eye,
                    d * (lens / 36),
                    right,
                    up,
                    *l[:4],
                    l[4:],
                    [FIGURES.get(job, [0])[-1] or 0.00015],
                ]
            )
        )
        pixels = np.empty((round(width * 9 / 16), width, 3), "f")
        self.ids = np.zeros(pixels.shape[:2], "u1")
        self.lib.render(
            width, len(pixels), ptr(params), samples, ao, ptr(pixels), ptr(self.ids)
        )
        assert np.isfinite(pixels).all()
        return grade(pixels)


def grade(rgb):
    # Film-like shoulder, preserving texture in firelit stone.
    x = np.maximum(rgb, 0)
    c = x * (2.51 * x + 0.036) / (x * (2.43 * x + 0.59) + 0.14)
    c = np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return Image.fromarray(np.uint8(np.clip(c * 255 + 0.5, 0, 255)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--samples", type=int, default=4)
    parser.add_argument("--ao", type=int, default=5)
    parser.add_argument("--out", type=Path, default=ROOT / "out")
    parser.add_argument("jobs", nargs="*")
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    stage = None
    last = None
    for job in a.jobs or SHOTS:
        loc = SHOTS[job][0]
        if last != (loc, FIGURES.get(job)):
            stage = Stage(loc, FIGURES.get(job))
            last = (loc, FIGURES.get(job))
        t = time.perf_counter()
        im = stage.render(job, a.width, a.samples, a.ao)
        im.save(a.out / (job + ".jpg"), quality=94, subsampling=0)
        y = np.asarray(im.convert("L"))
        if job in FIGURES:
            Image.fromarray(stage.ids).save(a.out / (job + ".png"))
            print(
                [
                    (s, int(np.sum(stage.ids == s)), np.mean(y[stage.ids == s]))
                    for s in [11, 12]
                ]
            )
        print(
            job,
            round(time.perf_counter() - t, 2),
            "s p10/50/90",
            np.percentile(y, [10, 50, 90]),
            "under16",
            round(np.mean(y < 16), 4),
            flush=True,
        )
