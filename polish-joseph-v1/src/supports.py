"""Check loose objects, including thin objects that do not have a solid interior."""

from mesh import ROOT
from surface import soup
from readback import decode

GROUPS = {
    "yard": [
        ("Strike", "Measure"),
        ("Measure", "Bench"),
        ("SmallBin", "Bench"),
        ("Measure", "SmallBin"),
        ("Ladder0", "Dome0"),
        ("Ladder2", "Dome2"),
        ("Ladder3", "Dome3"),
        ("magazines", "DateTrees"),
    ],
    "well": [("Line", "Rim"), ("Line", "Bottle")],
    "cell": [
        ("Jar", "RushMat"),
        ("Bowl", "RushMat"),
        ("Jar", "Bowl"),
        ("Sideboard", "Stocks"),
        ("Stocks", "Ground"),
    ],
}

if __name__ == "__main__":
    for k, pairs in GROUPS.items():
        nodes = decode(ROOT / "models" / (k + ".glb"), library=True)[0]
        for a, b in pairs:
            x, y = [soup(nodes, lambda name: name == target)[0] for target in (a, b)]
            assert x.hits(y)[0] == 0, (k, a, b)
        print(k, len(pairs), "pairs")
