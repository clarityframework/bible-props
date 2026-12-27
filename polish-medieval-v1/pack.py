"""Three local contact sheets, a blind comparison, two silent movies."""

from zipfile import ZipFile, ZIP_DEFLATED
from parts import ROOT, NAMES, CAP, Path, json
from PIL import Image
import sys


def pack(stages):
    path = ROOT / "preview" / "polish-medieval-v1.zip"
    path.parent.mkdir(exist_ok=True)
    gallery = []
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as z:
        for i, k in enumerate(NAMES):
            items = []
            for j, src in enumerate(stages):
                p = Path(src) / (k + ".jpg")
                with Image.open(p) as im:
                    assert im.size == (1280, 720)
                    im.verify()
                f = f"plates/{i + 1:02d}-{j + 1}.jpg"
                z.write(p, f)
                items.append(f)
            entry = dict(label=CAP[i], images=items)
            if k in ("cloister", "nave"):
                entry["movie"] = "clips/" + k + ".mp4"
                z.write(ROOT / "out" / (k + ".mp4"), entry["movie"])
            gallery.append(entry)
        html = (
            (ROOT / "review.html")
            .read_text()
            .replace("__DATA__", json.dumps(gallery, ensure_ascii=False))
        )
        z.writestr("index.html", html)
        z.write(ROOT / "LICENSE", "LICENSE")
    with ZipFile(path) as z:
        assert len(z.namelist()) == 22 and z.testzip() is None
    print(path.name, path.stat().st_size)
    assert path.stat().st_size < 25_000_000


if __name__ == "__main__":
    args = sys.argv[1:] or [ROOT / "out" / ("round" + str(i)) for i in [1, 2, 3]]
    assert len(args) == 3
    pack(args)
