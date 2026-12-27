"""Export self-contained binary assets or a set of anonymous comparison stills."""

import argparse
import csv
from pathlib import Path
from io import BytesIO
from random import Random
from rooms import ROOMS
from setting import figures
from export import GLB
from catalog import render, VIEWS
from view import pack

WIDE = "upper street hall lower door".split()
CLOSE = "cup loaf lamp leaf pour basin bolt place".split()
POSE = ["people", "faces"]
PHASES = ["start", "late", "last"]


def schedule():
    cases = [(n, t) for n in WIDE for t in PHASES]
    Random(191).shuffle(cases)
    cases += [(n, "late") for n in CLOSE] + [(n, "start") for n in POSE]
    return {pair: f"{i+1:02}.jpg" for i, pair in enumerate(cases)}


def stills():
    folder = Path("stills")
    folder.mkdir()
    log = []
    for group, generate in ROOMS.items():
        s = generate()
        plain = pack(s)
        posed = pack(s, figures(s)) if s.bays else None
        for (name, time), file in schedule().items():
            if VIEWS[name][0] != group:
                continue
            img, sec = render(
                s, posed if name in POSE else plain, name, time, 1920, 2, 4
            )
            for quality in range(94, 72, -2):
                b = BytesIO()
                img.save(b, "JPEG", quality=quality, subsampling=0, optimize=True)
                data = b.getvalue()
                if len(data) < 1_000_000:
                    break
            if len(data) >= 1_000_000:
                raise ValueError(file)
            (folder / file).write_bytes(data)
            row = [file, group, name, time, quality, len(data), round(sec, 3)]
            print(*row, flush=True)
            log.append(row)
    assert len(log) == 25 and sum(row[5] for row in log) < 24900000
    with (folder / "index.csv").open("w", newline="", encoding="utf-8") as fp:
        wr = csv.writer(fp, lineterminator="\n")
        wr.writerow("file model view phase quality bytes draw_s".split())
        wr.writerows(sorted(log))


def build():
    folder = Path("assets")
    folder.mkdir()
    for name, maker in ROOMS.items():
        GLB(maker()).write(folder / (name + ".glb"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["stills", "assets"])
    if parser.parse_args().task == "assets":
        build()
    else:
        stills()
