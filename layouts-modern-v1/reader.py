"""Standard library reader for a fixed-camera layout. No renderer needed."""

import json
from pathlib import Path


def records():
    return json.loads(
        Path(__file__).with_name("layouts.json").read_text(encoding="utf-8")
    )["layouts"]


def load(code="01b"):
    for shot in records():
        if shot["id"] == code:
            return shot
    raise KeyError(code)


def level(shot, x, y):
    if shot["scene"] == "path" and 1.336 < abs(x) < 26.996 and -11.418 < y < 24.322:
        return 0.051
    line = shot["hill"]
    if not line:
        return 0.0
    for (a, z), (b, h) in zip(line, line[1:]):
        if a <= y <= b:
            return z + (h - z) * (y - a) / (b - a)
    raise ValueError("outside slope")


if __name__ == "__main__":
    import sys

    if sys.argv[1:]:
        print(json.dumps(load(sys.argv[1]), ensure_ascii=False, indent=2))
    else:
        for shot in records():
            if shot["chosen"]:
                print(shot["id"], shot["ja"], shot["why"])
