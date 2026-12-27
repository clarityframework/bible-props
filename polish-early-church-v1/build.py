import sys, time

sys.path.insert(0, "src")
from sets import *


def build(i, v, poses=None):
    t = time.perf_counter()
    s = make(i, v)
    g = s.group()
    name = ids[i - 1]
    write(ROOT / "scenes" / f"{name}.json", s.record(g))
    glb(s, g, ROOT / "scenes" / f"{name}.glb")
    print(name, sum(len(x[3]) for x in g), round(time.perf_counter() - t, 3), flush=True)
    if poses and i in (1, 6):
        Path(poses).mkdir(exist_ok=True, parents=True)
        for tick in (0, 12, 21, 31, 39, 56, 72, 96, 120):
            glb(s, g, Path(poses) / f"{name}_{tick:03}.glb", tick / 24)


if __name__ == "__main__":
    for i in range(1, 7):
        build(i, int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
