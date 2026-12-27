from readback import load
from surfaces import root, ptr, encode
from wall import unit
from math import atan, degrees
import numpy as np, ctypes as C

lib = C.CDLL(str(root / "work/light.so"))
store = []
sun = [0.92, -0.32, 0.42]


def init(path):
    lib.start()
    store.clear()
    ims, parts = load(path)
    for i, img in enumerate(ims):
        store.append(img)
        lib.texture(i, img.shape[1], img.shape[0], ptr(img))
    for v, f in parts:
        store.extend((v, f))
        lib.geometry(len(v), len(f), 0, ptr(v), ptr(f))
    lib.commit()


def snap(eye, look, lens, dest, width=1152, aa=2, ao=10):
    cam = np.asarray([*eye, *look, degrees(2 * atan(18 / lens))], "f")
    h = width * 2 // 3
    lib.prepare(width, h, ao, aa, 0, ptr(cam))
    data = np.asarray(
        [
            *unit(np.array(sun)),
            2.48,
            1.97,
            1.44,
            0.378,
            0.433,
            0.516,
            0.069,
            0.185,
            0.38,
            0.537,
            0.634,
            0.713,
            0.65,
            0.014,
            1,
            0,
            8,
            0.013,
        ],
        "f",
    )
    out = np.empty((h, width, 3), "B")
    lib.render(ptr(data), 4, ptr(out))
    dest.write_bytes(encode(out, 95))


if __name__ == "__main__":
    init(root / "models/draft.glb")
    snap([0.79, -0.49, 0.942], [0.77, 0, 0.92], 32, root / "work/macro.jpg")
    snap([-1.7, -5.41, 1.65], [1.97, 0, 1.32], 40, root / "work/base.jpg")
