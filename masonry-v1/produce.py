"""Build and audit each unlit GLB, without an image renderer."""

from recipes import configs, names, replace
from wall import export, resolution
from surfaces import bake, root
import sys, json


def run(key):
    c = configs[key]
    for lod in ("near", "far"):
        spec = replace(c, lod=lod)
        name = key + ("_far" if lod == "far" else "")
        data = bake(spec, resolution(spec))
        print(name, export(spec, root / "models" / (name + ".glb"), data), flush=True)
        if lod == "near":
            import numpy as np

            np.savez_compressed(root / "work" / (key + ".npz"), labels=data[3], cover=data[4])
        del data


if __name__ == "__main__":
    for key in sys.argv[1:] or names:
        run(key)
