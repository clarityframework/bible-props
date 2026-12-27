"""Matching close views using each version's own builder and rendering code."""

from pathlib import Path
import sys, csv

EXTRA = {
    "track": ("wild", (0.217, -0.285, 1.421), (0.518, 1.483, 0.015), 53.0, 0.00152, "morning"),
    "ledge": ("passage", (1.647, 6.271, 1.393), (6.844, 10.008, 1.31), 76.0, 0.000861, "noon"),
    "repairs": ("assembly", (-2.533, -12.96, 5.918), (-8.173, -5.921, 1.141), 64.0, 0.00142, "noon"),
    "shallows": ("spring", (-0.796, 5.817, 1.112), (-3.518, 6.603, -0.176), 71.0, 0.00122, "noon"),
}


def create(base, folder, width=1920):
    sys.path.insert(0, str(Path(base).resolve()))
    from places import build
    from view import draw, pack

    out = Path(folder)
    out.mkdir(exist_ok=True, parents=True)
    with open(out / "index.csv", "w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow("file model view phase".split())
        for n, (key, (place, eye, aim, fov, fog, phase)) in enumerate(EXTRA.items(), 37):
            s = build(place)
            im, _ = draw(pack(s), (eye, aim, fov, fog), phase, int(width), 2, 3, s.lights)
            im.save(out / (str(n) + ".jpg"), quality=94, subsampling=0)
            writer.writerow([str(n) + ".jpg", place, key, phase])
            print(n, key, flush=True)


if __name__ == "__main__":
    create(*sys.argv[1:])
