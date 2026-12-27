from parts import ROOT, SHOTS, CAP, json
from PIL import Image
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys


def make_album(folder):
    zi = ROOT / "preview" / "joseph-story-v1.zip"
    zi.parent.mkdir(exist_ok=True)
    keys = "camp shaft bottom cloth road goods steps house court lintel loom cell bars stocks hall dais reading silver ring store hunger opening empty mouth outlet measure remains writing money fit fit_cup fit_lid fit_sack".split()
    assert set(keys) == set(SHOTS)
    pick = {
        keys.index(q): label
        for q, label in zip(
            ("camp", "road", "house", "cell", "hall", "store"),
            ("野営地", "隊商の道", "役人の家", "牢", "宮殿の広間", "穀倉"),
        )
    }
    data = []
    with ZipFile(zi, "w", compression=ZIP_DEFLATED, compresslevel=7) as z:
        for i, k in enumerate(keys):
            name = f"images/{i + 1:02}.jpg"
            data.append((name, CAP[k]))
            im = folder / (k + ".jpg")
            with Image.open(im) as pic:
                assert pic.size == (1600, 900)
                pic.verify()
            z.write(im, name)
        html = (
            (ROOT / "album.html")
            .read_text()
            .replace("__DATA__", json.dumps(data, ensure_ascii=False))
            .replace("__PICKS__", json.dumps(pick, ensure_ascii=False))
        )
        z.writestr("index.html", html)
        z.write(ROOT / "LICENSE", "LICENSE")
    with ZipFile(zi) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(keys) + 2
    print(zi.name, len(keys), zi.stat().st_size)
    assert zi.stat().st_size <= 25_000_000


if __name__ == "__main__":
    make_album(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out")
