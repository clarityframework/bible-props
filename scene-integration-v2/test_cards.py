"""Only the manifest JSONs are visible to the placer. Check the resulting placements afterwards."""

from cards import arrange
from pathlib import Path
import json, sys
from unittest.mock import patch
from io import open as real_open
from collections import Counter


def test():
    root = Path(__file__).resolve().parent
    folder = root / "cards"
    seen = set()

    def guard(path, mode="r", *a, **kw):
        p = Path(path)
        if p.parent != folder or p.suffix != ".json" or mode != "r":
            raise PermissionError(str(p))
        seen.add(p)
        return real_open(p, mode, *a, **kw)

    with patch("io.open", guard), patch("builtins.open", guard):
        result = [arrange(folder, i) for i in range(1, 21)]
    assert len(seen) == 14
    assert Counter(q["era"] for q in result) == dict(
        zip(["旧約", "1世紀", "4世紀", "中世", "宗教改革", "現代"], [4, 6, 3, 2, 2, 3])
    )
    for i, computed in enumerate(result, 1):
        target = json.loads((root / f"scenes/{i:02}.json").read_text())
        for actor in target["actors"]:
            actor.pop("blocked")
            actor.pop("spread_mm")
        assert computed == target, (i, "placement")
    for card in seen:
        v = json.loads(card.read_text())
        assert len(v["commit"]) == 40 and v["license"]
        for record in v["assets"].values():
            for m in record.get("materials", []):
                assert all(0 <= x <= 1 for x in [m["brightness"], *m["rgb"]])
    print("14 manifests, 20 exact placements, 40 actors")


if __name__ == "__main__":
    test()
