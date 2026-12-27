"""Build a single district or its views. Positive Y goes through the gate."""

import argparse
import csv
from io import BytesIO
from pathlib import Path
from time import perf_counter
from city import NAMES, build, V, pi, sin, cos, np
from export import GLB, relief, png

BASE = Path(__file__).resolve().parent


def path_frame(i, start=-45, travel=5.2):
    if not 0 <= i < 96:
        raise ValueError("expected a frame from 0 to 95")
    t = i / 95
    phase = t * 2 * pi * 4
    x = 0.683 + 0.037 * sin(phase) + 0.154 * sin(pi * t)
    z = 1.617 + 0.021 * sin(2 * phase - 0.629)
    y = start + t * travel + 0.004 * sin(phase * 2)
    eye = V([x, y, z])
    target = V(
        [-0.65 + 0.042 * sin(phase - 0.612), y + 15.8, 2.329 + 0.042 * sin(phase * 2)]
    )
    return eye, target, 69, 0.0066


def write_csv(path, header, rows):
    with open(path, "x", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        for row in rows:
            w.writerow(
                [
                    round(float(v), 6) if isinstance(v, (np.floating, float)) else v
                    for v in row
                ]
            )


def tables(s, out):
    name = s.root
    write_csv(
        out / (name + "-places.csv"),
        "id x_m y_m z_m toward_deg_from_Y height_m",
        s.slots,
    )
    if s.parcels:
        write_csv(
            out / (name + "-houses.csv"),
            "id detail x_m y_m z_m side width depth height parapet levels finish block_pitch courses door_w clear_h prop lamps",
            s.parcels,
        )
    if s.lights:
        write_csv(
            out / (name + "-windows.csv"),
            "node light_x light_y light_z order",
            [("Wick-%03d" % i, *pos, i) for i, pos in enumerate(s.lights, 1)],
        )


def materials(out):
    for key in ("wood", "stone", "metal", "lime"):
        for name, p in zip(("surface", "normal"), relief(key)):
            with open(out / (key + "_" + name + ".png"), "xb") as f:
                f.write(png(p))


def photo(s, geo, cam, time, width=1920, lit=None):
    from view import draw

    shot = s.shots[cam]
    im, t = draw(geo, shot, time, width, 2, 5, s.lights, lit)
    for q in (94, 92, 90, 88, 85, 81, 76, 70):
        data = BytesIO()
        im.save(data, "JPEG", quality=q, subsampling=0, optimize=True)
        if data.tell() < 1000000:
            return data.getvalue(), t
    raise ValueError("image too large")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", choices=NAMES)
    p.add_argument("--seed", type=int, default=37)
    p.add_argument("--width", type=float)
    p.add_argument(
        "--time", choices=["morning", "noon", "evening", "moon"], default="noon"
    )
    p.add_argument("--pixels", choices=[768, 1280, 1920], type=int, default=1920)
    p.add_argument("--lit", type=int)
    u = p.add_mutually_exclusive_group()
    u.add_argument("--shot")
    u.add_argument("--frames", action="store_true")
    o = p.parse_args()
    if o.name not in ("street", "lane") and o.width is not None:
        p.error("width only for street and lane")
    if o.frames and o.name != "street":
        p.error("walk sequence is for street")
    start = perf_counter()
    s = build(o.name, o.seed, o.width)
    print("Cameras", *s.shots)
    print("Window lights", len(s.lights))
    root = BASE / "output"
    root.mkdir(exist_ok=True)
    if o.shot or o.frames:
        from view import pack, draw

        geo = pack(s)
        if o.frames:
            frames = root / "frames"
            frames.mkdir()
            for i in range(96):
                im, t = draw(geo, path_frame(i), o.time, 1280, 2, 4, s.lights, o.lit)
                im.save(frames / f"{i:03}.png", compress_level=1)
        else:
            if o.shot not in s.shots:
                p.error("unknown camera")
            data, t = photo(s, geo, o.shot, o.time, o.pixels, o.lit)
            (root / (s.root + "_" + o.shot + "_" + o.time + ".jpg")).write_bytes(data)
    else:
        path = root / o.name
        path.mkdir()
        GLB(s).write(path / (s.root + ".glb"))
        tables(s, path)
        materials(path)
    print(f"{perf_counter()-start:.2f} seconds")


if __name__ == "__main__":
    main()
