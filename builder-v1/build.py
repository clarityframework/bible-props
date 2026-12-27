"""Generate one building, civic work, or hilly district and placement tables."""

import argparse
import csv
from pathlib import Path

import numpy as np

from buildings import EXAMPLES, KINDS, PLACES, make
from export import GLB
from town import elevation, height_grid, town


def table(path, headers, rows):
    with path.open("x", encoding="utf8", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(headers.split())
        for row in rows:
            out.writerow(
                [
                    round(float(a), 6) if isinstance(a, (float, np.floating)) else a
                    for a in row
                ]
            )


def save(model, path):
    # The component may be opened without any of its placement tables.
    paths = [
        path,
        path.with_suffix(".places.csv"),
        path.with_suffix(".openings.csv"),
        path.with_suffix(".drains.csv"),
    ]
    if hasattr(model, "lots"):
        paths.append(path.with_suffix(".lots.csv"))
    if path.suffix.lower() != ".glb" or any(f.exists() for f in paths):
        raise ValueError("Use a new .glb name and an empty output stem")
    path.parent.mkdir(parents=True, exist_ok=True)
    GLB(model).write(path)
    table(paths[1], "role x_m y_m z_m width_m depth_m yaw_deg", model.places)
    if hasattr(model, "entries"):
        table(
            paths[2],
            "lot x_m y_m z_m yaw_deg sill_m width_m head_m depth_m",
            model.entries,
        )
    else:
        table(
            paths[2],
            "along_y centre_m axis_m floor_m sill_m width_m head_m depth_m",
            model.openings,
        )
    table(paths[3], "x_m y_m z_m", model.drains)
    if hasattr(model, "lots"):
        table(
            paths[4],
            "lot seed type rooms x_m y_m z_m cos_yaw sin_yaw width_m depth_m rich",
            model.lots,
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=[*KINDS, "town", "examples"])
    p.add_argument("output", type=Path)
    p.add_argument("--where", choices=PLACES)
    p.add_argument("--when", type=int)
    p.add_argument("--rooms", type=int, default=4)
    p.add_argument("--rich", type=float, default=0.3)
    p.add_argument("--age", type=float, default=0.5)
    p.add_argument("--seed", type=int, default=8)
    p.add_argument("--lod", choices=["near", "normal", "far"])
    p.add_argument("--count", type=int, default=100)
    p.add_argument("--heights", type=Path)
    p.add_argument("--pitch", type=float, default=10.0)
    a = p.parse_args()
    where = a.where or {
        "insula": "rome",
        "church": "byzantium",
        "cloister": "byzantium",
        "aqueduct": "rome",
        "palace": "persia",
    }.get(a.kind, "jerusalem")
    when = (
        a.when
        if a.when is not None
        else {"byzantium": 650, "babylon": -560, "persia": -460, "rome": 76}.get(
            where, 30
        )
    )
    try:
        if a.kind == "examples":
            for k, params in EXAMPLES.items():
                save(make(*params, lod=a.lod or "normal"), a.output / (k + ".glb"))
        elif a.kind == "town":
            if a.lod not in (None, "far"):
                raise ValueError("Town uses the far mesh")
            terrain = (
                height_grid(np.loadtxt(a.heights, delimiter=","), a.pitch)
                if a.heights
                else elevation
            )
            save(town(where, when, a.rich, a.age, a.seed, a.count, terrain), a.output)
        else:
            if a.heights:
                raise ValueError("A height field is for town only")
            save(
                make(
                    a.kind,
                    where,
                    when,
                    a.rooms,
                    a.rich,
                    a.age,
                    a.seed,
                    a.lod or "normal",
                ),
                a.output,
            )
    except (ValueError, OSError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
