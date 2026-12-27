"""Can image edges identify the same camera when the light changes?"""

from pathlib import Path
import csv
import numpy as np
from PIL import Image
from audit import write


def signature(file):
    with Image.open(file) as pic:
        assert pic.size == (1920, 1080)
        pixels = np.log1p(np.array(pic.convert("L"), float))
    # Pool unsigned differences in 60 x 60 tiles. Ignore file tags, hue and exposure.
    vals = []
    for direction in (0, 1):
        g = abs(np.roll(pixels, 5, axis=direction) - pixels)
        g[:5, :] = 0
        g[:, :5] = 0
        vals.append(g.reshape(18, 60, 32, 60).mean((1, 3)))
    q = np.stack(vals).ravel()
    q -= np.mean(q)
    return q / np.linalg.norm(q)


def check():
    folder = Path("stills")
    files = sorted(folder.glob("*.jpg"))
    assert len(files) == 25 and max(p.stat().st_size for p in files) < 1000000
    x = np.stack([signature(f) for f in files])[:15]
    product = x @ x.T
    np.fill_diagonal(product, -2.0)
    order = np.argsort(-product, axis=1)
    with (folder / "index.csv").open(encoding="utf-8") as fp:
        labels = [row["view"] for row in csv.DictReader(fp)]
    rows = []
    for i, (a, b, *other) in enumerate(order):
        rows.append(
            [
                files[i].name,
                files[a].name,
                files[b].name,
                product[i, a],
                product[i, b],
                int(labels[i] == labels[a]),
                int(labels[i] == labels[b]),
            ]
        )
    print(
        "nearest / second, camera match",
        sum(r[5] for r in rows),
        sum(r[6] for r in rows),
        "of",
        len(rows),
    )
    write("groups.csv", "file first second score_1 score_2 match_1 match_2", rows)


if __name__ == "__main__":
    check()
