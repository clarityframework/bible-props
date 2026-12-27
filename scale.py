"""Three scale references with 1.70 metre figures. Kept out of the asset files."""

import argparse

import numpy as np
from PIL import Image

from mesh import Mat, Model, V, X, Y, Z
from render import Stage
from site_model import building, car, grounds


def reference(at):
    v = Model("Scale")
    a = V(at)
    m = Mat("c99551")
    v.oval(a + 1.578 * Z, [0.086, 0.103, 0.122], m)
    v.rod(a + 1.331 * Z, a + 1.502 * Z, 0.061, m)
    v.oval(a + 1.184 * Z, [0.201, 0.122, 0.287], m, power=0.76)
    v.oval(a + 0.893 * Z, [0.168, 0.116, 0.144], m)
    for s in [-1, 1]:
        k = a + X * s * 0.096
        v.rod(k + 0.083 * Z, k + 0.48 * Z, 0.048, m, 12, 0.067)
        v.rod(k + 0.48 * Z, k + 0.906 * Z, 0.073, m, 12, 0.092)
        v.oval(k + 0.04 * Z + 0.059 * Y, [0.061, 0.143, 0.04], m)
        k = a + X * s * 0.203
        v.rod(k + 1.36 * Z, k + 0.25 * s * X * 0.154 + 0.851 * Z, 0.057, m, 12, 0.039)
        v.oval(k + 0.042 * X * s + 0.805 * Z, [0.041, 0.061, 0.082], m)
    bounds = np.concatenate([p.p for p in v.parts])[:, 2]
    assert abs(np.ptp(bounds) - 1.70) < 0.001
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("output")
    args = ap.parse_args()
    figures = [
        reference(p)
        for p in [(-1.56, -0.41, 0.004), (9.86, 6.76, 0.004), (2.65, 20.4, 0.135)]
    ]
    s = Stage([car(), grounds(), building(), *figures])
    out = Image.new("RGB", (1920, 1080))
    for i, k in enumerate(
        [
            ((-5.77, -4.71, 1.19), (-0.78, 0.153, 0.921), 54, 0),
            ((25.58, 0.11, 2.71), (10.29, 6.81, 3.774), 56, 0),
            ((0.548, 12.691, 1.584), (2.61, 21.33, 1.969), 57, 0),
        ]
    ):
        # Portrait crop from a physical perspective camera.
        a, _ = s.draw(k, 2, 1920, 2)
        out.paste(Image.fromarray(a[:, 640:1280]), (i * 640, 0))
    with open(args.output, "xb") as f:
        out.save(f, format="JPEG", quality=94)


if __name__ == "__main__":
    main()
