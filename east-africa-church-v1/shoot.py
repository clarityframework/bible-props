from view import *
from math import degrees, atan

L[0][:2] = [[0.628, -1, 0.409], [3.28, 1.891, 0.742]]
L[2][:2] = [[-0.871, -0.776, 0.366], [3.72, 1.758, 0.547]]
L[3][1] = [0.087, 0.118, 0.219]
L[3][2] = [0.119, 0.135, 0.207]
L[3][5] = 0.959
L[0][-1] = 0.0026
L[2][-1] = 0.0024


def init(file):
    lib.start()
    bank.clear()
    load(file)
    lib.gallery(int(file == "cross"))
    lib.commit()
    f = ROOT / "lamps" / (file + ".json")
    lamps = V(json.loads(f.read_text()) if f.exists() else [], "f")
    lib.lamps(len(lamps), ptr(lamps))


def render(spec, w, aa, ao):
    eye, look, lens, k = spec
    camera = V([*eye, *look, degrees(2 * atan(18 / lens))], "f")
    h = w * 9 // 16
    lib.prepare(w, h, ao, aa, int(k == 3), ptr(camera))
    sun, solar, ambient, zen, horizon, exposure, haze = L[k]
    data = V([*unit(V(sun)), *solar, *ambient, *zen, *horizon, exposure, haze, k, 0, 11, 0.017], "f")
    out = np.empty((h, w, 3), "B")
    lib.render(ptr(data), 2 if aa <= 1 else 4, ptr(out))
    return out


def batch(keys, w):
    base = ROOT / "work" / ("gallery" if w >= 1024 else "draft")
    base.mkdir(exist_ok=True, parents=True)
    for key in keys:
        init(key)
        poses = json.loads((ROOT / "cameras" / (key + ".json")).read_text())
        for i, v in enumerate(poses):
            b = render(v, w, *((2, 12) if w >= 1024 else (1, 5)))
            Image.fromarray(b).save(base / f"{key}-{i}.jpg", quality=93, subsampling=0)
        print(key, len(poses), flush=True)


if __name__ == "__main__":
    from setting import keys

    batch(sys.argv[2:] or keys, int(sys.argv[1]))
