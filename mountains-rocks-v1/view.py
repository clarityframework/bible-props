"""Small CPU renderer consuming only the re-opened GLBs, with ray-traced ambient and sun visibility."""

import ctypes as C
from pathlib import Path

import numpy as np
from PIL import Image

from build import native, read
from land import KINDS, V, Z, unit

LIGHT = {
    "morning": (
        [-0.78, -0.33, 0.26],
        [2.58, 1.65, 0.91],
        [0.345, 0.436, 0.627],
        [0.075, 0.267, 0.625],
        [1.323, 1.159, 0.904],
        0.86,
    ),
    "day": (
        [0.63, -0.456, 1.16],
        [2.16, 1.975, 1.74],
        [0.354, 0.453, 0.615],
        [0.072, 0.252, 0.582],
        [0.946, 1.15, 1.59],
        0.91,
    ),
    "dusk": (
        [0.83, -0.15, 0.204],
        [2.352, 1.03, 0.416],
        [0.275, 0.372, 0.573],
        [0.102, 0.19, 0.39],
        [1.241, 0.787, 0.529],
        0.77,
    ),
    "night": (
        [-0.67, 0.142, 0.41],
        [0.395, 0.535, 0.839],
        [0.088, 0.132, 0.233],
        [0.018, 0.04, 0.102],
        [0.214, 0.291, 0.445],
        0.409,
    ),
}
NORMAL = ("outcrop", "seat", "trail", "talus", "cliff", "range")


def stage(kind, root="assets", selection=NORMAL):
    for name in selection:
        yield from read(Path(root) / kind / (name + ".glb"))


def mips(a):
    im = Image.fromarray(a)
    for i in range(6):
        yield np.ascontiguousarray(im)
        im = im.resize((im.width // 2, im.height // 2), Image.Resampling.BOX)


class Texture(C.Structure):
    _fields_ = [("data", C.c_void_p), ("w", C.c_int), ("h", C.c_int)]


def texels(v, f, size):
    a, b, c = v[f].transpose(1, 0, 2)
    x = b - a
    y = c - a
    w = np.linalg.norm(np.cross(x[:, :3], y[:, :3]), axis=-1)
    s = np.abs(x[:, 9] * y[:, 10] - y[:, 9] * x[:, 10]) * np.prod(size)
    return np.sqrt(s / np.maximum(1.0e-18, w)).astype("f")


def views(kind):
    k = KINDS.index(kind)
    return {
        "near": ([2.236, -4.37, 1.121], [0.008, 0, 0.882], [38, 39, 38, 36][k]),
        "middle": ([-5.2, -13.42, 2.11], [0.22, 8.45, 5.344], 24),
        "far": (
            [-236, -579, [453, 435, 737, 856][k]],
            [88, 1581, [317, 348, 538, 809][k]],
            [34, 38, 28, 28][k],
        ),
        "hand": (
            [0.231, -0.291, 0.168],
            [0.0, 0.0, [0.044, 0.071, 0.055, 0.065][k]],
            39,
        ),
    }


class World:
    def __init__(self, parts):
        v = []
        f = []
        p = []
        self.textures = []
        base = 0
        for i, (name, u, t, a, b, meta) in enumerate(parts):
            u[:, 11] = i
            v.append(u)
            f.append(t + base)
            base += len(u)
            p.append(texels(u, t, a.shape[:2]))
            for item in [a, b]:
                self.textures.extend(mips(item))
        self.t = (Texture * len(self.textures))(
            *(Texture(a.ctypes.data, a.shape[1], a.shape[0]) for a in self.textures)
        )
        self.v = np.vstack(v)
        self.f = np.vstack(f)
        self.p = np.concatenate(p)
        if (
            self.v.shape[1] != 12
            or not np.isfinite(self.v).all()
            or self.f.min() < 0
            or self.f.max() >= len(self.v)
        ):
            raise ValueError("mesh")

    def draw(self, view, hour="morning", width=960, rays=6, aa=1):
        if width % 16 or rays < 1 or not 1 <= aa <= 4:
            raise ValueError("Render settings")
        h = width * 9 // 16
        eye, look, lens = view
        fw = unit(V(look) - eye)
        u = unit(np.cross(fw, Z))
        r = 36 / lens / width
        cam = V([eye, fw, u * r, np.cross(u, fw) * r], "f")
        sun, key, sky, top, horizon, gain = LIGHT[hour]
        cfg = V([*unit(sun), *key, *sky, *top, *horizon, gain], "f")
        out = np.zeros((h, width, 3), "u1")
        dll = native()
        p, i = C.c_void_p, C.c_int
        dll.render.argtypes = [p, i, p, i, p, p, p, p, i, i, i, i, p]
        dll.render.restype = i
        status = dll.render(
            self.v.ctypes.data,
            len(self.v),
            self.f.ctypes.data,
            len(self.f),
            cam.ctypes.data,
            cfg.ctypes.data,
            self.t,
            self.p.ctypes.data,
            width,
            h,
            rays,
            aa,
            out.ctypes.data,
        )
        if status:
            raise RuntimeError(status)
        return Image.fromarray(out)


def gallery(kind, path, width=1920, rays=12, aa=1):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    for key, hour in zip(
        ("near", "middle", "far", "hand"),
        ["morning", "day", "dusk", "day"],
        strict=True,
    ):
        if key == "near":
            world = World(stage(kind))
        if key in ("far", "hand"):
            world = World(stage(kind, selection=["range" if key == "far" else "hand"]))
        out = world.draw(views(kind)[key], hour, width, rays, aa)
        out.save(path / f"{kind}-{key}.jpg", quality=94)
        print(kind, key, flush=True)


if __name__ == "__main__":
    import sys

    for kind in KINDS:
        gallery(kind, *sys.argv[1:2], *map(int, sys.argv[2:]))
