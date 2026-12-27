import sys, time, io, ctypes as C

sys.path.insert(0, "src")
from scene import *
from PIL import Image

lib = C.CDLL(str(ROOT / "work/light.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


def load(s, t):
    lib.start()
    lib.revision(s.r, s.i)
    keep = []
    for name, raw in s.tex.items():
        typ, end = name.split("_")
        p = np.array(Image.open(io.BytesIO(raw)).convert("RGB"))
        keep.append(p)
        lib.texture((MAPS + NAMES[17:]).index(typ) * 2 + (end == "normal"), p.shape[1], len(p), ptr(p))
    for n, m, v, f in s.world(t):
        k = NAMES.index(m)
        if k == 16:
            continue
        v = np.ascontiguousarray(v, "f")
        f = np.ascontiguousarray(f, "i")
        assert v.shape[1] == 15 and f.shape[1] == 3 and f.min() >= 0 and f.max() < len(v)
        keep.extend([v, f])
        lib.geometry(len(v), len(f), k, ptr(v), ptr(f))
    lib.commit()
    s.keep = keep
    s.waves = np.ascontiguousarray(
        np.loadtxt(ROOT / "sources/waves.txt", dtype="f").reshape(2, 19, 5)[min(s.i, 1)]
    )
    lib.set_env(ptr(s.dome), s.dome.shape[1], ptr(s.waves))


def prepare(s, w, n, ao, t=0):
    load(s, t)
    c = V([*s.eye, *s.look, s.fov], "f")
    lib.prepare(w, w * 9 // 16, ao, n, 0, ptr(c))


def paint(s, w, t=0, ns=3):
    d, solar, amb, *_ = s.light(t)
    e = [0.467, 0.781, 0.746][s.i]
    a = V([*d, *solar, *amb, e, t], "f")
    out = np.empty((w * 9 // 16, w, 3), "B")
    lib.render(ptr(a), ns, ptr(out))
    return out


def still(key, r, w=1280, n=4, ao=9, folder=None):
    start = time.perf_counter()
    s = Room(key, r)
    prepare(s, w, n, ao)
    prep = time.perf_counter() - start
    im = paint(s, w, 0, 4)
    parts = [new for _, m, *_, new in s.parts if NAMES.index(m) != 16]
    counts = np.zeros(len(parts), "i")
    lib.counts(ptr(counts))
    share = 1 - counts[np.array(parts)].sum() / counts.sum()
    assert share > 0.8 and prep < 60
    print(
        f"Original samples {share:.6%}, visible meshes {sum(counts > 0)}, new {sum((counts > 0) & parts)}"
    )
    path = ROOT / (folder or f"round{r}")
    path.mkdir(exist_ok=True)
    Image.fromarray(im).save(path / (key + ".jpg"), quality=96, subsampling=0)
    print(key, r, round(prep, 3), round(time.perf_counter() - start, 3), flush=True)


if __name__ == "__main__":
    for k in sys.argv[2:] or keys:
        still(k, int(sys.argv[1]))
