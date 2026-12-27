"""CPU render using only public layout records, mesh cache and local code."""

from model import *
import ctypes as ct
from PIL import Image
from time import monotonic

lib = ct.CDLL(str(ROOT / "src/light.so"))
ptr = ct.c_void_p
lib.setup.argtypes = [ct.c_int, ptr] * 4
lib.setup.restype = None
lib.picture.argtypes = [ct.c_int] * 3 + [ptr, ptr]
lib.picture.restype = None
lib.visible.argtypes = [ptr, ptr, ct.c_float]
lib.visible.restype = ct.c_int


def prepare(l):
    vv = []
    ff = []
    offset = 0
    for i, (m, v, f) in enumerate(parts(l)):
        mat = dict(
            wall=1,
            floor=2 if phase.index(l["scene"]) in indoor else 7,
            pillar=3,
            slate=3,
            slab=3,
            marker=3,
            timber=4,
            desk=4,
            chrome=5,
            ink=5,
            lamp=6,
            asphalt=7,
            earth=7,
            city=8,
            panel=9,
            glass=10,
            bible=11,
            book=12,
            card=13,
            tome=14,
            brick=15,
            spine=16,
            paper=17,
            leaf=18,
        ).get(m["kind"], 0)
        p = (v[:, :3] - m["at_m"]) @ spin(m["yaw_deg"] * D)
        uv = (p - p.min(0)) / np.maximum(np.ptp(p, axis=0), 0.000001)
        vv.append(np.c_[v, uv])
        ff.append(
            np.c_[
                f + offset,
                np.tile(
                    [mat, ["front", "middle", "back"].index(m["layer"]), i], (len(f), 1)
                ),
            ]
        )
        offset += len(v)
    a = l["light"]
    c = l["camera"]
    s = np.array(
        [[*m["at_m"], *m["color"], m["power"]] for m in a["locals"]], dtype="f"
    )
    fx = np.array(
        [[*m["root"], m["height"], m["lean"], 0] for m in l["emitters"]], dtype="f"
    )
    for r, m in zip(fx, l["emitters"]):
        r.view("i")[-1] = dict(smoke=0, fire=1, torch=2).get(m["type"], 3)
    r = unit(np.cross(c["forward"], Z))
    cam = np.float32(
        [
            *c["eye"],
            *c["forward"],
            *r,
            *c["up"],
            *a["key_to_source"],
            *a["key_rgb"],
            *c["focus_m"],
            c["lens_mm"] / 36,
            a["key"],
            a["fill"],
            a["extinction"],
            a["exposure"],
            l["sky"],
            0,
        ]
    )
    cam.view("i")[-1] = phase.index(l["scene"])
    arrays = [
        np.ascontiguousarray(np.vstack(vv), "f"),
        np.ascontiguousarray(np.vstack(ff), "i"),
        s,
        fx,
    ]
    lib.setup(*[x for a in arrays for x in (len(a), a.ctypes.data)])
    return cam, arrays


def draw(l, width=640, samples=1):
    cam, tmp = prepare(l)
    height = width * 9 // 16
    img = np.empty((height, width, 6), "f")
    lib.picture(width, height, samples, cam.ctypes.data, img.ctypes.data)
    assert np.isfinite(img).all()
    return img


def savepic(img, path):
    path.parent.mkdir(exist_ok=True, parents=True)
    Image.fromarray(np.uint8((img[:, :, :3] * 255 + 0.5).clip(0, 255))).save(
        path, quality=96, subsampling=0
    )


def stats(l, img):
    fg = img[:, :, 3]
    reg = [round(float(np.mean(fg == k)), 4) for k in range(3)]
    return reg


if __name__ == "__main__":
    path, width, samples, *ids = sys.argv[1:]
    for i in range(12):
        for j in range(5):
            l = build(i, j)
            if ids and l["id"] not in ids:
                continue
            t = monotonic()
            img = draw(l, int(width), int(samples))
            savepic(img, Path(path) / (l["id"] + ".jpg"))
            print(l["id"], stats(l, img), round(monotonic() - t, 3), flush=True)
