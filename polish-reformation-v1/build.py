from scenes import *
import argparse, time, csv, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["build", "draw", "draft", "film"])
    ap.add_argument("names", nargs="*")
    opts = ap.parse_args()
    out = ROOT / "work" / "pass3"
    out.mkdir(parents=True, exist_ok=True)
    stats = []
    for name in opts.names or SETTINGS:
        start = time.perf_counter()
        s = make(name)
        if opts.task == "build":
            (ROOT / "assets").mkdir(exist_ok=True)
            path = ROOT / "assets" / (name + ".glb")
            export(s, path)
            dump(ROOT / (name + ".json"), s.layout())
            dump(ROOT / (name + ".part.json"), card(s))
            print(name, path.stat().st_size, flush=True)
        else:
            geo = view.pack(s)
            sec = time.perf_counter() - start
            if opts.task == "film":
                assert len(opts.names) == 1 and s.wave
                for j in range(120):
                    im, _ = s.picture(geo, 640, 1, 3, j)
                    sys.stdout.buffer.write(im.tobytes())
                return
            width, aa, n = (640, 1, 2) if opts.task == "draft" else (1280, 2, 5)
            image, elapsed = s.picture(geo, width, aa, n)
            image.save(out / (name + ".jpg"), quality=95, subsampling=0)
            stats.append([name, len(geo[1]), round(sec, 4), round(elapsed, 4)])
            print(stats[-1], flush=True)
            assert sec < 60
    if opts.task == "draw" and not opts.names:
        with (out / "timings.csv").open("w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["scene", "faces", "setup_s", "draw_s"])
            w.writerows(stats)


if __name__ == "__main__":
    main()
