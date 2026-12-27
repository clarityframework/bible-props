import csv
import numpy as np
from stage import make, ptr, keys


def count(k):
    s = make(k)
    c = s.cam
    cam = np.array([c["eye"], c["look"], s.data["light"]["sun"], [c["lens"], 0, 0]], "f")
    ids = np.zeros((280, 1280), "i")
    s.lib.coverage(1280, 280, ptr(cam), ptr(ids))
    pixels = np.bincount(ids[ids >= 0], minlength=len(s.mesh))
    seen = set()
    new = set()
    for item, n in zip(s.data["items"], pixels, strict=True):
        if n:
            if item["source"] == "water plane":
                new.add(item["name"])
            else:
                seen.add(item["name"])
        yield k, item["name"], item["source"], int(n)
    print(k, "visible reused, added", len(seen), len(new))
    assert len(seen) / (len(seen) + len(new)) > 0.80
    assert any(n.startswith("Body.") for n in seen) and any(n.startswith("robe.") for n in seen)


if __name__ == "__main__":
    with open("checks/visible.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scene", "node", "source", "visible_pixels"])
        for k in keys:
            w.writerows(count(k))
