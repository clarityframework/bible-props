"""Find a quiet quarter of each frame using the rendered ID mask and luminance."""

from read import *
import sys

sys.path.insert(0, "src")
from math3d import *


def region(a, w, h):
    t = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return (t[h:, w:] + t[:-h, :-w] - t[:-h, w:] - t[h:, :-w])[::4, ::4] / (w * h)


def choose(pic, main):
    dx = np.abs(np.diff(pic, axis=1, prepend=pic[:, :1]))
    dy = np.abs(np.diff(pic, axis=0, prepend=pic[:1]))
    edge = np.maximum(dx, dy) >= 32
    met = [main, edge, pic, pic * pic]
    all = []
    for w in (160, 180, 200, 225, 240, 256, 288, 320, 360, 384, 400, 450, 480, 512, 576, 600, 640):
        h = int(np.ceil(57600 / w))
        a, b, c, d = [region(q, w, h) for q in met]
        val = a * 9000000 + np.sqrt(np.maximum(0, d - c * c)) + 240 * b + abs(w / 640 - 0.5) * 11
        y, x = np.unravel_index(val.argmin(), val.shape)
        all.append((val[y, x], a[y, x], b[y, x], int(4 * x), int(4 * y), w, h))
    return min(all)


if __name__ == "__main__":
    d = layouts()
    zones = {}
    for g in d["scenes"]:
        for v in g["options"]:
            cam = v["camera"]
            o = v["objects"]
            k = f"{g['number']:02}" + v["variant"]
            f = Path(sys.argv[1]) / k
            s = np.load(f.with_suffix(".npz"))["label"]
            a = np.asarray(Image.open(f.with_suffix(".jpg")).convert("L")).astype(float)
            role = np.isin(s, [i for i, x in enumerate(o) if x["role"] == "主役"])
            if g["number"] == 12:
                role = s != -1
            val, hit, busy, x, y, w, h = choose(a, role)
            zones[k] = [x / 640, y / 360, w / 640, h / 360]
            print(
                k,
                round(float(hit) * 100, 3),
                round(float(busy) * 100, 3),
                x,
                y,
                w,
                h,
                round(float(val), 2),
                flush=True,
            )
    save("data/zones.json", zones)
