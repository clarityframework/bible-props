from city import *
import csv
from PIL import Image

OUT = ROOT / "work" / "pictures"
MODES = ["dawn", "day", "dusk", "moon", "shade"]
DESC = ["夜明け", "昼", "夕方", "満月", "暗い昼"]


def plan():
    for k, row in SHOTS.items():
        for m in [0, 1, 4, 2, 3] if k in broad and k != "plan" else [row[5]]:
            yield k, m, k + "-" + MODES[m] + ".jpg"


def render(keys=None):
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    a = make()
    total = len(list(plan()))
    print("assembly", round(a["seconds"], 3), total, flush=True)
    for name in SHOTS:
        if keys and name not in keys:
            continue
        p, label, eye, at, angle, k = SHOTS[name]
        W = 1280
        H = 720
        AA = 3
        camera = V([*eye, *at, angle], "f")
        begin = time.perf_counter()
        lib.prepare(W, H, 8, AA, 0, ptr(camera))
        dt = time.perf_counter() - begin
        for n, mode, filename in plan():
            if n != name:
                continue
            now = time.perf_counter()
            im = view.paint(W, mode, AA)
            Image.fromarray(im).save(OUT / filename, quality=92, subsampling=0, optimize=True)
            sec = dt + time.perf_counter() - now
            (OUT / (filename + ".sec")).write_text(str(round(sec, 5)))
            print(filename, round(sec, 2), round(time.perf_counter() - started, 2), flush=True)


if __name__ == "__main__":
    render(sys.argv[1:])
