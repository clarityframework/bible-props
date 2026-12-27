from mesh import Z
from pathlib import Path
import argparse
from stages import build
from view import pack, draw
from build import KEYS, PERIODS, NIGHT, CLOSE


def flames(s):
    from streets import Block

    m = Block("Flames", s.era, 1)
    for k in s.lights:
        m.spin(
            k,
            Z,
            [(-0.036, 0.002), (-0.032, 0.01), (-0.022, 0.012), (0.011, 0.006), (0.037, 0)],
            "lamp",
            10,
        )
    return m


def snap(s, camera, light=1, w=760, aa=1, rays=5):
    mesh = pack(s, flames(s)) if light == 3 else pack(s)
    return draw(mesh, camera, light, w, aa, rays, s.lights)


def stills(s):
    for j, cam in enumerate(s.camera):
        yield f"{s.root}-{j + 1}", cam, s.hour
    if s.era == "east":
        if s.root in NIGHT:
            yield "night-" + s.root, s.camera[0], 3
        for i, (k, n) in enumerate(CLOSE):
            if k == s.root:
                yield f"detail-{i + 1}", s.detail[n], s.hour


def render(s, out, width=1920, aa=1, rays=12):
    out.mkdir(parents=True, exist_ok=True)
    for filename, cam, hour in stills(s):
        target = out / (filename + ".jpg")
        image, t = snap(s, cam, hour, width, aa, rays)
        image.save(target, quality=94, optimize=True, subsampling=0)
        print(s.era, filename, hour, width, round(t, 3), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--era", choices=PERIODS)
    p.add_argument("--place", choices=KEYS)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--aa", type=int, default=1)
    p.add_argument("--rays", type=int, default=12)
    p.add_argument("--seed", type=int, default=57)
    a = p.parse_args()
    for era in [a.era] if a.era else reversed(PERIODS):
        for k in [a.place] if a.place else KEYS:
            render(build(k, era, a.seed), a.directory / era, a.width, a.aa, a.rays)
