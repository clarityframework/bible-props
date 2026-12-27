"""Load the GLBs (local files only) including native 24 Hz neck tracks."""

import argparse
import ctypes as C
import json
import struct
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

from geometry import BASIS, DATA, ROOT, faces, layers

titles = {
    "hill": "丘に座って聞く百人",
    "apart": "門前の輪から離れて立つ人",
    "lamps": "陶灯を持つ夜の集まり",
}


def decode(path):
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    meta = json.loads(raw[20 : 20 + n])

    def track(i):
        a = meta["accessors"][i]
        v = meta["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            raw, "<f4", v["byteLength"] // 4, 28 + n + v["byteOffset"]
        ).reshape(121, -1)

    d = {}
    for anim in meta.get("animations", []):
        for channel in anim["channels"]:
            a = anim["samplers"][channel["sampler"]]
            assert np.allclose(track(a["input"])[:, 0], np.arange(121) / 24)
            trg = channel["target"]
            name = meta["nodes"][trg["node"]]["name"]
            values = track(a["output"])
            d.setdefault(name, {})[trg["path"]] = (
                values @ BASIS.T
                if trg["path"] == "translation"
                else BASIS @ Rotation.from_quat(values).as_matrix() @ BASIS.T
            )
    return d


def load(name="hill", folder=DATA):
    if name not in titles:
        raise ValueError(name)
    d = json.loads((folder / (name + ".json")).read_text())
    assert (
        d["id"] == name
        and d["model"] == name + ".glb"
        and d["metres"] == 1
        and d["up"] == "Z"
    )
    file = folder / d["model"]
    d["tracks"] = decode(file)
    d["meshes"] = {label: (v, faces(m)) for _, label, v, m in layers(file)}
    return d


def at(data, k):
    out = data["meshes"].copy()
    for name, row in data["tracks"].items():
        v, f = out[name]
        v = v.copy()
        a = row["rotation"][k]
        v[:, :3] = (v[:, :3] - row["translation"][0]) @ a.T + row["translation"][k]
        v[:, 3:6] = v[:, 3:6] @ a.T
        out[name] = (v, f)
    return out


def tracer():
    lib = C.CDLL(str(ROOT / "sun.so"))
    a, p = C.c_int, C.c_void_p
    for fn, args, res in [
        (lib.begin_view, [a, a], p),
        (lib.add_part, [p, a, p, a, p], None),
        (lib.lamps, [p, a, p], None),
        (lib.bake, [p, a, a, p], None),
        (lib.draw, [p, p, p], None),
        (lib.finish, [p], None),
    ]:
        fn.argtypes = args
        fn.restype = res
    return lib


def render(s, width=1280, aa=4, start=0, count=1):
    assert (
        width % 16 == 0
        and 64 <= width <= 4096
        and aa in [1, 4, 9, 16, 25, 36]
        and start + count <= 121
    )
    lib = tracer()
    sc = None
    mode = list(titles).index(s["id"])
    c = s["camera"]
    light = s["light"]
    opt = np.array([*c["eye"], *c["look"], c["lens"], *light["sun"]], "f")
    sources = np.array([i["center"] for i in light["lamps"]], "f")
    image = np.empty((width * 9 // 16, width, 3), "u1")
    try:
        for k in range(start, start + count):
            if k == start or s["tracks"]:
                if sc:
                    lib.finish(sc)
                sc = lib.begin_view(mode, s["revision"])
                current = at(s, k)
                for v, f in current.values():
                    assert (
                        v.flags.c_contiguous
                        and v.dtype == np.float32
                        and v.shape[1] == 9
                    )
                    assert (
                        f.flags.c_contiguous
                        and f.dtype == np.int32
                        and f.shape[1] == 4
                        and 0 <= f[:, :3].min() <= f[:, :3].max() < len(v)
                    )
                    lib.add_part(sc, len(v), v.ctypes.data, len(f), f.ctypes.data)
                if len(sources):
                    lib.lamps(sc, len(sources), sources.ctypes.data)
                lib.bake(sc, width, aa, opt.ctypes.data)
            values = np.array([*light["key"], k / 24], "f")
            lib.draw(sc, values.ctypes.data, image.ctypes.data)
            yield Image.fromarray(image.copy())
    finally:
        if sc:
            lib.finish(sc)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("output", type=Path)
    a.add_argument("names", nargs="*")
    a.add_argument("--width", type=int, default=1280)
    a.add_argument("--aa", type=int, default=4)
    a.add_argument("--frame", type=int, default=0)
    a.add_argument("--clip", action="store_true")
    o = a.parse_args()
    for k in o.names or (["apart", "lamps"] if o.clip else titles):
        sub = o.output / k if o.clip else o.output
        sub.mkdir(exist_ok=True, parents=True)
        t = perf_counter()
        model = load(k)
        print(k, "load", round(perf_counter() - t, 3), flush=True)
        for i, im in enumerate(
            render(model, o.width, o.aa, o.frame, 120 if o.clip else 1)
        ):
            if i % 24 == 0:
                print(i, round(perf_counter() - t, 3), flush=True)
            if o.clip:
                im.save(sub / f"{i:03}.png", compress_level=1)
            else:
                im.save(sub / (k + ".jpg"), quality=96, subsampling=0)
        print("total", round(perf_counter() - t, 3), flush=True)
