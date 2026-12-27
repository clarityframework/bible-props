from models import *
import ctypes as C

lib = C.CDLL(str(ROOT / "work/light.so"))


def ptr(v):
    return C.c_void_p(v.ctypes.data)


def draw(plan, w, samples=1, rays=4):
    if w < 16 or w % 16 or samples < 1 or rays < 0:
        raise ValueError("settings")
    h = w * 9 // 16
    lib.start()
    maps = {}
    keep = []
    labels = []

    def img(key):
        if key is None:
            return -1
        if key not in maps:
            a = texture(key)
            n = maps[key] = len(maps)
            if n >= 1024:
                raise ValueError("too many images")
            lib.texture(n, a.shape[1], len(a), ptr(a))
        return maps[key]

    for j, o in enumerate(plan["objects"]):
        for v, f, (x, y, r, m, k) in expand(o):
            i = len(labels)
            if i >= 1024:
                raise ValueError("too many surfaces")
            if (
                v.dtype != np.float32
                or f.dtype != np.int32
                or v.shape[1] != 15
                or f.shape[1] != 3
                or f.min() < 0
                or f.max() >= len(v)
            ):
                raise ValueError("mesh")
            labels.append(j)
            keep.extend([v, f])
            lib.geometry(len(v), len(f), i, ptr(v), ptr(f))
            lib.paint(i, img(x), img(y), C.c_float(r), C.c_float(m), k)
    lib.commit()
    c = plan["camera"]
    l = plan["light"]
    d = plan["caster"]
    view = V([*c["eye"], *c["look"], np.degrees(2 * np.arctan(18 / c["lens_mm"]))], "f")
    lib.prepare(w, h, rays, samples, int(l["interior"]), ptr(view))
    a = V(
        [
            *l["to_light"],
            *l["rgb"],
            *l["fill"],
            *d["anchor_m"],
            *d["axis"],
            d["width_m"],
            *d["edges"],
            d["penumbra"],
            d["cut"],
            l["exposure"],
            *l["zenith"],
            *l["horizon"],
            l["haze_m_inv"],
            l["clouds"],
            l["interior"],
            l.get("angular_span_rad", 0),
        ],
        "f",
    )
    pix = np.empty((h, w, 3), "u1")
    tag = np.empty((h, w), "i")
    lib.render(ptr(a), ptr(pix), ptr(tag))
    return pix, V(labels + [-1])[tag]
