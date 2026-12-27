import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from arrange import *


def create(k):
    s = Assembly(k).build()
    s.save(k)
    (ROOT / "lamps" / (k + ".json")).write_text(json.dumps(s.lamps) + "\n")
    layout = dict(
        key=k,
        case=s.meta,
        people=s.actors,
        seats=s.seats,
        lamps=s.lamps,
        mode=s.mode,
        sequence=[dict(step=i + 1, label=e) for i, e in enumerate(s.meta["steps"].split("→"))],
        normal=s.regular,
        capacity=len(s.actors),
    )
    (ROOT / "layouts" / (k + ".json")).write_text(json.dumps(layout, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    for folder in ["models", "lamps", "layouts", "work", "preview"]:
        (ROOT / folder).mkdir(exist_ok=True)
    for k in sys.argv[1:] or CATALOG:
        create(k)
