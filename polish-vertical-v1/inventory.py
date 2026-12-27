"""Count first hits per drawn node, independently of lighting. Exclude sky."""

from stage import make, keys
from PIL import Image
from src import surfaces, strokes
import csv, numpy as np, cv2


def count(k, writer):
    s = make(k)
    ids = s.ids(1080)
    assert ids.shape == (1920, 1080)
    visible = np.bincount(ids[ids >= 0], minlength=len(s.mesh))
    groups = {}
    added = set()
    ancestry = {
        row["source"].split("/")[-1]
        for row in csv.DictReader(open("使った部品.csv"))
        if row["scene"] in (k, "all")
    }
    for index, (part, c) in enumerate(zip(s.data["items"], visible, strict=True)):
        n, source = part["name"], part["source"]
        src = source.split()[0]
        if src == "assemble.build":
            src = "assemble.py"
        if src == "sea.hpp":
            src = "sea.hpp + field.hpp + shape.hpp"
        if source.startswith("new:"):
            added.add(n)
        else:
            assert src in ancestry, (k, n, src)
        writer.writerow([k, n, source, int(c)])
        if c:
            groups[n] = int(c)

    def mask(*heads):
        return np.isin(ids, [i for i, a in enumerate(s.mesh) if a[0].startswith(heads)])

    person = mask("Body.", "robe.")
    assert mask("Body.").any() and mask("robe.").any()
    assert len(groups) > 0 and all(x > 0 for x in groups.values())
    assert len(added) <= 3
    assert len(set(groups) - added) / len(groups) > 0.80
    assert sum(c for n, c in groups.items() if n not in added) / sum(groups.values()) > 0.80
    if k == "candle":
        assert mask("room.text.").any() and mask("Flame.").any()
        im = np.array(Image.open("round3/candle.jpg"))
        safe = np.zeros_like(person)
        safe[265:667, 128:925] = True
        assert not np.any(person & safe)
        a, words, heights = strokes.mask(im.shape, "light", 0.485, 0.24, 0.054)
        out = surfaces.wood(im, a, 0, exclude=person | ~safe)
        inside = cv2.resize(a, (1080, 1920), interpolation=cv2.INTER_AREA) > 0
        assert not np.any(inside & (~safe | person))
        im[inside] = out[inside]
        Image.fromarray(im).save("checks/letter.jpg", quality=95, subsampling=0)
        print("letter heights px", heights, "safe box px", safe.sum())
    if k == "storm":
        assert (ids[:960] == -1).all()
        assert mask("vessel.").any() and mask("water.").any()
    if k == "tomb":
        assert s.cam["eye"][2] < s.cam["look"][2]
        assert mask("stone.Linen.").any()
        s.set(0)
        assert (s.ids(270) == s.runner[0]).any()
    # Give the alternative count even if the derived sea were a new object.
    nonwater = sum(not n.startswith("water.") and n not in added for n in groups)
    assert nonwater / len(groups) > 0.8
    print(
        k,
        len(groups),
        nonwater,
        int(visible.sum()),
        int(person.sum()),
        int(mask("water.").sum()),
        int((ids == -1).sum()),
    )


if __name__ == "__main__":
    with open("checks/visible.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scene", "node", "source", "visible_pixels"])
        for k in keys:
            count(k, w)
