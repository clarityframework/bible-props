"""All motifs made from periodic height fields in millimetres, with separate albedos."""

from form import ROOT, EXTRA
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import numpy as np


def make(kind, n=1024):
    rng = np.random.default_rng(8561 + kind)
    y, x = np.mgrid[0:n, 0:n] / n

    def band(nx, ny=None):
        if ny is None:
            ny = nx
        r = map_coordinates(
            rng.standard_normal((ny, nx)), [y * ny, x * nx], order=2, mode="grid-wrap"
        )
        return r / r.std()

    fibre = rng.normal(size=x.shape)
    flecks = np.clip(band(120) - 2.24, 0, 1)
    age = band(7)
    if kind == 0:
        # Pores, irregular cells and depressed grain along the junctions.
        sites = rng.uniform(size=(8960, 2))
        d = cKDTree(sites, boxsize=1).query(
            np.stack([(x + 0.001 * band(53)) % 1, (y + 0.0008 * band(48)) % 1], -1), k=2
        )[0]
        seam = np.exp(-1700 * (d[:, :, 1] - d[:, :, 0]))
        scuff = np.maximum(band(37, 13) - 2.17, 0)
        h = (
            0.033 * band(85)
            - 0.113 * seam
            + 0.018 * fibre
            + 0.035 * scuff
            - 0.116 * flecks
        )
        t = (
            0.932
            + 0.065 * band(5)
            + 0.028 * age
            + 0.031 * fibre
            - 0.136 * seam
            + 0.088 * scuff
            - 0.18 * flecks
        )
        tint = [251, 239, 229]
        span = 195
    elif kind == 1:
        # Nonuniform edges in bundles with small, local changes of register.
        q = y + 0.0023 * band(4, 10) + 0.00053 * band(17, 60)
        line = np.cos(q * 2 * np.pi * 112 + 0.55 * band(4, 118))
        gatherings = np.clip(np.cos(2 * np.pi * 13 * q) * 6 - 4.9, 0, 1)
        dirt = np.maximum(0.0, 0.5 * age + 0.39 * band(16, 39) - 0.64)
        h = 0.024 * line + 0.042 * band(7, 191) - 0.063 * gatherings + 0.009 * fibre
        t = (
            0.944
            + 0.036 * line
            + 0.034 * band(12, 202)
            - 0.121 * gatherings
            + 0.022 * fibre
            - 0.136 * dirt
            - 0.156 * flecks
        )
        tint = [250, 244, 233]
        span = 56
    elif kind == 2:
        lines = np.cos(2 * np.pi * (y + 0.00041 * band(5, 44)) * 136)
        chains = np.clip(6 * np.cos(2 * np.pi * x * 6) - 5.13, 0, 1)
        h = 0.0048 * fibre + 0.009 * lines + 0.014 * chains + 0.003 * band(149)
        t = (
            0.977
            + 0.013 * fibre
            + 0.014 * lines
            + 0.009 * age
            + 0.009 * band(14)
            - 0.011 * chains
            - 0.054 * flecks
        )
        tint = [253, 250, 243]
        span = 157
    else:
        a = 2 * np.pi * (x * 182 + 0.127 * band(6, 21))
        b = 2 * np.pi * (y * 166 + 0.088 * band(23, 7))
        weave = np.cos(a) + np.cos(b) + 1.27 * np.sin(0.5 * a) * np.sin(0.5 * b)
        slub = band(182, 7) + band(8, 165)
        h = 0.062 * weave + 0.021 * slub + 0.023 * fibre
        t = (
            0.918
            + 0.037 * weave
            + 0.027 * slub
            + 0.023 * age
            + 0.033 * fibre
            - 0.111 * flecks
        )
        tint = [245, 237, 225]
        span = 236

    def grad(axis):
        return (np.roll(h, 1, axis) - np.roll(h, -1, axis)) * (n / (2 * span))

    vec = np.stack([grad(1) * (0.32 if kind == 1 else 1), grad(0), np.ones_like(x)], -1)
    normal = (vec / np.linalg.norm(vec, axis=-1, keepdims=True) + 1) * 127.5
    for tag, a in [("base", t[:, :, None] * tint), ("normal", normal)]:
        Image.fromarray(a.clip(0, 255).astype("uint8")).save(
            ROOT / "textures" / (EXTRA[kind] + "_" + tag + ".jpg"),
            quality=91,
            subsampling=0,
        )


if __name__ == "__main__":
    for i in range(4):
        make(i)
