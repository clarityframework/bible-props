"""Read a composition without importing the modeller or loading any images."""

from pathlib import Path
import json


def layouts():
    return json.loads(Path(__file__).with_name("layouts.json").read_text(encoding="utf-8"))


def get(scene, version=None):
    group = layouts()["scenes"][scene - 1]
    take = version or group["selected"]
    return next(x for x in group["options"] if x["variant"] == take)


if __name__ == "__main__":
    import sys

    print(
        json.dumps(
            get(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None), indent=2, ensure_ascii=False
        )
    )
