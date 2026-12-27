import sys, csv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from halls import *

CASES = dict(visit=visit, court=court, deep=deep, doors=doors, six=panel, four=four)


def write(name, header, rows):
    with (ROOT / (name + ".csv")).open("w", newline="") as f:
        obj = csv.writer(f, lineterminator="\n")
        obj.writerow(header.split())
        obj.writerows(rows)


def generate(only=None):
    feathers = []
    bones = []
    for folder in ("models", "data", "preview", "work"):
        (ROOT / folder).mkdir(exist_ok=True)
    for key, f in CASES.items():
        if only and key not in only:
            continue
        s = Plate(key)
        f(s)
        s.finish()
        from renewal import revise

        revise(s)
        s.finish()
        s.save(key)
        d = dict(marks=s.marks, lights=s.lights)
        (ROOT / "data" / (key + ".json")).write_text(json.dumps(d, indent=2) + "\n")
        bones.extend(s.bones)
        feathers.extend(s.feathers)
    if only:
        return
    (ROOT / "bones.json").write_text(json.dumps(bones, indent=2) + "\n")
    write(
        "feathers",
        "file node pair side row index station root_x root_y root_z tip_x tip_y tip_z half_width_m",
        feathers,
    )


if __name__ == "__main__":
    generate()
