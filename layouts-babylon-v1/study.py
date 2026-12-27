import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

from compose import compose
from frame import save
from measure import measure

t = time.monotonic()


def score(a, im, mask):
    people = [j + 1 for j, o in enumerate(a["objects"]) if "pose" in o]
    h, w = mask.shape
    ids = [o["id"] for o in a["objects"]]
    focus = ids.index(a["subject"]) + 1
    y, x = np.where(mask == focus)
    near = [i + 1 for i, o in enumerate(a["objects"]) if o["plane"] == "near"]
    far = [i + 1 for i, o in enumerate(a["objects"]) if o["plane"] == "far"]
    seen = set(np.unique(mask))
    return [
        round(len(x) * 100 / mask.size, 3),
        round((np.ptp(y) + 1) / h, 2) if len(x) else 0,
        len(set(people) & seen),
        len(people),
        round(np.isin(mask, near).mean(), 3),
        round(np.isin(mask, far).mean(), 3),
    ]


def go(path, width, side=1, solids=False):
    path = Path(path)
    canvas = Image.new("RGB", (320 * 5, 180 * 12), "#242527")
    report = {}
    for n in range(1, 13):
        for k in range(5):
            a = compose(n, k)
            im, m = save(a, path, width, side, solids)
            measure(a, im, m)
            info = score(a, im, m)
            canvas.paste(im.resize((320, 180)), (320 * k, 180 * (n - 1)))
            report[a["id"]] = a
            print(a["id"], *info, round(time.monotonic() - t, 1), flush=True)
    canvas.save(path / "sheet.jpg", quality=93)
    (path / "scores.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1, allow_nan=False)
    )


if __name__ == "__main__":
    go(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), len(sys.argv) > 4)
