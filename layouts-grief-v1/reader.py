"""Read placements without loading any renderer. All positions are in metres, Z up."""
from pathlib import Path
import argparse
import json
from functools import lru_cache

ROOT = Path(__file__).resolve().parent


@lru_cache(None)
def load():
    return json.loads((ROOT / "layouts.json").read_text(encoding="utf8"))


def read(name="farewell01", variant=None):
    """Use 1..5 for a specific camera. Omit it for the selected camera."""
    scene = next((s for s in load()["scenes"] if s["key"] == name), None)
    if scene is None:
        raise KeyError(name)
    i = scene["pick"] if variant is None else variant
    if type(i) is not int or not 1 <= i <= len(scene["views"]):
        raise ValueError("unknown view")
    return scene["views"][i - 1]


def ground(x, y):
    return 0.0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name", nargs="?", default="farewell01")
    p.add_argument("variant", nargs="?", type=int)
    args = p.parse_args()
    print(json.dumps(read(args.name, args.variant), ensure_ascii=False, indent=2))
