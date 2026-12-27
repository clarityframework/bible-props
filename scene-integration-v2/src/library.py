from base import *
from PIL import Image
import ctypes as C
from functools import lru_cache

lib = C.CDLL(str(ROOT / "work/light.so"))


def ptr(x):
    return C.c_void_p(x.ctypes.data)


def load_asset(key):
    p = ROOT / "sources" / (key + ".npz")
    bins = defaultdict(list)
    if key.startswith("speech"):
        a = dict(np.load(p.parent / "figures" / p.name))
        for group in [s[:-2] for s in a if s.endswith("_p")]:
            f = a[group + "_f"]
            v = makeverts(a[group + "_p"], f, a[group + "_c"])
            bins["robe" if "robe" in group or "sandal" in group else "body", group].append((v, f))
        tags = {m: dict(base=None, normal=None, metal=0, rough=0.87, alpha=1) for k, m in bins}
        return combine(bins, tags), [], sum(len(v) for group in bins.values() for v, f in group)
    a = dict(np.load(p))
    d = json.loads(str(a.pop("layout")))
    src = {}
    for k in d["entries"]:
        x = a[k + "p"].T
        n = a[k + "n"].T.astype("f") / 127
        src[k] = (
            np.column_stack([x, n[:, :3], a[k + "u"].T, a[k + "c"].T.astype("f") / 255, n[:, 3:]]).astype(
                "f"
            ),
            a[k + "f"].astype("i"),
        )
    for name, k, h in d["parts"]:
        m, role = d["entries"][k]
        v, f = src[k]
        v = v.copy()
        H = V(h, dtype="f")
        rot = H[:, :3]
        v[:, :3] = ungl(v[:, :3] @ rot.T + H[:, 3])
        v[:, 3:6] = unit(ungl(v[:, 3:6] @ np.linalg.inv(rot)))
        v[:, 11:14] = unit(ungl(v[:, 11:14] @ rot.T))
        if np.linalg.det(rot) < 0:
            f = f[:, ::-1]
        bins[role, m].append((v, f))
    return combine(bins, d["materials"]), d["removed"], sum(len(v) for v, f in src.values())


def combine(bins, tags):
    out = []
    for (role, m), blocks in bins.items():
        ids = []
        offset = 0
        for v, f in blocks:
            ids.append(f + offset)
            offset += len(v)
        out.append((role, m, tags[m], np.concatenate([v for v, f in blocks]), np.concatenate(ids)))
    return out


@lru_cache(maxsize=90)
def pixels(n):
    return np.asarray(
        Image.open(next((ROOT / "sources/m").glob(n.split(".")[0] + ".*"))).convert("RGB")
    ).copy()


class Rays:
    def __init__(s, pieces, r=1, show=False):
        s.items = pieces
        lib.start()
        lib.revision(r, 0)
        ids = {}

        def tx(n):
            if not n or not show:
                return -1
            if n not in ids:
                a = pixels(n)
                i = len(ids)
                ids[n] = i
                lib.texture(i, a.shape[1], len(a), ptr(a))
            return ids[n]

        s.keep = []
        for i, (role, m, t, v, f) in enumerate(pieces):
            v, f = np.ascontiguousarray(v, "f"), np.ascontiguousarray(f, "i")
            s.keep.extend((v, f))
            lib.geometry(len(v), len(f), i, ptr(v), ptr(f))
            lib.paint(
                i,
                tx(t["base"]),
                tx(t["normal"]),
                C.c_float(t["rough"]),
                C.c_float(t["metal"]),
                2 if m == "water" else 3 if m in ["wick", "Lamp"] else int(role != "solid"),
            )
        lib.commit()

    def ids(s, p, d):
        p, d = np.broadcast_arrays(p, d)
        p, d = np.ascontiguousarray(p.reshape(-1, 3), "f"), np.ascontiguousarray(d.reshape(-1, 3), "f")
        a = np.empty(len(p), "f")
        i = np.empty(len(p), "i")
        lib.identify(len(p), ptr(p), ptr(d), ptr(a), ptr(i))
        return a, i

    def ground(s, xy, z):
        xy = V(xy).reshape(-1, 2)
        p = np.column_stack([xy, np.broadcast_to(z, len(xy))])
        a, i = s.ids(p, -Z)
        return p[:, 2] - a, i


def bounds(chunks):
    return V(
        [
            np.min([a[:, :3].min(0) for *_, a, b in chunks], 0),
            np.max([a[:, :3].max(0) for *_, a, b in chunks], 0),
        ]
    )
