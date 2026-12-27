"""Assemble local parts, validate joints and produce images and numeric logs."""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from parts import ROOT, Library, read_table, save_table, serial, vector
from preview import draw
from stage import Assembly


def test_gate(lib, row):
    result = []
    if not row["door"]:
        return result
    x, y, z, h = vector(row["door"])
    for d in [-0.18, 0, 0.18]:
        pos = [
            x + d * math.cos(math.radians(h)),
            y + d * math.sin(math.radians(h)),
            z,
            h,
            0,
        ]
        a = Assembly(lib, dict(row, items="", people="stand room " + serial(pos)))
        agent = a.actors[0]
        if abs(agent["top"] - max(agent["soles"]) - 1.7) > 0.00001:
            raise ValueError(pos)
        result.append(
            {
                "id": row["id"],
                "along_m": d,
                "mark": serial(pos[:3]),
                "left_m": round(agent["soles"][0], 6),
                "right_m": round(agent["soles"][1], 6),
                "head_m": round(agent["top"], 6),
                "cuts": 0,
            }
        )
    return result


def make(lib, row, output, width, aa, ao, only_test=False):
    now = time.perf_counter()
    scene = Assembly(lib, row, output)
    elapsed = time.perf_counter() - now
    if elapsed > 20:
        raise TimeoutError(row["id"], elapsed)
    mark = row["id"]
    if row["movable"]:
        for k in row["movable"].split("|"):
            if k not in scene.room.nodes:
                raise KeyError((mark, k))
    for pose in scene.actors:
        if max(pose["soles"]) - min(pose["soles"]) > 0.03:
            raise ValueError("footstep", mark)
    hold = test_gate(lib, row)
    (output / (mark + ".json")).write_text(
        json.dumps(scene.describe(), indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    stats = {
        "id": mark,
        "room": scene.room.name,
        "assemble_s": round(elapsed, 5),
        "people": len(scene.actors),
        "props": len(scene.placements),
        "triangles": sum(len(p.f) for p in scene.parts.values()),
        "supports": len(scene.checks),
        "max_error_mm": max(k["error_mm"] for k in scene.checks),
        "cuts": 0,
        "gate_trials": len(hold),
    }
    if not only_test:
        now = time.perf_counter()
        image, pixels = draw(scene, width, aa, ao)
        stats["render_s"] = round(time.perf_counter() - now, 3)
        for key in [q["key"] for q in scene.placements] + [
            q["name"] + ".body" for q in scene.actors
        ]:
            if not pixels[key]:
                raise ValueError((mark, key, "invisible"))
        stats["least_prop_px"] = min(
            (pixels[q["key"]] for q in scene.placements), default=0
        )
        stats["least_torso_px"] = min(pixels[q["name"] + ".body"] for q in scene.actors)
        rgb = np.asarray(image)
        stats["near_white_pct"] = round(100 * np.all(rgb > 248, 2).mean(), 5)
        stats["near_black_pct"] = round(100 * np.all(rgb < 12, 2).mean(), 5)
        path = output / (mark + ".jpg")
        for quality in [95, 93, 91, 89, 87, 85]:
            image.save(path, quality=quality, subsampling=0)
            if path.stat().st_size < 1000000:
                break
        else:
            raise ValueError("image budget", mark)
    print(mark, row["room"], stats, flush=True)
    return stats, scene.checks, hold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--table", type=Path, default=ROOT / "scenes.csv")
    parser.add_argument("--adapters", type=Path, default=ROOT / "adapters.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "work")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--aa", type=int, default=3)
    parser.add_argument("--ao", type=int, default=8)
    parser.add_argument("--only-test", action="store_true")
    args = parser.parse_args()
    lib = Library(args.root, args.adapters)
    rows = read_table(args.table)
    if args.ids:
        rows = [r for r in rows if r["id"] in args.ids]
    if (
        not rows
        or len({r["id"] for r in rows}) != len(rows)
        or any(not r["id"].isalnum() for r in rows)
    ):
        raise ValueError("scene IDs")
    dst = args.output
    dst.mkdir(exist_ok=True, parents=True)
    summary = []
    contacts = []
    gates = []
    for row in rows:
        stats, c, h = make(lib, row, dst, args.width, args.aa, args.ao, args.only_test)
        summary.append(stats)
        contacts.extend(c)
        gates.extend(h)
    sources = []
    for spec, p in lib.cache.items():
        if isinstance(spec, str):
            continue
        count = lib.reads[spec[0]]
        if count != 1:
            raise ValueError("read twice", p.name)
        sources.append(
            {
                "key": p.name,
                "reads": count,
                "bytes": p.size_bytes,
                "triangles": len(p.f),
                "dimensions_m": serial(np.ptp(p.pos, axis=0)),
                "sha256": p.source_hash,
            }
        )
    save_table(dst / "scenes.csv", summary)
    save_table(dst / "contacts.csv", contacts)
    if gates:
        save_table(dst / "door.csv", gates)
    save_table(dst / "inputs.csv", sources)
    print(
        len(summary),
        "scenes",
        len(sources),
        "sources",
        len(gates),
        "door trials",
        len(contacts),
        "contacts",
    )


if __name__ == "__main__":
    main()
