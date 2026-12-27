"""Baked motion samples for intersection tests. With the optional test figure in the unoccupied landscape."""

from build import *


def frames(dst, v):
    dst.mkdir(parents=True, exist_ok=True)
    for k in ("noon", "veil"):
        init(342 if k == "noon" else 27)
        SITES[k](v)
        for i in (0, 17, 34, 51, 68, 85, 102, 119):
            save(dst / (k + f"-{i:03d}.glb"), LAMPS, freeze=i / 24)
    init(342)
    SITES["dusk"](v)
    person("Scale", [-4.63, -10.683, 0], 168, 1.70, IVORY, AZURE, None, edition=v)
    save(dst / "dusk-clearance.glb", LAMPS, freeze=0)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    p.add_argument("--version", default=3, type=int, choices=(1, 2, 3))
    a = p.parse_args()
    frames(a.dest, a.version)
