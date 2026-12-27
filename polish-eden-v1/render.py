"""Read the actual GLBs at the shared origin. Bake transport, then vary the daylight in world space."""

import argparse
import ctypes as C
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

import track
from geometry import DATA, RIVER, ROOT, read

titles = {
    "fork": "四筋に分かれる夜明けの川",
    "twins": "木の実と水辺の二本の木",
    "path": "木漏れ日の小道",
}
camera = {
    "fork": ([2.51, -27.64, 24.435], [0, -6.67, 0.212], 32, [-0.522, 0.86, 0.313]),
    "twins": ([-1.236, -7.69, 1.652], [0.35, 3.67, 2.492], 28, [0.243, 1, 0.271]),
    "path": ([-0.37, 1.013, 1.241], [0.405, 10.589, 1.12], 31, [-0.48, 0.94, 0.515]),
}


def unit(x):
    return (np.array(x) / np.linalg.norm(x)).tolist()


def daylight(name, i):
    s = track.params("dawn", i * 59 / 119)
    key = s[3:6]
    if name == "fork":
        key = key * [2.23, 2.03, 1.74]
        front = s[18] * 2.04 - 18.81
        width = 5.61
    elif name == "path":
        key = key * [2.37, 2.63, 2.59]
        front = s[18] * 1.41 + 0.883
        width = 2.64
    else:
        key = np.array([3.41, 2.19, 1.193])
        front = 0
        width = 1
    return list(map(float, [*key, front, width, i / 24]))


def write(name, revision):
    eye, look, lens, sun = camera[name]
    parts = []
    for file in RIVER if name != "path" else ["laneW", "laneE", "coppice"]:
        parts.append(
            {"model": file + ".glb", "at": [0, 0, 0], "yaw_deg": 0, "scale": 1}
        )
    data = {
        "id": name,
        "revision": revision,
        "metres": 1,
        "up": "Z",
        "parts": parts,
        "camera": {"eye": eye, "look": look, "lens": lens},
        "light": {
            "sun": unit(sun),
            "columns": ["red", "green", "blue", "front_m", "half_width_m", "seconds"],
            "keys": [daylight(name, i) for i in range(1 if name == "twins" else 120)],
        },
    }
    (DATA / (name + ".json")).write_text(json.dumps(data, indent=1) + "\n")


def load(name="fork"):
    if name not in titles:
        raise ValueError(name)
    data = json.loads((DATA / (name + ".json")).read_text())
    assert data["id"] == name and data["up"] == "Z" and data["metres"] == 1
    for p in data["parts"]:
        assert p["at"] == [0] * 3 and p["scale"] == 1 and p["yaw_deg"] == 0
    assert [p["model"] for p in data["parts"]] == [
        f + ".glb" for f in (RIVER if name != "path" else ["laneW", "laneE", "coppice"])
    ]
    data["models"] = list(read(name))
    return data


def tracer():
    lib = C.CDLL(str(ROOT / "bough.so"))
    a = C.c_int
    p = C.c_void_p
    for fn, args, res in [
        (lib.begin_view, [a, a], p),
        (lib.add_part, [p, a, p, a, p], None),
        (lib.bake, [p, a, a, p], None),
        (lib.draw, [p, p, p], None),
        (lib.finish, [p], None),
    ]:
        fn.restype = res
        fn.argtypes = args
    return lib


def render(data, width=1280, aa=4, clip=False, frame=0):
    if width % 16 or not 64 <= width <= 4096 or aa not in (1, 4, 9, 16, 25, 36):
        raise ValueError((width, aa))
    light = data["light"]
    t = perf_counter()
    lib = tracer()
    sc = lib.begin_view(list(titles).index(data["id"]), data["revision"])
    try:
        for _, v, f in data["models"]:
            assert (
                v.dtype == np.float32
                and f.dtype == np.int32
                and v.flags.c_contiguous
                and f.flags.c_contiguous
                and v.shape[1] == 9
                and f.shape[1] == 4
                and 0 <= f[:, :3].min()
                and f[:, :3].max() < len(v)
            )
            lib.add_part(sc, len(v), v.ctypes.data, len(f), f.ctypes.data)
        c = data["camera"]
        opt = np.array([*c["eye"], *c["look"], c["lens"], *light["sun"]], "f")
        assert opt.shape == (10,) and np.isfinite(opt).all()
        lib.bake(sc, width, aa, opt.ctypes.data)
        print("bake", round(perf_counter() - t, 3), flush=True)
        image = np.empty((9 * width // 16, width, 3), "u1")
        for k in range(120) if clip else [frame]:
            values = np.array(light["keys"][k], "f")
            assert values.shape == (6,) and np.isfinite(values).all()
            lib.draw(sc, values.ctypes.data, image.ctypes.data)
            yield Image.fromarray(image.copy())
    finally:
        lib.finish(sc)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("names", nargs="*")
    p.add_argument("--prepare", type=int, choices=[1, 2, 3])
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--aa", type=int, default=4)
    p.add_argument("--clip", action="store_true")
    p.add_argument("--frame", type=int, default=0)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name in args.names or (["fork", "path"] if args.clip else titles):
        t = perf_counter()
        if args.prepare:
            write(name, args.prepare)
        model = load(name)
        print(name, "load", round(perf_counter() - t, 3), flush=True)
        for k, im in enumerate(
            render(model, args.width, args.aa, args.clip, args.frame)
        ):
            if args.clip:
                folder = args.output / name
                folder.mkdir(exist_ok=True)
                im.save(folder / f"{k:03}.png", compress_level=1)
            else:
                im.save(args.output / (name + ".jpg"), quality=96, subsampling=0)
        print("total", round(perf_counter() - t, 3), flush=True)
