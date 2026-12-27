"""Render a local assembled GLB and placement table, without the source releases."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from mesh import Scene
from parts import ROOT, UP, load_glb
from preview import draw


def stage(name="road", folder=ROOT / "models"):
    row = json.loads((folder / (name + ".json")).read_text())
    path = folder / row["model"]
    if path.parent != folder or not path.is_file() or path.stat().st_size > 30_000_000:
        raise ValueError(path)
    light = row["light"]
    sc = Scene(**row["camera"], sun=light["sun"], light=light["preset"])
    sc.lamps = light["lamps"]
    tracks = {}
    p = load_glb(path, name, tracks=tracks)
    for n, d in tracks.items():
        sc.parts[n] = p.split(n)
        sc.motion[n] = (
            np.arange(121) / 24,
            d["translation"] @ UP.T,
            UP @ Rotation.from_quat(d["rotation"]).as_matrix() @ UP.T,
            d["scale"][:, [0, 2, 1]],
        )
    if tracks:
        # Keep vertex buffers in place and remove just the moving triangles from the static draw list.
        keep = np.ones(len(p.f), bool)
        base = {}
        k = 0
        for n, (i, j) in p.nodes.items():
            if n in tracks:
                keep[i:j] = False
            else:
                base[n] = (k, k + j - i)
                k += j - i
        p.nodes = base
        p.f = p.f[keep]
    sc.parts[name] = p
    sc.at(0)
    sc.people = row["people"]
    sc.layout = row["parts"]
    sc.feet = row["feet"]
    return sc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "name", choices=["road", "quay", "storm", "shore", "forum", "room"]
    )
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--frame", type=int, choices=range(121), metavar="0..120", default=0
    )
    parser.add_argument("--clip", action="store_true")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--aa", type=int, default=7)
    parser.add_argument("--ao", type=int, default=8)
    args = parser.parse_args()
    t = time.perf_counter()
    scene = stage(args.name)
    print("open", round(time.perf_counter() - t, 3), flush=True)
    if args.clip:
        if not scene.motion:
            raise ValueError("Choose shore or forum for a clip")
        args.out.mkdir(exist_ok=True, parents=True)
    for k in range(120) if args.clip else [args.frame]:
        scene.at(k)
        image, _ = draw(scene, args.width, args.aa, args.ao)
        if args.clip:
            image.save(args.out / f"{k:03}.png", compress_level=1)
        else:
            image.save(args.out, quality=96, subsampling=0)
        if k % 24 == 0:
            print(k, round(time.perf_counter() - t, 3), flush=True)
    print("total", round(time.perf_counter() - t, 3))
