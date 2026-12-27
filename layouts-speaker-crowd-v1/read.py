"""Offline reader. Call read(scene, option) or use python read.py 3 B."""

import json
import sys
from pathlib import Path


def load():
    return json.loads(
        Path(__file__).with_name("layouts.json").read_text(encoding="utf-8")
    )


def read(scene=1, option=None):
    row = next(s for s in load()["scenes"] if int(s["id"]) == int(scene))
    key = row["selection"]
    if option is not None:
        label = str(option).upper()
        choice = "ABCDE".index(label) + 1 if label in list("ABCDE") else int(label)
        key = f"{row['id']}-{choice}"
    return next(a for a in row["variants"] if a["id"] == key)


if __name__ == "__main__":
    print(json.dumps(read(*sys.argv[1:]), ensure_ascii=False, indent=2))
