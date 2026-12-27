import sys
from pathlib import Path
from PIL import Image
from stage import keys, make
from src.chart import compose
import numpy as np


def render(v, spp, out):
    p = Path(out)
    p.mkdir(exist_ok=True)
    for key in keys:
        pano = make(key).draw(v, spp) if spp else np.array(Image.open("work/" + key + ".png"))
        Image.fromarray(compose(key, pano, v)).save(p / (key + ".jpg"), quality=96, subsampling=0)


if __name__ == "__main__":
    render(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
