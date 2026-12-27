"""Reach from an elbow support and line of sight from flame to real mesh."""

import csv
import itertools
from pathlib import Path
import numpy as np
from mesh import V, X, Y, Z, rz, unit
from rooms import upper, DECK
from setting import figures, fit
from view import pack, trace, number, POWER, SURF

norm = np.linalg.norm


def write(path, fields, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as fp:
        table = csv.writer(fp, lineterminator="\n")
        table.writerow(fields.split())
        for row in rows:
            table.writerow(
                [
                    round(float(t), 6) if isinstance(t, (float, np.floating)) else t
                    for t in row
                ]
            )


def measure(s):
    assert len(s.bays) == 13
    rows = []
    hulls = []
    for j, (p, a, w) in enumerate(s.bays):
        c = fit(p, a)
        rot = rz(a)
        plate = p + rot @ V([-0.047, -0.302, 0.3])
        rim = plate + rot @ V([0, 0.153, 0.153 * 0.169])
        fingers = c["hand"] + rot @ V([-0.021, -0.091, 0])
        d = [
            norm(c[k] - c[m])
            for k, m in [("shoulder", "elbow"), ("elbow", "wrist"), ("wrist", "hand")]
        ]
        assert 0.24 < d[0] < 0.35 and 0.21 < d[1] < 0.32
        assert (
            norm(rim - c["shoulder"]) < sum(d) and norm(fingers[:2] - plate[:2]) < 0.107
        )
        assert 0.01 < fingers[2] - rim[2] < 0.04
        pad = V(
            [
                p + rot @ V([side * (w * 0.5 - 0.018), depth, 0])
                for side in (-1, 1)
                for depth in (0.056, 2.054)
            ]
        )
        hulls.append([pad.min(0), pad.max(0)])
        dist = np.min(
            [
                norm(c["head"] - fit(q, b)["head"])
                for i, (q, b, _) in enumerate(s.bays)
                if i != j
            ]
        )
        assert dist > 0.65
        rows.append(
            [
                j + 1,
                *p[:2],
                np.degrees(a),
                w - 0.036,
                1.998,
                0.3,
                *plate[:2],
                *c["shoulder"],
                *d,
                norm(c["shoulder"] - rim),
                sum(d) - norm(c["shoulder"] - rim),
                norm(fingers - plate),
                dist,
            ]
        )
    gaps = [
        norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1])))
        for a, b in itertools.combinations(hulls, 2)
    ]
    assert min(gaps) > 0.03
    write(
        "reach.csv",
        "station edge_x edge_y angle_deg cloth_w cloth_d table_height plate_x plate_y shoulder_x shoulder_y shoulder_z upper_arm forearm wrist_palm shoulder_rim reserve fingertip_center nearest_head",
        rows,
    )
    print(
        "stations, minimum fabric gap, shortest reach reserve, max fingertip to dish centre:",
        len(rows),
        min(gaps),
        min(i[-3] for i in rows),
        max(i[-2] for i in rows),
    )


def lamps(s):
    f = figures(s)
    geo = pack(s, f)
    picks = []
    rays = []
    for i, (p, a, w) in enumerate(s.bays):
        c = fit(p, a)
        rot = rz(a)
        for key in ("head", "hand"):
            for j, src in enumerate(s.lights):
                center = c[key]
                direction = unit(src - center)
                if key == "head" and direction @ rot[:, 1] >= -0.1:
                    continue
                if key == "hand" and direction[2] <= 0:
                    continue
                picks.append((i, key, j, src, center, rot))
                rays.append((src - 0.019 * direction, center))
    lookup = np.repeat(
        [m.node for m in s.parts + f.parts], [len(m.f) for m in s.parts + f.parts]
    )
    out = trace(geo, rays)
    points = {}
    for entry, (d, tri) in zip(picks, out):
        i, key, j, src, center, rot = entry
        if tri < 0 or lookup[int(tri)] != "scale-" + str(i + 1):
            continue
        mat = list(SURF)[int(geo[0][geo[1][int(tri), 0], 6])]
        if mat not in ["skin", "blond"]:
            continue
        v = unit(src - center)
        q = src - v * (d + 0.019)
        off = (q - center) @ rot
        if key == "head" and (off[1] > -0.022 or norm(off) > 0.14):
            continue
        if key == "hand" and (off[2] <= 0 or norm(off) > 0.079):
            continue
        points.setdefault((i, key), []).append((d + 0.019, j + 1, q, v))
    rows = []
    for phase in ("start", "late", "last"):
        n = number(len(s.lights), phase)
        count = 0
        for i in range(13):
            for key in ("head", "hand"):
                options = [
                    item
                    for item in points.get((i, key), [])
                    if item[1] <= n and item[0] ** 2 < 47
                ]
                if not options:
                    rows.append([phase, i + 1, key, 0, "occluded"] + [""] * 11)
                    continue
                dist, num, q, v = min(options, key=lambda x: x[0])
                count += 1
                src = s.lights[num - 1]
                assert norm(q + v * dist - src) < 1e-5
                rows.append(
                    [
                        phase,
                        i + 1,
                        key,
                        len(options),
                        num,
                        *src,
                        *q,
                        *v,
                        dist,
                        POWER[phase] * (1 - dist * dist / 47) / (dist * dist + 0.048),
                    ]
                )
        print(phase, n, count, "clear out of 26")
        if phase == "start" and count != 26:
            print([r[:3] for r in rows if r[3] == 0])
        if phase == "start":
            assert count == 26
    write(
        "lighting.csv",
        "phase station sample visible nearest_wick wick_x wick_y wick_z hit_x hit_y hit_z dir_x dir_y dir_z distance relative_incident",
        rows,
    )


if __name__ == "__main__":
    s = upper()
    measure(s)
    lamps(s)
