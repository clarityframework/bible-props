"""Load the supplied mesh in metres. The renderer holds one active scene per process."""

import ctypes as ct
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from render import Stage, ptr, ROOT
from views import HOURS, SHOTS, CAP
from build import SITES, ITEMS
import json


class Scene(Stage):
    def __init__(self, k, angle=None):
        self.name = k
        super().__init__(k, angle)
        self.lib.floorHeight.restype = ct.c_float
        self.lib.distanceTo.restype = ct.c_float
        self.groups = []
        for n, mats in self.nodes.items():
            for v, f in mats.values():
                self.groups.extend([n] * len(f))

    def ground(self, x, y):
        h = -4.31 if self.name == "camp" and x * x + y * y < 0.284 else 0.191
        a = np.float32([x, y, h])
        z = self.lib.floorHeight(ptr(a))
        if z < -990:
            raise ValueError((self.name, x, y, "no walking surface"))
        return z

    def ray(self, eye, d):
        a = np.float32(eye)
        b = np.float32(d)
        i = ct.c_int()
        t = self.lib.distanceTo(ptr(a), ptr(b), ct.byref(i))
        return (t, self.groups[i.value]) if t > 0 else (float("inf"), "Sky")

    def size(self):
        return np.ptp(self.v[:, :3], axis=0).astype(float).round(6).tolist()

    def points(self, n):
        return np.vstack([v[:, :3] for v, f in self.nodes[n].values()])


def make(name="camp", angle=None):
    return Scene(name, angle)


active = None


def ground(x, y):
    if active is None:
        raise RuntimeError("Call load(name) first")
    return active.ground(x, y)


def load(name="camp", angle=None):
    global active
    active = make(name, angle)
    return active
