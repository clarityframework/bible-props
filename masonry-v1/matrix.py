"""Probe three seeds, five openings and both LODs at the target size."""

from bond import Wall, layout, outline, union_all, kinds
from itertools import product
from dataclasses import replace
from wall import panels, frame
from verify import structural, save
import numpy as np


def designs():
    for k, seed, mode in product(kinds, [5, 13, 95], range(5)):
        yield Wall(
            k,
            door=1 if mode in (1, 2) else 0,
            window=0.76 if mode > 2 else 0,
            arch=mode in (2, 4),
            seed=seed,
        )


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    results = []
    for c in designs():
        polys = [p for p, m in layout(c)]
        union = union_all(polys)
        delta = abs(sum(p.area for p in polys) - union.area)
        assert delta < 1e-10, (c, delta)
        if c.span:
            intrusion = union.intersection(outline(c, 180)).area
            assert intrusion < 1e-10, (c, intrusion)
            wedges, bearing = structural(c)
        else:
            intrusion = 0
            wedges = 0
            bearing = ""
        counts = []
        for lod, limit in [("near", 150000), ("far", 5000)]:
            mesh = list(panels(replace(c, lod=lod), np.zeros((312, 624))))
            count = sum(len(f) for p, uv, f in mesh)
            assert count <= limit, (c, count)
            for p, uv, f in mesh:
                frame(p, uv, f)
            counts.append(count)
        results.append(
            [
                c.kind,
                c.seed,
                c.door,
                c.window,
                int(c.arch),
                *counts,
                round(delta, 10),
                round(intrusion, 10),
                wedges,
                bearing,
            ]
        )
    save("matrix", "kind seed door window arch near far overlap_m2 intrusion_m2 wedges bearing_m", results)
    print(len(results), "designs,", 2 * len(results), "meshes passed")


if __name__ == "__main__":
    check()
