"""Render registered camera pairs against a separate, read-only v1 checkout."""

from city import *
from PIL import Image
import argparse
import hashlib

BEFORE = "d88fc9a5fecd446c19543ef89d48bc1b5bf49ef6"
FRAMES = {
    "east2": "東の山から",
    "south2": "南東から池と坂道",
    "plan": "上空から城壁の内側",
    "south3": "南の谷から",
    "high1": "屋上と中庭",
    "courtSky": "神殿の庭",
    "courtStone": "敷石と人の影",
    "lane1": "下の町の坂",
    "lane2": "小石の壁と外階段",
    "lane3": "屋根と戸口",
    "baskets": "市の食べ物",
    "court1": "上の町の家",
    "capital": "柱頭",
    "tent1": "天幕とつなぎ場",
    "sheep1": "柵と杭の足元",
}
HOURS = {1: "昼", 2: "夕方", 3: "月の夜", 0: "朝"}


def schedule(name):
    return [1, 2, 3, 0] if name == "courtSky" else [1, 2, 3]


def render(source, folder, keys, w, aa):
    view.ROOT = source
    folder.mkdir(parents=True, exist_ok=True)
    view.setshot(FILES)
    for k in keys:
        _, _, eye, at, angle, _ = SHOTS[k]
        camera = V([*eye, *at, angle], "f")
        lib.prepare(w, w * 9 // 16, 10, aa, 0, ptr(camera))
        for m in schedule(k):
            image = Image.fromarray(view.paint(w, m, aa))
            image.save(folder / f"{k}-{m}.png", compress_level=2)
        print(k, flush=True)


def baseline(folder):
    import csv

    tab = ROOT / "baseline.csv"
    for row in csv.DictReader(tab.open()):
        data = (folder / "models" / (row["glb"] + ".glb")).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError("Expected " + BEFORE + " geometry")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--only", nargs="+", choices=list(FRAMES))
    parser.add_argument("--width", default=1440, type=int)
    parser.add_argument("--samples", default=4, type=int)
    opt = parser.parse_args()
    if opt.baseline:
        baseline(opt.baseline)
    render(
        opt.baseline or ROOT,
        ROOT / "work" / ("before" if opt.baseline else "after"),
        opt.only or FRAMES,
        opt.width,
        opt.samples,
    )
