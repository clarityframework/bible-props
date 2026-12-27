"""Measure the actual soles and the local cloth surface above each box seat."""

from collections import Counter

import numpy as np

from frame import local, spin
from read import load


def measure():
    seats = 0
    largest = 0
    soles = 0
    counts = Counter()
    for row in load()["scenes"]:
        for shot in row["variants"]:
            objects = {o["id"]: o for o in shot["objects"]}
            for o in objects.values():
                if "pose" not in o:
                    continue
                counts[o["pose"]] += 1
                v, f = local(o)
                shoe = v[f[f[:, 3] == 11, :3].ravel(), :3]
                foot = (shoe - o["at"]) @ spin(o["yaw_deg"])
                for side in [-1, 1]:
                    sole = foot[foot[:, 0] * side > 0, 2]
                    if not len(sole) or abs(sole.min()) > 0.01:
                        raise ValueError((shot["id"], o["id"], "foot"))
                    soles += 1
                if o["pose"] != "sit":
                    continue
                seat = objects[o["seat_id"]]
                u = (v[np.unique(f[f[:, 3] == 10, :3]), :3] - seat["at"]) @ spin(
                    seat["yaw_deg"]
                )
                w, d, h = seat["size_m"]
                lower = u[(abs(u[:, 0]) <= w / 2) & (abs(u[:, 1]) <= d / 2), 2]
                gap = lower.min() - h
                if not -1e-5 <= gap < 0.001:
                    raise ValueError((shot["id"], o["id"], gap))
                largest = max(largest, gap)
                seats += 1
    print(
        counts,
        soles,
        "soles",
        seats,
        "seats, max cloth-seat separation (mm)",
        round(largest * 1000, 4),
    )
    assert seats == 345 and soles == 920


if __name__ == "__main__":
    measure()
