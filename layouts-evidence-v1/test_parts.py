import re
from parts import *
from ray import draw


def test():
    cards = sorted(ROOT.glob("*.part.json"))
    assert len(cards) == 12
    for file in cards:
        x = json.loads(file.read_text())
        assert x["module"] == "parts.py" and x["kind"] == "prop"
        n = int(re.fullmatch(r"still_life\(([0-9]+)\)", x["call"])[1])
        d, m = still_life(n)
        assert np.allclose(x["size_m"], size(m), atol=0.000001, rtol=0)
        for v in x["views"]:
            d["camera"] = dict(eye=v["eye"], look=v["look"], lens_mm=v["lens"])
            _, label = draw(d, 320, 1, 2)
            wall = [i for i, o in enumerate(d["objects"]) if o["role"] in ["背板", "側板"]]
            assert int(label[90, 160]) not in wall
            ids = [i for i, o in enumerate(d["objects"]) if o["role"] == "主役"]
            assert all((label == i).any() for i in ids)
        print(file.name, round(float(np.isin(label, ids).mean()), 4))


if __name__ == "__main__":
    test()
