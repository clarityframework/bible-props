"""Two five-second takes. Every frame is ray-traced from the saved GLB."""

from stage import *

if __name__ == "__main__":
    for k in sys.argv[1:] or DYNAMIC:
        assert k in DYNAMIC
        world = World(k)
        folder = ROOT / "work" / "film" / k
        folder.mkdir(exist_ok=True, parents=True)
        t = time.perf_counter()
        for i in range(120):
            im = world.draw(864, 2, i)
            im.save(folder / f"{i:03}.png", compress_level=1)
            if i % 12 == 0 or i == 119:
                print(k, i, round(time.perf_counter() - t, 2), flush=True)
