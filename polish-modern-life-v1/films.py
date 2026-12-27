"""CPU animation straight from the GLB tracks. All frames are lit and traced in 3D."""

from cycle import *
from timebase import keys


def sequence(k, width=864):
    out = ROOT / "work" / "film" / k
    out.mkdir(exist_ok=True, parents=True)
    d = json.loads((ROOT / f"models/{k}.json").read_text())
    SHOTS[k] = [k, *[d[q] for q in ("eye", "look", "lens", "hour")]]
    motion = keys(k)
    assert len(motion) >= 4
    stage = Stage(k, motion)
    t = time.perf_counter()
    for i in range(120):
        stage.pose(i)
        im = stage.render(k, width, 2, 4)
        im.save(out / f"{i:03}.png", compress_level=2)
        if i % 15 == 0 or i == 119:
            print(k, i, round(time.perf_counter() - t, 2), flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or DYNAMIC:
        sequence(k)
