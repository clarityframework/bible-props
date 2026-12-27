from valley import *
from attire import pair
from grove import margin
from pathlib import Path
import sys

jobs = dict(
    zip(keys, [basilica, column, desert, desert, bank, field, rock, cone, gulf, oasis, tablet, river])
)


def build(k):
    s = Place(k)
    jobs[k](s)
    pair(s)
    margin(s)
    s.save(k)
    for folder, data in [("lamps", s.lights), ("cameras", s.cams), ("positions", s.stands)]:
        (ROOT / folder / (k + ".json")).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    for folder in ["models", "lamps", "cameras", "positions"]:
        (ROOT / folder).mkdir(exist_ok=True)
    for key in sys.argv[1:] or keys:
        build(key)
