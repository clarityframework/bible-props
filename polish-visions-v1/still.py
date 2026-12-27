from stage import *

if __name__ == "__main__":
    l = int(sys.argv[1])
    folder = ROOT / f"work/v{l}"
    folder.mkdir(exist_ok=True, parents=True)
    for k in sys.argv[2:] or KEYS:
        w = World(k, l)
        t = time.perf_counter()
        im = w.draw(1280, 3 if l < 3 else 5)
        im.save(folder / f"{k}.jpg", quality=95, subsampling=0)
        print(k, round(w.load_s, 3), round(time.perf_counter() - t, 3), flush=True)
