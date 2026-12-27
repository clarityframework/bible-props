import sys, time

sys.path.insert(0, "src")
from read import *
from ray import draw
from models import *
from store import export


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("numbers", nargs="*", type=int)
    p.add_argument("--all", action="store_true")
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--geometry", action="store_true")
    p.add_argument("--only")
    p.add_argument("--quality", type=int)
    a = p.parse_args()
    a.output.mkdir(exist_ok=True, parents=True)
    for row in layouts()["scenes"]:
        if a.numbers and row["number"] not in a.numbers:
            continue
        for d in row["options"]:
            if a.only and d["variant"] != a.only:
                continue
            if not a.all and not a.only and d["variant"] != row["selected"]:
                continue
            name = f"{row['number']:02}" + d["variant"]
            b = a.output / name
            start = time.perf_counter()
            if a.geometry:
                export(d, b.with_suffix(".glb"))
            else:
                q = a.quality or (3 if a.width >= 1000 else 1)
                im, tag = draw(d, a.width, q, 4 + 2 * q)
                Image.fromarray(im).save(b.with_suffix(".jpg"), quality=95, subsampling=0)
                np.savez_compressed(b.with_suffix(".npz"), label=tag.astype("i2"))
            print(name, round(time.perf_counter() - start, 3), flush=True)


if __name__ == "__main__":
    main()
