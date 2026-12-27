import sys, ctypes as C, time

sys.path.insert(0, "src")
from sets import *
from PIL import Image

lib = C.CDLL(str(ROOT / "work/atrium.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


def prepare(groups):
    lib.start()
    for name, k, w, f in groups:
        lib.geometry(len(w), len(f), k, ptr(w), ptr(f))
    lib.commit()


def render(s, t, width=1280, N=3, ao=8):
    h = width * 9 // 16
    eye, look, lens = s.view
    l = V([[*p, *c, w] for p, c, w in s.lamps], dtype="f")
    e = V([*eye, *camera(eye, look).ravel(), *s.env, *s.sun(t), lens, s.power, s.haze, 0, 0, 0], dtype="f")
    e.view("i")[-3:] = [len(l), s.v, s.i]
    a = np.empty((h, width, 3), "u1")
    lib.draw(width, h, N, ao, ptr(e), ptr(l), ptr(a))
    return a


def still(i, v, N=3, ao=8):
    t = time.perf_counter()
    s = make(i, v)
    g = s.group()
    tm = {1: 0.875, 6: 4.75}.get(i, 0)
    w = list(s.at(g, tm))
    prepare(w)
    prep = time.perf_counter() - t
    a = render(s, tm, N=N, ao=ao)
    total = time.perf_counter() - t
    path = ROOT / "results" / f"r{v}"
    path.mkdir(exist_ok=True)
    Image.fromarray(a).save(path / (ids[i - 1] + ".jpg"), quality=95, subsampling=0)
    print(i, v, round(prep, 4), round(total, 4), flush=True)


if __name__ == "__main__":
    for i in map(int, sys.argv[2] if len(sys.argv) > 2 else "123456"):
        still(i, int(sys.argv[1]))
