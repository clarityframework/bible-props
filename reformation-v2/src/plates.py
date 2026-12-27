"""Side-by-side cameras. Render from the released GLB rather than authoring data."""

from show import *
import argparse
import time


# One camera definition is used with both geometry sets.
def add(key, model, eye, at, deg, light, desk=False):
    aim(key, eye, at, deg, light, [model] + (["desk"] if desk else []))


add("01a-cell", "cell", [-0.415, -1.299, 0.558], [-1.058, 0.585, 0.598], 51, 4)
add("01b-tower", "tower", [0.741, -1.589, 0.458], [-0.628, 0.503, 0.59], 62, 4)
add("02-wharf", "wharf", [0.02, 0.088, 1.503], [0.513, 1.314, 1.008], 67, 5)
add("03a-letter", "letter", [0.02, -0.144, 0.157], [0, 0, 0.002], 55, 3, True)
add("03b-seal", "seal", [0.075, -0.223, 0.144], [0, 0, 0.051], 52, 3, True)
add("04a-book", "pocket", [0.158, -0.331, 0.177], [0.003, -0.013, 0.030], 54, 3, True)
add("04b-shelf", "tower", [0.224, -0.344, 1.484], [0.622, 1.795, 1.322], 68, 4)
add("05a-town", "market", [1.591, -7.56, 1.683], [-0.729, 3.397, 4.43], 99, 1)
add("05b-bank", "wharf", [-4.136, -8.345, 2.813], [1.101, 4.68, 3.51], 83, 5)
add("06-board", "lecture", [1.221, -1.533, 1.945], [0.023, 2.583, 2.023], 59, 4)
add("cargo-1", "wharf", [-0.38, 0.193, 1.251], [0.33, 1.31, 1.005], 47, 5)
add("cargo-2", "wharf", [1.281, 0.532, 1.771], [0.544, 1.297, 1.007], 43, 1)
add("cargo-3", "parcel", [0.482, -0.855, 0.643], [0, 0, 0.137], 46, 3, True)
add("room", "cell", [1.38, -2.153, 1.603], [-0.384, 0.471, 1.22], 78, 4)
add("study", "tower", [1.279, -2.36, 1.643], [-0.361, 0.688, 1.228], 74, 4)
add("books-close", "tower", [0.94, 0.898, 1.401], [0.638, 1.781, 1.273], 54, 4)
add("teaching", "lecture", [2.694, -3.83, 2.197], [-0.3, 1, 1.214], 71, 4)
add("market-close", "market", [-5.64, -2.67, 2.51], [-0.186, 3.96, 4.64], 86, 1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--before", type=Path)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--aa", type=int, default=3)
    parser.add_argument("--ao", type=int, default=8)
    parser.add_argument("--light", type=int)
    args = parser.parse_args()
    if args.before:
        import view

        view.ROOT = args.before.resolve()
    args.folder.mkdir(exist_ok=True, parents=True)
    for key in args.keys or [
        k
        for k in shots
        if k[:2].isdigit() or (not args.before and k.startswith("cargo-"))
    ]:
        now = time.perf_counter()
        image = Image.fromarray(
            picture(key, args.width, args.aa, args.ao, mode=args.light)
        )
        output = args.folder / (key + ".jpg")
        for quality in [93, 91, 89, 87]:
            image.save(output, quality=quality, subsampling=0)
            if output.stat().st_size < 1_000_000:
                break
        else:
            raise ValueError(f"{key} exceeds the byte budget")
        print(key, round(time.perf_counter() - now, 2), flush=True)
