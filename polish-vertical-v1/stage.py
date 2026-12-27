"""One scene per process. World space metres, Z up."""

import ctypes as ct
import json, time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from src.geometry import decode, gl, metric, unit, track
from src.camera import camera, project

keys = ["tomb", "storm", "candle"]
root = Path(__file__).resolve().parent


def ptr(x):
    return ct.c_void_p(x.ctypes.data)


def photo(c, w):
    size = (w, round(w * 16 / 9))
    eye = np.array(c["eye"])
    v = c["look"] - eye
    dist = np.linalg.norm(v)
    yaw = np.degrees(np.arctan2(-v[0], v[1]))
    pitch = np.degrees(np.arcsin(-v[2] / dist))
    return camera(
        np.array(c["look"]),
        yaw,
        pitch,
        dist,
        dist * size[1] * 36 / (size[0] * c["lens"]),
        (0.5, 0.5),
        size,
    ), size


class Stage:
    active = None

    def require_current(self):
        if Stage.active is not self:
            raise RuntimeError(
                "Create a new stage after a change of scene. One active scene per process."
            )

    def __init__(self, name):
        t = time.monotonic()
        self.key = name
        self.data = json.loads((root / "placements" / f"{name}.json").read_text())
        self.cam = self.data["camera"]
        self.mesh = list(decode(root / "models" / f"{name}.glb", local=True))
        self.anim = track(self.data["motion"], False)
        self.runner = None
        self.lib = lib = ct.CDLL(str(root / "src/light.so"))
        lib.begin(keys.index(name))
        Stage.active = self
        for i, (n, m, v, f) in enumerate(self.mesh):
            if n.startswith(("Wheel.", "Flame.")):
                self.runner = (i, v.copy())
            kind = (
                1
                if m == "waves"
                else 2
                if m in ["gravel", "cut", "ledge"]
                else 3
                if n.startswith("robe.") or m == "flax"
                else 4
                if m == "plank"
                else 5
                if m == "emitter"
                else 6
                if m in ["oxide", "edge", "bronze"]
                else 0
            )
            if n.startswith("vessel."):
                kind = 7
            if n.startswith(("room.wax.", "room.drip.")):
                kind = 8
            if m == "skin":
                kind = 9
            if n.startswith("room.text."):
                kind = 10
            if n.startswith(("room.edge.", "room.leaves.")):
                kind = 11
            assert v.flags.c_contiguous and f.flags.c_contiguous
            lib.add(kind, len(v), ptr(v), len(f), ptr(f))
        lib.ready()
        self.set(119)
        self.seconds = time.monotonic() - t

    def set(self, i):
        self.require_current()
        if not isinstance(i, int) or not 0 <= i < 120:
            raise ValueError("frame 0..119")
        self.i = i
        if self.runner is None:
            return
        j, rest = self.runner
        v = self.mesh[j][2]
        a = self.anim
        R = Rotation.from_quat(a["rotation"][i]).as_matrix().T
        scale = np.array(a["scale"][i] if "scale" in a else [1, 1, 1])
        v[:, :3] = metric((gl(rest[:, :3]) * scale) @ R + a["translation"][i])
        v[:, 3:6] = metric(unit((gl(rest[:, 3:6]) / scale) @ R))
        self.lib.pose(j)

    def params(self, w):
        self.require_current()
        if not isinstance(w, int) or not 1 <= w <= 8192:
            raise ValueError("width 1..8192")
        c = self.cam
        cam, size = photo(c, w)
        light = self.data["light"]
        q = light["sun"] if "sun" in light else light["lamps"][0]
        return np.array(
            [
                cam[0],
                cam[0] + cam[3],
                q,
                [
                    cam[4, 0] / w * 36,
                    self.i / 24,
                    self.anim["translation"][self.i][2] if self.runner else 0,
                ],
            ],
            "f",
        ), size

    def ids(self, w):
        a, (w, h) = self.params(w)
        z = np.zeros((h, w), "i")
        self.lib.coverage(w, h, ptr(a), ptr(z))
        return z

    def frame(self, i=119, w=1080, samples=4, rev=3):
        if not isinstance(samples, int) or samples < 1:
            raise ValueError("positive integer sample count required")
        self.set(i)
        a, (w, h) = self.params(w)
        img = np.empty((h, w, 3), "u1")
        self.lib.paint(w, h, samples, ptr(a), rev, ptr(img))
        return img


def make(name="tomb"):
    return Stage(name)
