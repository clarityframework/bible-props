import numpy as np, ctypes as C
from pathlib import Path
from PIL import Image
import subprocess, io
from bond import stone, layout

root = Path(__file__).resolve().parent


def ptr(a):
    return C.c_void_p(a.ctypes.data)


def bake(c, W=4096):
    lib = root / "work/stone.so"
    if not lib.exists() or lib.stat().st_mtime < (root / "stone.cpp").stat().st_mtime:
        lib.parent.mkdir(exist_ok=True)
        subprocess.run(
            [
                "c++",
                "-O3",
                "-std=c++17",
                "-fPIC",
                "-shared",
                "-fopenmp",
                str(root / "stone.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
    dll = C.CDLL(str(lib))
    H = round(W * c.h / (c.w + 2 * c.thick))
    cells = layout(c)
    cfg = np.array(
        [
            c.w,
            c.h,
            c.thick,
            c.age,
            *stone[c.kind][4],
            *stone[c.kind][5],
            0,
            0,
            0,
            c.l,
            c.u,
            c.sill,
            c.spring,
            0,
        ],
        dtype="f",
    )
    cfg.view("i")[[10, 11, 12, 17]] = [
        c.index,
        ["bare", "lime", "earth"].index(c.finish),
        c.seed % 2147483647,
        int(c.arch),
    ]
    rec = np.zeros((len(cells) + 1, 10), dtype="f")
    rec[0, 4:7] = [0.02, 1, 0.5]
    rng = np.random.default_rng(c.seed + 57)
    rand = rng.uniform
    ps = []
    for j, (g, role) in enumerate(cells, 1):
        path = list(g.exterior.coords)
        rec[j, :4].view("i")[:] = [
            len(ps),
            len(path) - 1,
            role == "pin",
            2 if role == "lintel" else int(role in ("key", "wedge", "jamb", "quoin", "sill")),
        ]
        ps.extend(path)
        half = [0.048, 0.036, 0.019, 0.02, 0.011, 0.028][c.index]
        change = [0.29, 0.184, 0.105, 0.159, 0.26, 0.248][c.index]
        rec[j, 4:] = [
            min(half * rand(0.55, 1.34), g.area**0.5 * 0.21),
            rand(1 - change, 1 + change),
            rand(0.55, 1.26),
            rand(-10, 11),
            rand(-11, 9),
            rand(-1, 1),
        ]
    xy = np.asarray(ps, "f")
    color, normal = [np.empty((H, W, 3), "B") for j in range(2)]
    height = np.empty((H, W), "f")
    labels = np.empty((H, W), "i")
    cover = np.empty((H, W), "B")
    collisions = dll.bake(
        ptr(cfg),
        ptr(rec),
        len(cells),
        ptr(xy),
        W,
        H,
        ptr(color),
        ptr(normal),
        ptr(height),
        ptr(labels),
        ptr(cover),
    )
    if collisions:
        raise ValueError(("overlap", collisions))
    return color, normal, height, labels, cover, cells


def encode(a, quality):
    s = io.BytesIO()
    Image.fromarray(a).save(s, format="JPEG", subsampling=0, quality=quality)
    return s.getvalue()


if __name__ == "__main__":
    from bond import *

    for i in range(6):
        c = Wall(kinds[i], door=1, arch=(i in (1, 4, 5)), finish="lime" if i == 3 else "bare")
        im, n, h, *_ = bake(c, 1700)
        (root / "work" / f"map{i}.jpg").write_bytes(encode(im, 95))
