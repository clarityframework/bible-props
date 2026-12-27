"""Measure support, load clearance, scale and plot separation from generated data."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np

from build import table
from buildings import EXAMPLES, KINDS, PLACES, make
from export import GLB
from mesh import V
from town import height_grid, town


def overlap(a, b):
    for q in (a, b):
        for axis in [q[1] - q[0], q[3] - q[0]]:
            if max(a @ axis) < min(b @ axis) or min(a @ axis) > max(b @ axis):
                return False
    return True


def gates(s):
    # Broad-phase bounds then triangle bounds, so the void below a
    # continuous rock vault is not mistaken for a rock face.
    lo = V([p.p.min(0) for p in s.parts])
    hi = V([p.p.max(0) for p in s.parts])
    if not np.isfinite(lo).all() or not np.isfinite(hi).all():
        raise ValueError("Non-finite bounds")

    def obstacles(a, b):
        candidates = np.where(((hi > a) & (lo < b)).all(axis=1))[0]
        found = []
        for i in candidates:
            part = s.parts[i]
            tri = part.p[part.f]
            if ((tri.max(axis=1) > a) & (tri.min(axis=1) < b)).all(axis=1).any():
                found.append(i)
        return found

    doors = []
    for along, c, y, z, sill, w, head, d in s.openings:
        if sill > 0:
            continue
        if w < 0.64 or head < 1.7:
            raise ValueError("Insufficient clearance")
        a = V([c - 0.261, y - d / 2 - 0.037, z + 0.004])
        b = V([c + 0.261, y + d / 2 + 0.037, z + 1.704])
        if along:
            a = a[[1, 0, 2]]
            b = b[[1, 0, 2]]
        hit = obstacles(a, b)
        if len(hit):
            i = hit[0]
            raise ValueError(
                (
                    s.root,
                    "Obstructed",
                    s.parts[i].node,
                    s.parts[i].mat,
                    lo[i],
                    hi[i],
                    a,
                    b,
                )
            )
        doors.append((w, head))
    for rec in s.walks:
        if rec[0] == "stairs":
            _, x, y, z, count, rise, going, width = rec
            if not (0.10 <= rise <= 0.229 and going >= 0.25 and width >= 0.72):
                raise ValueError("Stair dimensions")
            for j in range(count):
                a = V([x - 0.237, y + (j + 0.28) * going, z + (j + 1) * rise + 0.005])
                b = V([x + 0.237, y + (j + 0.72) * going, z + (j + 1) * rise + 1.705])
                hit = obstacles(a, b)
                if len(hit):
                    i = hit[0]
                    raise ValueError(
                        (
                            s.root,
                            "Stair obstruction",
                            s.parts[i].node,
                            lo[i],
                            hi[i],
                            a,
                            b,
                        )
                    )
    return doors


def district():
    s = town()
    if (
        len(s.lots) != 100
        or len(set((round(it[9], 5), round(it[10], 5)) for it in s.lots)) != 100
    ):
        raise ValueError("Duplicate dimensions")
    for i, a in enumerate(s.corners):
        for j, b in enumerate(s.corners[:i]):
            if overlap(a, b):
                raise ValueError(("Plot collision", i, j))
    if not np.isclose(
        height_grid(np.array([[0.0, 1.0], [2.0, 3.0]]), 2.0)(
            np.array(0.0), np.array(0.0)
        ),
        1.5,
    ):
        raise ValueError("Height grid interpolation")
    return len(s.lots)


def verify(path):
    data = path.read_bytes()
    magic, v, n, j, k = struct.unpack_from("<4s4I", data)
    if (magic, v, n, k) != (b"glTF", 2, len(data), 0x4E4F534A) or n > 45_000_000:
        raise ValueError("Header or length")
    doc = json.loads(data[20 : 20 + j])
    if "uri" in doc["buffers"][0] or any("uri" in im for im in doc["images"]):
        raise ValueError("External data")
    return len(data), len(doc["meshes"]), hashlib.sha256(data).hexdigest()


def inspect_examples(test_repeat):
    for name, args in EXAMPLES.items():
        s = make(*args)
        doors = gates(s)
        if not doors or not s.drains:
            raise ValueError(name)
        path = Path(__file__).with_name("assets") / (name + ".glb")
        size, n, checksum = verify(path)
        if test_repeat:
            other = GLB(s)
            # Compare the complete binary chunk, including maps and tangents.
            raw = path.read_bytes()
            if raw[28 + struct.unpack_from("<I", raw, 12)[0] :] != other.data:
                raise ValueError("Non-repeatable " + name)
        yield (
            name,
            size,
            n,
            len(doors),
            min(q[0] for q in doors),
            min(q[1] for q in doors),
            len(s.drains),
            len(s.places),
            checksum,
        )


def sweep():
    for k in KINDS:
        gates(make(k))
    for where in PLACES:
        for rooms in (1, 4, 8):
            for lod in ("near", "normal", "far"):
                s = make(
                    "house",
                    where,
                    rooms=rooms,
                    rich=0.94 if rooms == 4 else 0.16,
                    lod=lod,
                )
                gates(s)
                if len(s.places) != rooms * 2:
                    raise ValueError("Room count")
    for kind in ("inn", "insula"):
        for n in range(1, 9):
            s = make(kind, rooms=n)
            gates(s)
            if len(s.places) != n * 2:
                raise ValueError("Storey count")
    for invalid in (dict(age=2), dict(rooms=0), dict(rich=-1), dict(seed=-1)):
        try:
            make(**invalid)
        except ValueError:
            continue
        raise ValueError("Accepted invalid input")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", type=Path)
    parser.add_argument("--full", action="store_true")
    a = parser.parse_args()
    rows = list(inspect_examples(a.full))
    if a.write:
        table(
            a.write,
            "example bytes meshes doors min_width_m min_head_m drains places sha256",
            rows,
        )
    print(
        "Examples",
        len(rows),
        "doorways",
        sum(r[3] for r in rows),
        "unique lots",
        district(),
    )
    if a.full:
        sweep()
        print("Parameter sweep passed")
