from design import layout
from model import draw
from pathlib import Path
import numpy as np
import sys
from PIL import Image


def save(d, w, spp, folder):
    dest = Path(folder)
    dest.mkdir(exist_ok=True, parents=True)
    n = d["code"]
    img, ids = draw(d, w, spp)
    sub = np.isin(ids, [j for j, p in enumerate(d["objects"]) if p["is_subject"]])
    fore = np.isin(ids, [j for j, p in enumerate(d["objects"]) if p["layer"] == "手前"])
    Image.fromarray(img).save(dest / f"{n}.jpg", quality=94, subsampling=0)
    masks = np.asarray(ids, dtype="int16")
    np.savez_compressed(dest / f"{n}.npz", ids=masks)
    print(n, round(sub.mean() * 100, 2), round(fore.mean() * 100, 2), flush=True)


if __name__ == "__main__":
    folder = sys.argv[1]
    w = int(sys.argv[2])
    spp = int(sys.argv[3])
    codes = sys.argv[4:] or [f"{i:02}{c}" for i in range(1, 13) for c in "ABCDE"]
    for code in codes:
        d = layout(int(code[:2]), "ABCDE".index(code[2]))
        save(d, w, spp, folder)
