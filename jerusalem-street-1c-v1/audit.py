"""Independent checks on each exported district, the marked routes and slots."""

import csv
import hashlib
import json
import struct
import tempfile
import numpy as np
from build import BASE, GLB, NAMES, build, materials, tables, write_csv, path_frame
from view import TIMES, direction


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def shape_key(a):
    p = np.vstack(a)
    v = np.round((p - p.min(0)) * 1000).astype("<i4")
    return hashlib.sha256(v.tobytes()).digest()


def survey(s):
    solids = {}
    for p in s.parts:
        solids.setdefault(p.node, []).append(p)
    figure = np.concatenate([p.p for p in solids["scale-1700mm"]])
    height = float(np.ptp(figure[:, 2]))
    require(abs(height - 1.7) < 0.0001, "scale")
    require(
        len(s.slots) > 0 and all(np.isfinite(r[1:]).all() for r in s.slots),
        "standing positions",
    )
    require(sum(n.startswith("Window-") for n in solids) == len(s.lights), "windows")
    require(sum(n.startswith("Wick-") for n in solids) == len(s.lights), "lights")
    for j, light in enumerate(s.lights, 1):
        wick = solids["Wick-%03d" % j][0].p.mean(0)
        require(np.linalg.norm(light - wick) < 0.16, "detached lamp")
    a = set()
    b = set()
    widths = []
    for row in s.parcels:
        tag, detail = row[:2]
        require(1.8 <= row[15] <= 2.0, "door clearance")
        a.add(tuple(round(float(x), 3) for x in row[6:12]))
        panes = [
            p.p
            for p in solids[tag]
            if p.mat in ("wallrock", "ashlar", "curtain", "arch", "coping", "stone")
        ]
        require(panes, tag)
        b.add(shape_key(panes))
    if s.parcels:
        require(
            len(s.parcels) > 20 and len(a) == len(b) == len(s.parcels), "repeated house"
        )
    if s.root in ("street", "lane"):
        limits = (4, 8) if s.root == "street" else (2, 3)
        # Measure wall plane separation at all overlaps.
        for i in s.parcels[:14]:
            for j in s.parcels[14:]:
                if abs(i[3] - j[3]) < 0.5 * (i[6] + j[6]):
                    widths.append(j[2] - i[2])
        require(
            min(widths) >= limits[0] and max(widths) <= limits[1], "wall separation"
        )
        # Check the entire central stretch, conservative axis aligned part boxes.
        start, end = s.routes["toward-gate"]
        require(abs(np.linalg.norm(start - end) - 20) < 0.001, "route length")
        for part in s.parts:
            if part.node.startswith(("Home-", "Wick-", "Window-", "ties")):
                lo = part.p.min(0)
                hi = part.p.max(0)
                if hi[1] < start[1] or lo[1] > end[1] or hi[2] < 0.11 or lo[2] > 1.87:
                    continue
                require(lo[0] > 0.22 or hi[0] < -0.22, ("route", part.node, lo, hi))
        require(set(row[16] for row in s.parcels) == set(range(6)), "doorstep details")
        require(s.counts["flags"] > 800, "paving")
    if s.root in ("street", "outside"):
        gate = np.vstack([p.p for p in solids["Gate-substitute"]])
        require(abs(gate[:, 2].max() - 10.13) < 0.002, "gate elevation")
        near = gate[(abs(gate[:, 0]) < 3.0) & (gate[:, 2] > 4.2)]
        require(abs(near[:, 2] - 5.66).min() < 0.01, "arch")
    return [
        s.root,
        len(a),
        len(b),
        len(s.lights),
        len(s.slots),
        height,
        min(widths, default=""),
        max(widths, default=""),
        min((r[15] for r in s.parcels), default=""),
        max((r[15] for r in s.parcels), default=""),
    ]


def inspect(s, tmp):
    f = BASE / "assets" / (s.root + ".glb")
    b = f.read_bytes()
    magic, ver, total, n, mode = struct.unpack_from("<4s4I", b)
    require(
        magic == b"glTF"
        and ver == 2
        and total == len(b) <= 45000000
        and mode == 0x4E4F534A,
        f,
    )
    g = json.loads(b[20 : 20 + n])
    require(
        all("uri" not in r for r in g["images"] + g["buffers"]), "external resource"
    )
    for img in g["images"]:
        q = g["bufferViews"][img["bufferView"]]
        p = 28 + n + q["byteOffset"]
        file = BASE / "maps" / (img["name"] + ".png")
        require(b[p : p + q["byteLength"]] == file.read_bytes(), file)
    GLB(s).write(tmp / f.name)
    require(b == (tmp / f.name).read_bytes(), f)
    tables(s, tmp)
    for tab in tmp.glob(s.root + "-*.csv"):
        require(tab.read_bytes() == (BASE / "layout" / tab.name).read_bytes(), tab)
    return [len(g["nodes"]), len(b), hashlib.sha256(b).hexdigest()]


def main(record=False):
    rows = []
    with tempfile.TemporaryDirectory(dir=BASE) as t:
        tmp = BASE / t
        materials(tmp)
        for p in tmp.glob("*.png"):
            require(p.read_bytes() == (BASE / "maps" / p.name).read_bytes(), p)
        for key in NAMES:
            s = build(key)
            rows.append(survey(s) + inspect(s, tmp))
            print(rows[-1][:-1], flush=True)
        for key, settings in TIMES.items():
            v = direction(key)
            require(abs(np.degrees(np.arcsin(v[2])) - settings[0]) < 0.0001, key)
            require(abs(np.linalg.norm(v) - 1.0) < 1.0e-7, key)
        eyes = np.vstack([path_frame(i)[0] for i in range(96)])
        require(
            abs(np.ptp(eyes[:, 1]) - 5.2) < 1.0e-5 and np.diff(eyes[:, 1]).min() > 0,
            "walk speed",
        )
        require(
            np.max(np.linalg.norm(np.diff(eyes, axis=0), axis=1)) < 0.061, "camera jump"
        )
        name = "checks.csv"
        write_csv(
            tmp / name,
            "district houses stone_patterns lamps positions scale_m width_min width_max door_min door_max nodes bytes sha256",
            rows,
        )
        if record:
            with (BASE / name).open("xb") as f:
                f.write((tmp / name).read_bytes())
        require((tmp / name).read_bytes() == (BASE / name).read_bytes(), name)
    print(
        "Geometry, tables, maps, light directions, camera and exported bytes verified."
    )


if __name__ == "__main__":
    main()
