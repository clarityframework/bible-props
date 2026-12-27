"""Rebuild the six stages using local releases."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
from numpy import cos, pi, sin

from figures import figure
from glbout import export
from mesh import A, Form, Scene, X, Y, Z, strip, thicken, yaw
from parts import ROOT, load_glb
from preview import draw

names = ["road", "quay", "storm", "shore", "forum", "room"]


def water(s, storm=False, back=-3, calm=False):
    m = Form("water", 0.16)
    n = 222
    y, x = (
        np.mgrid[-70 : back : complex(n), -115 : 115 : complex(n)]
        if not storm
        else np.mgrid[-92 : 133 : complex(n), -113 : 113 : complex(n)]
    )
    z = (0.015 if calm else 1 if storm else 0.082) * (
        1.36 * sin(0.43 * y + 0.16 * x + 0.2 * sin(x))
        + 0.71 * cos(y * 0.76 - 0.14 * x)
        + 0.49 * sin(1.56 * y + 0.43 * x)
        + 0.213 * sin(2 * y - 1.31 * x)
    )
    c = A([0.016, 0.071, 0.084]) * (1 + 0.27 * abs(z[:, :, None]))
    m.add(np.stack([x, y, z], 2), strip(n, n, False), c)
    s.put("water", m)


def coast(s):
    m = Form("gravel")
    n = 95
    y, x = np.mgrid[-48 : 3 : complex(n), -30 : 30 : complex(n)]
    z = (
        0.23
        + 0.07 * np.minimum(-y + 1.8, 0)
        - 0.20 * np.maximum(y - 1.654, 0)
        + 0.07 * np.maximum(-y - 2, 0) ** 1.25
        + 0.038 * sin(x * 2.3) * sin(y * 2.1) * (abs(y) > 2)
    )
    val = 0.147 + 0.031 * sin(x * 3 + y * 2) + 0.032 * cos(y * 6.5)
    m.add(
        np.stack([x, y, z], 2),
        strip(n, n, False),
        A([1, 0.791, 0.635]) * val[:, :, None],
    )
    # Extend beach into the surf and a distant low headland
    sand = s.put("gravel", m)
    thicken(sand, {"gravel"}, 0.285, True)
    shingle = Form("stone")
    rng = np.random.default_rng(420)
    for i in range(738):
        x0, y0 = rng.uniform([-5.8, -1.39], [5.8, 1.37])
        radius = rng.uniform(0.012, 0.073)
        if x0 * x0 + y0 * y0 < 0.43 or any(
            abs(x0 - x) < 0.32 and abs(y0 - y) < 0.32
            for x, y in [(-1.35, -0.2), (-0.3, 1.36), (1.33, 0.56), (-2.918, 0.674)]
        ):
            continue
        level = (
            0.23
            + 0.07 * min(-y0 + 1.8, 0)
            - 0.20 * max(y0 - 1.654, 0)
            + 0.07 * max(-y0 - 2, 0) ** 1.25
        )
        shingle.oval(
            [x0, y0, level - 0.003],
            A([1, 0.76, 0.63]) * radius,
            A([0.211, 0.159, 0.109]) * rng.uniform(0.14, 1.43),
            7,
            4,
            yaw(rng.uniform(0, 180)),
        )
    s.put("shingle", shingle)
    for side in [-1, 1]:
        rock = Form("cliff")
        for i in range(38):
            x, y = rng.uniform([3.985, 2.81], [18, 19])
            rock.oval(
                [x * side, y, -0.81],
                rng.uniform([1.32, 1.05, 1.216], [3.574, 3.61, 1.46 + x * 0.165]),
                A([0.151, 0.135, 0.12]) * rng.uniform(0.45, 1.2),
                12,
                11,
                yaw(rng.uniform(0, 180)),
            )
        for v in rock.v:
            xx, yy, zz = v[:, :3].T
            v[:, 2] += 0.142 * sin(xx * 6.4 + yy * 5.7) + 0.153 * cos(
                yy * 9.1 + zz * 1.84
            )
            v[:, 8:11] *= 0.88 + 0.286 * sin(zz[:, None] * 8.94 + yy[:, None] * 1.31)
        s.put("cliff" + str(side), rock)
    sea = Form("water", 0.18)
    n = 195
    y, x = np.mgrid[1.89 : 198 : complex(n), -235 : 134 : complex(n)]
    z = 0.137 * sin(y * 2.7 + x * 0.29) + 0.031 * sin(x * 2.2 - y * 0.713)
    sea.add(np.stack([x, y, z], 2), strip(n, n, False), [0.033, 0.084, 0.097])
    s.put("water", sea)
    return sand


def heat(s):
    hearth = Form("ash")
    for i in range(13):
        a = i * pi * 2 / 13
        hearth.oval(
            [0.446 * cos(a), 0.446 * sin(a), 0.288],
            [0.115, 0.089, 0.072],
            [0.083, 0.059, 0.035],
            9,
            6,
        )
    for i in range(7):
        a = i * pi / 3.5
        hearth.rod(
            A([0.347 * cos(a), 0.347 * sin(a), 0.268]),
            A([-0.081 * cos(a), -0.081 * sin(a), 0.44]),
            0.042,
            [0.074, 0.033, 0.014],
            8,
            0.025,
        )
    s.put("driftwood", hearth)
    embers = Form("fire", 1, 0.91)
    rng = np.random.default_rng(903)
    for i in range(55):
        x, y = rng.uniform(-0.235, 0.235, 2)
        embers.oval(
            [x, y, 0.255],
            rng.uniform(0.027, 0.058, 3),
            [rng.uniform(0.36, 0.86), rng.uniform(0.032, 0.121), 0.006],
            7,
            4,
        )
    s.put("embers", embers)
    for i in range(18):
        a = i * pi * 2 / 18
        h = 0.094 + 0.041 * ((i * 5) % 9)
        base = A([0.148 * cos(a), 0.148 * sin(a), 0.306])
        m = Form("flame", 1, 2.531)
        t = np.arange(12) * 2 * pi / 12
        uv = np.stack([cos(t), sin(t), t * 0], 1)
        k = np.linspace(0, 1, 9)
        m.rings(
            A(
                [
                    base
                    + Z * h * u
                    + X * (0.031 * sin(u * 9 + a) + 0.068 * u * u)
                    + uv * (0.004 + 0.046 * (1 - u) ** 0.92)
                    for u in k
                ]
            ),
            np.repeat(
                A([[0.98, 0.63 * (1 - u) ** 2 + 0.047, 0.018] for u in k]),
                len(t),
                axis=0,
            ),
        )
        name = f"flame{i}"
        s.put(name, m)
        s.animate(
            name,
            base,
            lambda t, i=i, a=a: 10 * sin((3 + i % 3) * t + a),
            "y",
            lambda t, i=i, a=a: (
                1 + 0.235 * sin(4.29 * t + a) + 0.16 * sin(7.61 * t + i)
            ),
        )
    s.lamps = [[0.083, -0.04, 0.701], [-0.103, 0.054, 0.632]]


def build(root, name):
    seq = names.index(name)

    def original(n, omit=()):
        source = (
            next(root.glob("*/models/" + n + ".glb"))
            if n != "via"
            else root / "journeys-v2/assets/via.glb"
        )
        p = load_glb(source, n, omit=omit)
        p.nodes = {
            k.replace("Turned leg", "Turned post")
            .replace("Stool legs", "Stool posts")
            .replace("Entrance head", "Entrance lintel")
            .replace("foot", "clew")
            .replace("light", "glazing")
            .replace("sole", "hold floor")
            .replace("eye", "prow motif")
            .replace("lash", "painted stroke"): v
            for k, v in p.nodes.items()
        }
        if n in ["trader", "grain"]:
            thicken(p, {"lining", "wale"}, 0.018)
        if n == "via":
            i, j = p.nodes["verge"]
            for k, m in enumerate(p.surfaces):
                if m.label == "silt":
                    ff = p.f[i:j]
                    silt = ff[ff[:, 3] == k, :3]
                    for small in silt.reshape(-1, 30, 3):
                        v = np.unique(small)
                        centre = p.pos[v].mean(0)
                        p.pos[v] = (p.pos[v] - centre) @ yaw(17).T + centre
            thicken(p, {"ground"}, 0.235, True)
        if n == "quay":
            i, j = p.nodes["sacks"]
            # The near lane is in use. Put both bundles at its landward end.
            for segment in p.f[i:j, :3].reshape(-1, 144, 3):
                idx = np.unique(segment)
                a = p.pos[idx]
                centre = (a.min(0) + a.max(0)) * 0.5
                if not np.allclose(np.ptp(a, axis=0), [0.636, 0.886, 0.44], atol=0.02):
                    raise ValueError("different bag topology")
                p.pos[idx, :2] = centre[:2] + (a[:, :2] - centre[:2]) * 0.91
                p.pos[idx, 2] = 1.409 + (a[:, 2] - a[:, 2].min()) * 0.957
                if 2.0 < centre[0] < 3.22 and centre[1] < 2.8:
                    p.pos[idx, 1] += 1.68
            thicken(p, {"sacks"}, 0.008)
        if n == "rental64":
            i, j = p.nodes["Ceiling"]
            v = np.unique(p.f[i:j, :3])
            p.v[v, 0] *= 1.004
        return p

    if seq == 0:
        s = Scene(
            [-0.241, -1.428, 1.088],
            [0.977, 6.55, 1.218],
            31,
            [0.78, 0.46, 0.426],
            "day",
        )
        omit = (
            ["botany-thorn-*"]
            + ["botany-spring_grass-" + str(i) for i in range(1, 24) if i not in (2, 4)]
            + ["botany-cypress-2", "botany-cypress-4"]
        )
        p = original("via", omit)
        s.put("via", p, source=p.source_hash)
        for x, y, h, i, sc, st in [
            (-0.47, 5.25, 4, 3, 1, 0.235),
            (0.754, 4.341, -11, 1, 0.968, -0.194),
        ]:
            figure(s, p, x, y, h, i, "walk", sc, st, turn=-19 if x < 0 else 12)
    if seq == 1:
        s = Scene(
            [-3.148, 1.487, 3.024],
            [2.48, -0.138, 2.852],
            26,
            [0.94, -0.418, 0.233],
            "dawn",
        )
        p = original("quay")
        s.put("dock", p, source=p.source_hash)
        ship = original(
            "trader",
            [
                "tiller",
                "paddle",
                "steering-sweep",
                "sail",
                "sheet",
                "foot",
                "edge",
                "brails",
                "reef-points",
            ],
        )
        s.put("ship", ship, [0, -1.762, 0], source=ship.source_hash)
        water(s, back=1.948, calm=True)
        figure(s, p, 2.79, 2.67, 157, 2, "load", nod=9, z=1.409)
        figure(s, ship, 1.584, -0.427, -18, 4, "signal", nod=12, z=0.82)
        rope = Form("rigging")
        for a in [[0.194, -1.755, 9.73], [0.184, -1.751, 4.41]]:
            rope.rod(a, [2.32, 1.51, 6.47], 0.021, [0.25, 0.147, 0.06])
        rope.rod([0.18, -1.755, 3], [2.32, 1.51, 6.47], 0.071, [0.168, 0.091, 0.033])
        rope.rod([2.32, 1.51, 6.47], [2.32, 1.51, 3.498], 0.027, [0.187, 0.133, 0.06])
        for a in (-1, 1):
            for b in (-1, 1):
                rope.rod(
                    [2.32, 1.51, 3.52],
                    [2.32 + 0.405 * a, 1.51 + 0.3 * b, 2.693],
                    0.019,
                    [0.231, 0.146, 0.069],
                )
        for a, b in [
            ([2.31, 1.51, 2.688], [2.415, 2.156, 2.306]),
            ([2.415, 2.156, 2.306], [2.669, 2.034, 2.310]),
            ([2.669, 2.034, 2.310], [2.87, 2.016, 1.413]),
        ]:
            rope.rod(a, b, 0.007, [0.222, 0.145, 0.073])
        s.put("derrick", rope)
        cargo = Form("freight")
        for i in range(4):
            cargo.plank(
                [2.32, 1.51, 2.776 + i * 0.131],
                [0.874, 0.667, 0.1309],
                [0.261 + i * 0.024, 0.127, 0.056],
            )
        for sign in [-1, 1]:
            for side in [-1, 1]:
                cargo.plank(
                    [2.32 + 0.335 * sign, 1.51 + 0.348 * side, 2.961],
                    [0.046, 0.048, 0.561],
                    [0.136, 0.072, 0.041],
                )
                cargo.plank(
                    [2.32 + 0.451 * sign, 1.51 + 0.248 * side, 2.961],
                    [0.033, 0.052, 0.561],
                    [0.136, 0.072, 0.041],
                )
            cargo.plank(
                [2.32 + 0.321 * sign, 1.51, 2.691],
                [0.092, 0.751, 0.046],
                [0.139, 0.072, 0.034],
            )
        s.put("cargo", cargo)
    if seq == 2:
        s = Scene(
            [36, -55, 3.276], [0.5, 0, 10.67], 35, [-0.56, -0.531, 0.58], "tempest"
        )
        ship = original("grain")
        i, j = ship.nodes["laths"]
        idx = np.unique(ship.f[i:j, :3])
        ship.v[idx, 0] = 0.996 * (ship.v[idx, 0] + 11.844) - 11.844
        s.put("ship", ship, source=ship.source_hash)
        water(s, True)
        for i, (x, y) in enumerate([(2.51, -3), (4.0, -2.33), (-4.4, -3.61)]):
            figure(s, ship, x, y, 34 + i * 8, i, "wind", z=1.84)
    if seq == 3:
        s = Scene(
            [3.275, -5.62, 1.391], [0, 0, 1.105], 38, [-0.71, 0.331, 0.26], "rain"
        )
        p = coast(s)
        heat(s)
        for i, (x, y, a) in enumerate(
            [
                (-1.35, -0.2, -91),
                (-0.3, 1.36, 196),
                (1.33, 0.56, 116),
                (-2.918, 0.674, -145),
            ]
        ):
            figure(
                s,
                p,
                x,
                y,
                a,
                i + 2,
                "warm" if i < 3 else "walk",
                0.968 + 0.037 * (i % 3),
                0.022,
                turn=6 * i,
                nod=-17,
                z=0.23,
                animate=i == 0,
            )
    if seq == 4:
        s = Scene(
            [2.544, -12.819, 1.534],
            [0.813, -4.09, 1.579],
            31,
            [0.637, -0.724, 0.435],
            "day",
        )
        p = original(
            "forum64", ["Roof bronze*", "Walker*", "Honorary figure*", "Stone pine*"]
        )
        paving = Form("earth")
        paving.plank([0, 14, -1.161], [152, 121, 2.31], [0.271, 0.196, 0.114])
        s.put("foundation", paving)
        s.put("square", p, source=p.source_hash)
        figure(
            s,
            p,
            1.241,
            -3.46,
            127,
            9,
            "speak",
            1.036,
            turn=7,
            nod=-4,
            animate=True,
            z=0.002,
        )
        with np.load(
            root / "listening-crowd-v1/points/stand30.npz", allow_pickle=False
        ) as a:
            xy = a["xyz"][0, :12, 0, :2]
        for i, (x, y) in enumerate(xy):
            if i in [2, 3, 8, 9]:
                continue
            x = float(x) * 1.308 + 0.714
            y = -5.378 - float(y) * 1.183
            a = float(np.degrees(np.arctan2(x - 1.241, -3.46 - y)))
            figure(
                s,
                p,
                x,
                y,
                a + (i % 3 - 1) * 17,
                i + 2,
                scale=0.93 + 0.035 * (i % 4),
                step=(-1) ** i * 0.088,
                turn=12 * (1 - i % 3),
                nod=-3 + 4 * (i % 3),
                animate=i in [4, 7, 11],
                z=0.002,
            )
    if seq == 5:
        s = Scene(
            [2.17, -2.43, 1.983],
            [-0.82, 0.26, 0.958],
            34,
            [0.409, 0.977, 0.631],
            "indoor",
        )
        p = original(
            "rental64",
            [
                "Upper street*",
                "Light",
                "Stool legs",
                "Stool seat",
                "Stylus",
                "Candelabrum",
                "Fillets",
                "Oil lamp",
            ],
        )
        s.put("lodging", p, source=p.source_hash)
        figure(s, p, -1.23, -0.633, 0, 2, "write", z=0)
        figure(s, p, 0.139, 0.925, 119, 5, "dictate", turn=14, nod=-14, z=0)
        stool = Form("elm")
        stool.plank(
            [-1.23, -0.633, 0.437], [0.424, 0.397, 0.054], [0.172, 0.073, 0.029]
        )
        for x in [-1, 1]:
            for y in [-1, 1]:
                stool.rod(
                    [-1.23 + 0.175 * x, -0.633 + 0.161 * y, 0],
                    [-1.23 + 0.145 * x, -0.633 + 0.131 * y, 0.426],
                    0.029,
                    [0.254, 0.143, 0.071],
                    10,
                    0.034,
                )
        s.put("stool", stool)
        pen = Form("reed")
        pen.rod(
            [-1.135, 0.164, 0.796],
            [-1.109, 0.025, 0.922],
            0.0004,
            [0.196, 0.106, 0.056],
            9,
            0.004,
        )
        s.put("reed", pen)
        ink = Form("carbon")
        rng = np.random.default_rng(84)
        for i in range(9):
            for j in range(17 - i % 4):
                pos = A([-1.159 + 0.0105 * j, 0.32 - 0.0137 * i, 0.7963])
                ink.rod(
                    pos,
                    pos + X * 0.0048 + Y * rng.uniform(-0.005, 0.005),
                    0.00072,
                    [0.026, 0.013, 0.006],
                    5,
                )
        s.put("ink", ink)
    return s


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--out", type=Path, default=ROOT / "models")
    parser.add_argument("--proof", type=Path)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--aa", type=int, default=4)
    parser.add_argument("--ao", type=int, default=6)
    parser.add_argument("--times", type=Path)
    args = parser.parse_args()
    for name in args.scenes or names:
        start = time.perf_counter()
        s = build(args.input, name)
        args.out.mkdir(exist_ok=True, parents=True)
        path = args.out / (name + ".glb")
        export(s, path)
        data = {
            "id": name,
            "metres": 1,
            "up": "Z",
            "model": path.name,
            "camera": {
                "eye": s.eye.tolist(),
                "look": s.look.tolist(),
                "lens": s.row["lens"],
            },
            "light": {"preset": s.row["light"], "sun": s.row["sun"], "lamps": s.lamps},
            "parts": s.layout,
            "people": s.people,
            "feet": s.feet,
            "animation": list(s.motion),
        }
        path.with_suffix(".json").write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n"
        )
        print(
            name, path.stat().st_size, round(time.perf_counter() - start, 3), flush=True
        )
        if args.proof:
            args.proof.mkdir(exist_ok=True, parents=True)
            s.at(0)
            draw(s, args.width, args.aa, args.ao)[0].save(
                args.proof / (name + ".jpg"), quality=96, subsampling=0
            )
            print(" +draw", round(time.perf_counter() - start, 3), flush=True)
        if s.motion and args.times:
            args.times.mkdir(exist_ok=True, parents=True)
            for k in (0, 23, 57, 84, 119):
                s.at(k)
                mv = s.motion
                s.motion = {}
                export(s, args.times / f"{name}_{k:03}.glb")
                s.motion = mv
