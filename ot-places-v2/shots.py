"""Same camera definitions for both builds. Distances in site units."""

from pathlib import Path
import sys
from view import draw, pack
from build import build, save

PAIRS = {
    "susa": ("pair", "head"),
    "babylon": ("aurochs", "lion", "dragon", "glance", "outside"),
    "tent": ("kneel", "curtain", "weave"),
    "temple": ("support", "sea", "outside", "inside"),
    "egypt1450": ("words", "columns", "left", "rear"),
    "egypt1250": ("columns",),
}


def add_views(s):
    if s.root == "susa":
        s.at("pair", (7.171, -22.14, 18.07), (4.842, -14.203, 18.52), 55, 4.622)
        s.at("head", (10.31, -18.88, 19.27), (6.625, -14.24, 19.04), 43, 4.622)
    if s.root == "tent":
        s.at("kneel", (0.512, 21.31, 2.45), (0, 25, 2.29), 48, 1.85)
        s.at("curtain", (2.041, 14.773, 7.36), (2.49, 19.72, 7.77), 64, 1.845)
    if s.root == "temple":
        s.at("support", (-12.3, -36.53, 1.82), (-14, -29.7, 1.52), 60)
    if s.root == "babylon":
        s.at("aurochs", (8.52, -4.28, 2.24), (9.12, -0.17, 2.075), 57)
        s.at("glance", (2.44, -2.06, 8.33), (5.42, -0.17, 7.92), 69)
        s.at("lion", (8.52, -4.28, 5.085), (9.12, -0.181, 4.926), 56)
        s.at("dragon", (16.18, -3.29, 2.25), (16.68, 1.21, 2.05), 56)
    if s.root.startswith("egypt"):
        s.at("columns", (5.08, -5.9, 4.05), (6.424, -2.4, 3.824), 99, 1.17)
        s.at("words", (4.56, -5.33, 4.12), (4.19, -2.41, 3.829), 83, 1.17)
        s.at("left", (-4.97, -5.89, 4.42), (-6.402, -2.4, 3.824), 101, 1.17)
        s.at("rear", (-0.99, 18.69, 5.94), (0, 23.869, 5.61), 75, 1.17)
    return s


def plates(variant, width=1920, select=(), hours=(0,), aa=2, rays=4):
    folder = Path("work") / variant
    folder.mkdir(parents=True, exist_ok=True)
    for scene, picks in PAIRS.items():
        selected = [p for p in picks if not select or scene in select or p in select]
        if not selected:
            continue
        s = build(scene, revision=1 if variant == "base" else 2)
        geo = pack(s)
        for cam in selected:
            for h in hours:
                path = folder / (
                    scene + "_" + cam + ["", "_evening", "_night"][h] + ".jpg"
                )
                img, t = draw(geo, s.shots[cam], h, width, aa, rays, s.lights)
                save(img, path)
                print(path, round(t, 2), flush=True)


if __name__ == "__main__":
    plates(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
