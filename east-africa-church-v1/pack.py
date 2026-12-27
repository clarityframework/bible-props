"""Build an offline, self-contained visual index with anonymous image filenames."""

from zipfile import ZipFile, ZIP_DEFLATED
import json
from setting import keys, region, ja, dates, ROOT
from PIL import Image
import random

labels = ["シリア", "エジプト", "エチオピア", "アルメニア", "ペルシアから中国", "ヌビア"]
rows = []
ids = list(range(101, 101 + 5 * len(keys)))
random.Random(477).shuffle(ids)
out = ROOT / "preview/east.zip"
out.parent.mkdir(exist_ok=True)
with ZipFile(out, "w", ZIP_DEFLATED) as z:
    for j, k in enumerate(keys):
        names = []
        for i in range(5):
            file = ROOT / "work/gallery" / f"{k}-{i}.jpg"
            with Image.open(file) as image:
                assert image.size == (1136, 639)
                image.verify()
            name = str(ids.pop()) + ".jpg"
            names.append(name)
            z.write(file, "gallery/" + name)
        rows.append([labels[region[j]], ja[j], dates[j], names])
    idx = (
        (ROOT / "index.template.html")
        .read_text()
        .replace("/*DATA*/[]", json.dumps(rows, ensure_ascii=False))
    )
    z.writestr("index.html", idx)
    for file in [
        "README.md",
        "資料.md",
        "直し方.md",
        "dimensions.csv",
        "soles.csv",
        "views.csv",
        "sizes.csv",
        "inscription.txt",
        "validation.txt",
    ]:
        z.write(ROOT / file, file)
with ZipFile(out) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == len(keys) * 5 + 10
assert out.stat().st_size <= 25000000
print(out.name, out.stat().st_size)
