"""Two per set and year, plus separate studies of darkness, haze and detail."""

from shoot import *
from rome import SETS, YEARS

PAIRS = {
    "forum": [("square", 1), ("side", 2)],
    "insula": [("street", 1), ("upper", 0)],
    "river": [("river", 1), ("water", 2)],
    "road": [("road", 1), ("memorial", 2)],
    "attic": [("chamber", 0), ("table", 1)],
    "shop": [("counter", 1), ("wares", 2)],
    "hall": [("hall", 1), ("bench", 0)],
    "rental": [("lodging", 1), ("writing", 2)],
    "cell": [("cell", 2), ("grate", 1)],
    "arena": [("arena", 2), ("entry", 0)],
}
EXTRA = {
    "night": [
        ("insula", 64, "street", 3),
        ("hall", 312, "hall", 3),
        ("arena", 312, "inside", 3),
        ("rental", 64, "writing", 3),
    ],
    "detail": [
        ("river", 64, "letters", 1),
        ("river", 312, "approval", 1),
        ("road", 64, "text", 1),
        ("forum", 312, "dedication", 1),
        ("shop", 312, "wares", 1),
        ("hall", 64, "wall", 2),
    ],
    "smoke": [
        ("insula", 64, "street", 4),
        ("forum", 64, "side", 4),
        ("river", 64, "river", 4),
        ("arena", 64, "entry", 4),
    ],
}
SHADES = ["朝", "昼", "夕方", "夜", "火災後の朝"]
OUT = ROOT / "work" / "master"


def sequence():
    for k in SETS:
        for y in YEARS:
            for n, h in PAIRS[k]:
                yield "scenes", k, y, n, h
    for group, rows in EXTRA.items():
        for row in rows:
            yield group, *row


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    jobs = {}
    for group, k, y, n, h in sequence():
        key = k + str(y)
        if len(sys.argv) > 1 and key not in sys.argv[1:]:
            continue
        jobs.setdefault(key, {}).setdefault(n, []).append(h)
    for key, shots in jobs.items():
        render(key, shots, 1440, 5, 14, OUT)
