"""Export one portable assembly with a pair of animated doors and a list of standing marks."""

import json, time, hashlib
from pathlib import Path
from render import SHOTS, NEAR, HOURS, directory
from view import solar
from export import GLB, relief, png
from court import *


def standing(s):
    # Pick a local flagstone per foot position so that the contact height follows the actual slab.
    people = []
    # Project each centre exactly onto the top, including wear and traction ribs.
    tri = np.vstack([q.p[q.f] for q in s.parts if q.node == "Plaza.Slabs"]).astype(float)
    lo = tri.min(1)
    hi = tri.max(1)

    def elevation(x, y):
        keep = (lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= y) & (hi[:, 1] >= y)
        a, b, c = tri[keep].transpose(1, 0, 2)
        u = b - a
        v = c - a
        det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        valid = abs(det) > 1e-12
        u, v, a, det = u[valid], v[valid], a[valid], det[valid]
        l = ((x - a[:, 0]) * v[:, 1] - (y - a[:, 1]) * v[:, 0]) / det
        m = (u[:, 0] * (y - a[:, 1]) - u[:, 1] * (x - a[:, 0])) / det
        return float((a[:, 2] + l * u[:, 2] + m * v[:, 2])[(l >= 0) & (m >= 0) & (l + m <= 1)].max())

    for j in range(6):
        for i in range(10):
            x = (i - 4.5) * 1.093 + (-0.883 if i < 5 else 0.883) + 0.159 * sin(i + j * 3)
            y = -5.071 - j * 1.208 + 0.125 * cos(i * 5 + j)
            slab, w, d = min(
                (v for v in s.tops if v[0][2] > -0.01 and v[0][1] < 0 and abs(v[0][0]) < 7.5),
                key=lambda row: max(abs(x - row[0][0]) / row[1], abs(y - row[0][1]) / row[2]),
            )
            u, v, h = slab
            x = float(np.clip(x, u - w * 0.5 + 0.143, u + w * 0.5 - 0.143))
            y = float(np.clip(y, v - d * 0.5 + 0.142, v + d * 0.5 - 0.142))
            x, y = round(x, 4), round(y, 4)
            p = [x, y, round(elevation(x, y), 6)]
            a = atan2(x - CHAIR[0], CHAIR[1] - y)
            people.append(
                dict(
                    id=len(people) + 1,
                    xyz_m=p,
                    gltf_m=[p[0], p[2], -p[1]],
                    yaw_from_y_deg=round(a * 180 / pi, 2),
                )
            )
    return people


def write(folder="assets", seed=111):
    root = directory(folder)
    output = root / "court.glb"
    if output.exists():
        raise FileExistsError("Choose a new folder")
    t = time.perf_counter()
    s = make(seed)
    split = time.perf_counter()
    g = GLB(s)
    g.write(output)
    tex = directory(root / "maps")
    for name in g.maps:
        for suffix, arr in zip(["color", "normal"], relief(name)):
            (tex / (name + "_" + suffix + ".png")).write_bytes(png(arr))
    records = standing(s)
    info = dict(
        seed=seed,
        latitude_deg=31.8,
        local_y_azimuth_deg=54,
        coordinates="metres, x right y inward z up",
        sun=dict(zip(HOURS, map(solar, range(3)))),
        shots=SHOTS,
        details=NEAR,
        hinges={k: [*c] for k, c in s.hinges.items()},
        angle_rad=s.angles,
        three_steps_m=[0.158, 0.316, 0.474],
        chair_m=CHAIR.tolist(),
        seat_height_m=0.4545,
        threshold_m=LEVEL,
        blocks=len(s.blocks),
        triangles_before_indexing=sum(len(p.f) for p in s.parts),
        bytes=output.stat().st_size,
        sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
        make_s=round(split - t, 3),
        export_s=round(time.perf_counter() - split, 3),
    )
    for label, data in [("layout", info), ("places", records)]:
        (root / (label + ".json")).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")
    print(info["make_s"], info["export_s"])


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--folder", default="assets")
    p.add_argument("--seed", type=int, default=111)
    opt = p.parse_args()
    write(opt.folder, opt.seed)
