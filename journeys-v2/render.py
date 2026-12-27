"""Export self-contained binary assets or a set of anonymous comparison stills."""

import argparse
import csv
from pathlib import Path
from io import BytesIO
from random import Random
from places import build as scene, SPEC
from export import GLB
from angles import camera, CAM
from view import pack, draw


def schedule():
    wide = "wild ridge via arc passage crest ferry bank snow ice camp family assembly rows post queue spring oasis inn inspect altar grave".split()
    cases = [(n, "morning" if i % 2 == 0 else "noon") for i, n in enumerate(wide)]
    Random(837).shuffle(cases)
    cases += [(n, "moon") for n in "camp rows ferry post".split()]
    cases += [
        (n, "morning" if n != "fire" else "evening") for n in "stone cart loads fire rope well".split()
    ]
    cases += [("wild", h) for h in ("noon", "dust", "evening", "moon")]
    assert len(set(cases)) == 36
    return {pair: f"{i + 1:02}.jpg" for i, pair in enumerate(cases)}


def stills(folder=Path("stills"), places=None):
    folder.mkdir()
    log = []
    for group in places or SPEC:
        s = scene(group)
        plain = pack(s)

        for (name, time), file in schedule().items():
            if CAM[name][0] != group:
                continue
            img, sec = draw(plain, camera(name), time, 1920, 2, 3, s.lights)
            for quality in range(91, 68, -2):
                b = BytesIO()
                img.save(b, "JPEG", quality=quality, subsampling=0, optimize=True)
                data = b.getvalue()
                if len(data) < 647_000:
                    break
            if len(data) >= 647_000:
                raise ValueError(file)
            (folder / file).write_bytes(data)
            row = [file, group, name, time, quality, len(data), round(sec, 3)]
            print(*row, flush=True)
            log.append(row)
    assert len(log) == sum(places is None or CAM[n][0] in places for n, t in schedule())
    if places is None:
        assert len(log) == 36
    assert sum(row[5] for row in log) < 24900000
    with (folder / "index.csv").open("w", newline="", encoding="utf-8") as fp:
        wr = csv.writer(fp, lineterminator="\n")
        wr.writerow("file model view phase quality bytes draw_s".split())
        wr.writerows(sorted(log))


def build():
    folder = Path("assets")
    folder.mkdir()
    for name in SPEC:
        GLB(scene(name)).write(folder / (name + ".glb"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["stills", "assets"])
    if parser.parse_args().task == "assets":
        build()
    else:
        stills()
