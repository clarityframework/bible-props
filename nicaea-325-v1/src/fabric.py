"""Cocciopesto, brick facing, painted stucco and ridged tile. Units are metres."""

from form import *
from PIL import Image
from scipy.ndimage import map_coordinates


def tiles():
    r = np.random.default_rng(721)
    n = 768
    v, u = np.mgrid[:n, :n].astype("f") / n

    def random(scale):
        a = r.normal(size=(scale, scale))
        return map_coordinates(a, (v * scale, u * scale), mode="grid-wrap")

    sand = random(n)
    large = random(5)
    medium = random(29)
    speck = random(95)
    mix = 0.35 * large + 0.546 * medium + 0.198 * speck + 0.14 * sand

    def store(tag, rgb, z):
        for kind in ("base", "normal"):
            c = rgb
            if kind == "normal":
                dx, dy = np.gradient(-z * n / SPAN[NAMES.index(tag)])
                c = 127.5 + 127.5 * unit(xyz(dy, dx, 1))
            Image.fromarray(np.clip(c, 0, 255).astype("B")).save(
                ROOT / "textures" / f"{tag}_{kind}.jpg", quality=93, subsampling=0
            )

    y = (v + mix * 0.00075) * 25
    x = (u + mix * 0.00056) * 7 + r.uniform(0, 1.1, 25)[np.floor(y).astype(int) % 25]
    mask = np.minimum(0.08 * np.minimum(y % 1, 1 - y % 1), (0.286 * np.minimum(x % 1, 1 - x % 1)))
    edge = np.clip((mask - 0.007) / 0.005, 0, 1)
    brick = r.uniform(0.74, 1.136, (25, 7))[np.floor(y).astype(int) % 25, np.floor(x).astype(int) % 7]
    colors = xyz(206, 129, 86) * brick[..., None]
    mortar = xyz(189, 174, 143)
    rgb = (mortar + (colors - mortar) * edge[..., None]) * (1 + 0.096 * mix + 0.038 * sand)[..., None]
    store("lateres", rgb, 0.005 * edge + 0.00062 * mix + 0.00021 * sand)
    store(
        "stucco",
        V([241, 232, 219]) * (0.90 + 0.06 * mix + 0.031 * sand - 0.18 * (large < -1.75))[..., None],
        0.0014 * mix + 0.00021 * sand,
    )
    x, y = u * 5, v * 4
    rr = np.minimum(x % 1, 1 - x % 1)
    high = np.sqrt(np.maximum(0, 0.12**2 - rr**2))
    roof = 0.34 * high + 0.016 * (y % 1)
    pat = r.uniform(0.74, 1.09, (4, 5))[np.floor(y).astype(int), np.floor(x).astype(int)]
    store(
        "tegula",
        V([206, 103, 67])
        * (pat * (0.9 + 0.043 * sand + 0.07 * mix + 0.53 * high - 0.21 * (y % 1 < 0.029)))[..., None],
        roof + 0.00066 * mix,
    )
    # Worn limestone and coloured aggregate pavement.
    vein = np.abs(np.sin(2 * pi * (u * 2 + v * 3 + 0.017 * medium + 0.32 * large + 0.042 * speck)))
    store(
        "calcite",
        V([250, 245, 238]) * (0.924 - 0.136 * np.exp(-vein * 8) + 0.05 * large + 0.02 * sand)[..., None],
        0.00017 * mix,
    )
    chip = np.clip((speck - 1.13) * 5, 0, 1)
    store(
        "mortar",
        V([203, 142, 102]) * (0.82 + 0.084 * mix + 0.08 * sand + 0.33 * chip)[..., None],
        0.00036 * sand + 0.00045 * chip,
    )


if __name__ == "__main__":
    tiles()
