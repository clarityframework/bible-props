"""Read a single shot without importing the renderer or its dependencies."""

import json
from pathlib import Path


def get(code="01", path=None):
    data = json.loads(Path(path or Path(__file__).with_name("layouts.json")).read_text(encoding="utf8"))
    for shot in data["layouts"]:
        if code == shot["code"] or (code == shot["scene"] and shot["selected"]):
            return shot
    raise KeyError(code)


if __name__ == "__main__":
    import sys

    print(json.dumps(get(*sys.argv[1:]), ensure_ascii=False, indent=2))
